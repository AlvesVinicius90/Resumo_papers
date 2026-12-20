---
titulo: ""
autores: []
ano:
fonte: ""          # ex.: NBER WP 35986 · FEDS 2026-074 · BIS WP 1396
url: ""
pdf: ""            # caminho local em pdfs/
lido_em: AAAA-MM-DD
tipo: ""           # empírico | teórico | método | survey
tags: []           # ex.: [asset-pricing, momentum, us-equities]
relevancia:        # 1–5, para uso em mercado
confianca: ""      # alta | média | baixa
brasil: ""         # sim | parcial | nao: o resultado deveria valer no Brasil?
replicavel_br: ""  # alta | media | baixa | inviavel: dá para testar com dados públicos BR?
estudo_br: ""      # caminho do estudo de caso (preenchido pelo /estudo-br)
---

# {Título}

**{Autores}** · {Fonte} · {Ano} · [link]({url})

> **TL;DR:** {2 frases: o que acharam e por que importa para quem investe.}

## Ideia central
{Mecanismo ou hipótese em linguagem simples, 3–5 linhas.}

## Dados & período
- **Amostra:** {mercado, ativos, países, frequência, período}
- **Fontes de dados:** {CRSP, Compustat, Bloomberg, dados de bancos centrais...}
- **Método:** {regressão em painel, Fama-MacBeth, local projections, VAR, modelo estrutural... em 1 linha}

## Resultados
- {Resultado 1, com magnitude e página}
- {Resultado 2}
- {Resultado 3}

## Sobrevive a custos e capacidade?
{Para estratégias: custos de transação, turnover, capacidade, small caps, restrição a short. Em paper macro, troque o título por **Leitura para mercado**: o que muda para juros, câmbio, inflação implícita e spreads, e em que horizonte.}

## Risco de data mining / replicação
{Out-of-sample? Pós-publicação? Quantas especificações foram testadas? Código e dados disponíveis (onde)?}

## Implicações práticas
- **Alocação / portfólio:** {…}
- **Risco / hedge:** {…}
- **Juros e macro:** {…}

## Seria aplicável ao Brasil? Se sim, como replicar
**Aplicável:** {sim | parcialmente | não} · **Replicabilidade com dados públicos:** {alta | média | baixa | inviável} · **Prioridade para estudo de caso:** {alta | média | baixa}

**O mecanismo vale aqui?** {3–5 linhas. O que no mecanismo depende do mercado ou das instituições do país do paper, e como isso funciona no Brasil? Pense em: juros reais altos e Selic como ativo livre de risco atraente; indexação (NTN-B, IPCA); bolsa concentrada e pouco líquida, com poucas ações; câmbio flutuante com swaps do BCB; peso do investidor estrangeiro; dominância fiscal e prêmio de risco soberano; quebras de regime (1999, 2008, 2015–16, 2020).}

**Hipótese para o Brasil:** {O que esperamos achar e por quê: efeito mais forte, mais fraco, sinal oposto ou ausente.}

**Evidência local:** {Papers que testaram isso no Brasil, só se verificados (com link). Se não verificou, escreva "não verificado", e não cite de memória.}

**Receita de replicação** (omitir se "não"):

| No paper | Equivalente no Brasil | Fonte (`br_dados`) | Desde | Ressalva |
|---|---|---|---|---|
| {variável, p. N} | {proxy brasileira} | {ex.: `sgs(432)`, `nefin("fatores")`, `tesouro()`} | {ano} | {diferença de definição, lacuna} |

- **Especificação:** {regressão ou teste principal do paper (eq. X, p. N) e como fica no Brasil}
- **Amostra e poder:** {T disponível, nº de eventos ou ativos; o teste tem poder para detectar um efeito do tamanho do paper?}
- **Obstáculos:** {dado pago ou inexistente, frequência insuficiente, quebras estruturais}
- **Esforço:** {horas | 1–2 dias | semana+}

## Avaliação
- **Veredito:** {aplicar | acompanhar | só referência | descartar}
- **Confiança:** {alta | média | baixa}. {Por quê, em 1–2 linhas.}
- **Perguntas em aberto:** {o que checar antes de usar}
