---
paper: ""
ficha: ""
estudo: estudos/<slug>/
concluido_em: AAAA-MM-DD
resultado: ""      # replica | replica-parcialmente | nao-replica | inconclusivo
tags: []
---

# {Título curto} no Brasil

**Paper original:** {Autores} ({ano}), *{Título}*, {fonte}. Ficha: [{slug}](../../biblioteca/<ano>/<slug>.md)

> **Resumo:** {3 frases: o que testamos, o que achamos (com o número principal) e o que isso muda para quem investe no Brasil.}

## Veredito
**{Replica | Replica parcialmente | Não replica | Inconclusivo}**, segundo o critério fixado no plano (seção 7). {1–2 frases.}

## Paper × Brasil

| | Paper ({país}, {período}) | Brasil ({período}) |
|---|---|---|
| Efeito principal | {coef (t), p. N} | {coef (t)} |
| N | | |
| R² / outra métrica | | |

## O que fizemos
- **Pergunta e hipótese:** {do plano}
- **Dados:** {proxies usadas e por quê; o que difere do paper}
- **Especificação:** {igual ao paper ou adaptada; o que mudou}
- **Desvios do plano:** {nenhum | lista com motivo}

## Resultados
{Tabela principal (copiada de resultados/principal.md) e figura central. Interprete magnitudes em unidades econômicas: bps, % a.a., Sharpe.}

![{descrição}](figuras/{nome}.png)

## Robustez
{Tabela ou lista: cada teste do plano e se o resultado se mantém. Inclua os que não se mantêm.}

## Por que o Brasil é (ou não é) diferente
{Interpretação: o mecanismo que explica a semelhança ou a diferença. Separe o que é evidência do estudo do que é conjectura.}

## Implicações para investimento
- **Aplicação:** {o que dá para fazer com isso: sinal, hedge, leitura de juros/câmbio}
- **Cuidados:** {custos, capacidade, estabilidade do resultado, regime}

## Limitações
{Proxies imperfeitas, amostra curta, quebras estruturais, poder estatístico.}

## Próximos passos
{O que estenderia ou fortaleceria o resultado; dados pagos que resolveriam as lacunas.}

---
*Reproduzir:* `uv run estudos/<slug>/analise.py` · dados em `dados/`, tabelas em `resultados/`.
