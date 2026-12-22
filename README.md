# Relatório de inflação: o IPCA em detalhe

Relatório em Quarto com dados do IBGE e do Banco Central, publicado em HTML e PDF:

- [Relatório em HTML](https://analisemacro.github.io/relatorio-bcb/relatorio.html)
- [Relatório em PDF](https://analisemacro.github.io/relatorio-bcb/relatorio.pdf)

## O que o relatório mostra

1. O IPCA acumulado em 12 meses comparado à meta de inflação, desde 2018
2. O IPCA por grupo: peso, variação e contribuição de cada um
3. Os núcleos de inflação (EX0, EX3, MS, DP e P55) e a média deles
4. O IPCA e o IGP-M em 12 meses
5. Alimentação no domicílio, bens industriais e serviços em 12 meses

## Arquivos

- `relatorio.qmd`: o relatório, que gera `relatorio.html` e `relatorio.pdf`
- `funcoes.py`: as funções que baixam os dados (`baixar_sgs` e `baixar_ipca_grupos`) e calculam o acumulado em 12 meses (`acumular_12m`)
- `estilo.css`: as cores azul e ciano da página

## Fontes

| Dado | Fonte | Código |
|---|---|---|
| IPCA | IBGE, via SGS/BCB | 433 |
| IPCA por grupo | IBGE, SIDRA | tabela 7060 |
| Meta de inflação | CMN, via SGS/BCB | 13521 |
| Núcleos EX0, EX3, MS, DP e P55 | SGS/BCB | 11427, 27839, 4466, 16122 e 28750 |
| Alimentação no domicílio, bens industriais e serviços | SGS/BCB | 27864, 27863 e 10844 |
| IGP-M | FGV, via SGS/BCB | 189 |

## Como gerar

Precisa de Python com `pandas`, `plotnine`, `tabulate` e `jupyter`, além do Quarto. No PowerShell, dentro desta pasta:

```powershell
$env:QUARTO_PYTHON = (Get-Command python).Source
$env:PYTHONUTF8 = "1"
quarto render relatorio.qmd
```
