"""Funções para baixar e tratar dados de inflação do SGS/Banco Central e do IBGE.

Este arquivo só define as funções; sozinho, ele não baixa nem mostra nada.
Para usá-las em outro script: from funcoes import baixar_sgs, acumular_12m
"""

import json
import time
import urllib.request

import pandas as pd


# --- 1. Ler um endereço que devolve JSON ----------------------------
# As APIs às vezes falham por um instante (erro 502 ou 503, por exemplo).
# Esta função tenta até 5 vezes, esperando um pouco mais a cada falha.
# As outras funções do arquivo usam esta, em vez de repetir o mesmo código.
def ler_json(url):
    """Baixa um endereço e devolve o JSON já convertido para listas e dicionários."""
    for tentativa in range(1, 6):
        try:
            with urllib.request.urlopen(url, timeout=120) as resposta:
                return json.loads(resposta.read().decode("utf-8"))
        # OSError: erros de rede e de HTTP. ValueError: a resposta veio,
        # mas não é JSON (por exemplo, uma página de erro do servidor).
        except (OSError, ValueError):
            if tentativa == 5:
                raise   # na última tentativa, desiste e mostra o erro
            time.sleep(10 * tentativa)   # espera 10, 20, 30 e 40 segundos


# --- 2. Baixar uma série do SGS -------------------------------------
# data_inicio="01/01/2010" é um valor padrão: vale quando a data não é informada.
#   baixar_sgs(433)                -> desde 01/01/2010
#   baixar_sgs(433, "01/01/2020")  -> desde 01/01/2020
def baixar_sgs(codigo, data_inicio="01/01/2010"):
    """Baixa uma série do SGS e devolve uma tabela com as colunas data e valor.

    codigo: número da série no SGS (433 é o IPCA, por exemplo).
    data_inicio: primeira data desejada, em texto, no formato dia/mês/ano.
    """
    registros = ler_json(
        f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
        f"?formato=json&dataInicial={data_inicio}"
    )

    # Data e valor chegam como texto: convertemos para data e para número
    return (
        pd.DataFrame(registros)
        .assign(
            data=lambda t: pd.to_datetime(t["data"], format="%d/%m/%Y"),
            valor=lambda t: pd.to_numeric(t["valor"]),
        )
        [["data", "valor"]]
        .sort_values("data", ignore_index=True)
    )


# --- 3. Baixar o IPCA por grupo, do IBGE ----------------------------
# Tabela 7060 do SIDRA (IPCA a partir de janeiro de 2020), no Brasil (N1).
# Variáveis: 63 = variação no mês, 2265 = acumulada em 12 meses, 66 = peso.
# Classificação 315: o índice geral (7169) e os nove grupos de produtos e serviços.
GRUPOS_IPCA = {
    7169: "Índice geral",
    7170: "Alimentação e bebidas",
    7445: "Habitação",
    7486: "Artigos de residência",
    7558: "Vestuário",
    7625: "Transportes",
    7660: "Saúde e cuidados pessoais",
    7712: "Despesas pessoais",
    7766: "Educação",
    7786: "Comunicação",
}


def baixar_ipca_grupos(periodo="-1"):
    """Baixa do IBGE o IPCA do índice geral e dos nove grupos.

    periodo: "-1" é o último mês divulgado; "202611" é novembro de 2026;
    "-12" são os 12 últimos meses.
    Devolve uma linha por grupo e mês, com as colunas data, grupo,
    variacao_mes, variacao_12m e peso (todas em %).
    """
    categorias = ",".join(str(c) for c in GRUPOS_IPCA)
    url = (
        "https://servicodados.ibge.gov.br/api/v3/agregados/7060"
        f"/periodos/{periodo}/variaveis/63|2265|66"
        f"?localidades=N1[all]&classificacao=315[{categorias}]"
    )
    nomes_variaveis = {"63": "variacao_mes", "2265": "variacao_12m", "66": "peso"}

    # A resposta vem em camadas: variável -> grupo -> {mês: valor}.
    # Os loops abaixo transformam isso em uma linha por variável, grupo e mês.
    linhas = []
    for variavel in ler_json(url):
        for resultado in variavel["resultados"]:
            codigo_grupo = int(next(iter(resultado["classificacoes"][0]["categoria"])))
            for mes, valor in resultado["series"][0]["serie"].items():
                linhas.append({
                    "data": pd.to_datetime(mes, format="%Y%m"),
                    "grupo": GRUPOS_IPCA[codigo_grupo],
                    "variavel": nomes_variaveis[variavel["id"]],
                    # Sem dado, o IBGE manda "..." ou "-"; errors="coerce" vira NaN
                    "valor": pd.to_numeric(valor, errors="coerce"),
                })

    # pivot_table põe cada variável em sua própria coluna
    return (
        pd.DataFrame(linhas)
        .pivot_table(index=["data", "grupo"], columns="variavel", values="valor")
        .reset_index()
        .rename_axis(columns=None)
    )


# --- 4. Acumular em 12 meses ----------------------------------------
# Não basta somar as 12 variações: cada alta incide sobre preços que já
# subiram antes (juros sobre juros). Por isso multiplicamos os fatores.
def acumular_12m(variacoes):
    """Recebe as variações mensais (em %) e devolve o acumulado em 12 meses (em %).

    variacoes: coluna de uma tabela, com um valor por mês, em ordem de data
    e sem meses faltando. Os 11 primeiros resultados ficam vazios (NaN),
    porque ainda não há 12 meses para acumular.
    """
    # 0,75% vira o fator 1.0075
    fatores = 1 + variacoes / 100

    # rolling(12) é uma janela que anda mês a mês, sempre com os 12 últimos;
    # prod() multiplica os 12 fatores que estão dentro dela
    produto = fatores.rolling(12).apply(lambda janela: janela.prod())

    # O caminho de volta: o fator 1.0418 vira 4,18%
    return (produto - 1) * 100
