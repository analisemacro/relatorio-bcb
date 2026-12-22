# Relatório de inflação com dados do Banco Central

Relatório em Quarto que baixa uma série de preços do SGS/Banco Central e mostra o último mês e o gráfico desde 2010. O IPCA é a série padrão.

- `relatorio.qmd`: o relatório, que gera `relatorio.html` e `relatorio.pdf`
- `funcoes.py`: a função `baixar_sgs`, que baixa uma série do SGS pelo código, e a `acumular_12m`

## Como gerar

Precisa de Python com `pandas`, `plotnine`, `jupyter` e `papermill`, além do Quarto.

```powershell
quarto render relatorio.qmd               # IPCA
quarto render relatorio.qmd -P serie:INPC # outra série cadastrada
```

Fonte dos dados: SGS/Banco Central (séries 433, 188 e 189).
