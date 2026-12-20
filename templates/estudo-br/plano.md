---
paper: ""            # título do paper original
ficha: ""            # biblioteca/<ano>/<slug>.md
criado_em: AAAA-MM-DD
status: plano        # plano | dados | analise | concluido | abandonado
---

# Plano: {título curto} no Brasil

> Escrito **antes** de olhar qualquer resultado brasileiro. Mudanças posteriores vão para
> "Desvios do plano", com data e motivo. É isso que separa replicação de garimpo.

## 1. Pergunta
{Uma frase: o resultado X do paper vale no Brasil?}

## 2. O que o paper acha (o alvo)
- **Resultado principal:** {magnitude, t-stat, amostra; p. N}
- **Especificação:** {equação, p. N: variável dependente, regressores, controles, frequência, erros-padrão}
- **Tabela/figura de referência:** {Tabela N, p. N}: é contra ela que vamos comparar.

## 3. Hipótese para o Brasil
{O que esperamos e por quê (mecanismo). Diga também o que nos faria concluir que **não** vale aqui.}

## 4. Mapeamento de dados

| Variável no paper | Proxy no Brasil | Chamada `br_dados` | Unidade | Período | Ressalva |
|---|---|---|---|---|---|
| | | | | | |

## 5. Amostra
- **Período:** {início–fim} · **Frequência:** {} · **N esperado:** {}
- **Por que esse início:** {disponibilidade de dados, regime (metas de inflação 1999, câmbio flutuante 1999, NEFIN 2001...)}
- **Exclusões:** {}

## 6. Especificação principal (fixa)
{Exatamente o que vai rodar: equação, controles, lags, tipo de erro-padrão. Uma única especificação principal.}

## 7. Critério de "replicou"
- **Replica:** {mesmo sinal e significante a 5%, magnitude dentro de [a, b]...}
- **Replica parcialmente:** {mesmo sinal, sem significância; ou só numa subamostra}
- **Não replica:** {sinal oposto ou efeito ~0 com IC estreito}
- **Inconclusivo:** {IC largo demais para distinguir zero de efeito do tamanho do paper}

## 8. Robustez planejada (no máximo 5)
1. {Subamostra: ex. pré e pós-2016}
2. {Proxy alternativa}
3. {Placebo / falsificação}
4. {}

## 9. Poder
{Com N e a volatilidade dos dados brasileiros, qual o erro-padrão esperado? O efeito do paper seria detectável? Conta aproximada.}

## Desvios do plano
<!-- AAAA-MM-DD: o que mudou e por quê (ex.: série X descontinuada, troquei por Y). -->
