---
titulo: "Is the Neutral Rate Recoverable from the Yield Curve?"
autores: [Kasper Jørgensen, Don H. Kim]
ano: 2026
fonte: "FEDS 2026-076"
url: "https://www.federalreserve.gov/econres/feds/is-the-neutral-rate-recoverable-from-the-yield-curve.htm"
pdf: "pdfs/2026076pap.pdf"
lido_em: 2026-12-19
tipo: "método"
tags: [neutral-rate, i-star, term-structure, affine-models, term-premium, treasuries, surveys, us]
relevancia: 4
confianca: "média"
brasil: "parcial"
replicavel_br: "media"
estudo_br: ""
---

# Is the Neutral Rate Recoverable from the Yield Curve?

**Kasper Jørgensen (BCE), Don H. Kim (Fed Board)** · FEDS 2026-076 · 2026 · [link](https://www.federalreserve.gov/econres/feds/is-the-neutral-rate-recoverable-from-the-yield-curve.htm)
*Páginas citadas = página do PDF (o número impresso é 1 a menos).*

> **TL;DR:** um modelo afim gaussiano com um fator de raiz unitária extrai da curva de Treasuries o juro neutro nominal (i*). As *variações* do i* saem precisas, mas o *nível* não, a menos que se ancore com surveys. Para quem investe, o recado é que o 5y5y forward é um termômetro ruim do neutro: a maior parte do que ele mexe é term premium.

## Ideia central
Se i* é um fator de risco precificado, ele está "dentro" da curva. Num modelo afim, os yields são função linear dos fatores latentes, e os coeficientes dessa função dependem só dos parâmetros risk-neutral (Q). Os parâmetros Q são bem estimados pelo cross-section, enquanto os do mundo real (P) sofrem com a persistência dos juros. Então dá para "inverter" a curva e recuperar o fator de raiz unitária, que por construção é a expectativa de juro curto no horizonte infinito, ou seja, i* (eq. 12–14, p. 9–10; argumento na seç. 2.4, p. 12–15). Só a hipótese de não-arbitragem é necessária; a hipótese das expectativas não é.

## Dados & período
- **Amostra:** EUA, mensal (último dia útil), jan/1983–jun/2024 (p. 16). Yields zero-cupom de 3m, 6m, 1, 2, 3, 5, 7 e 10 anos (p. 15).
- **Fontes de dados:** T-bills do H.15 e curva Gürkaynak-Sack-Wright do Fed (p. 15). Surveys: Blue Chip Financial Forecasts para a T-bill de 3m em 6m, 12m e 5–10 anos à frente; a pergunta de 5–10 anos só existe 2x por ano (p. 16).
- **Método:** modelo afim gaussiano maximamente flexível (MF) de 3 e 4 fatores com ϕP₁₁ = 1 (raiz unitária), estimado por máxima verossimilhança com filtro de Kalman com inicialização exata difusa (Koopman-Durbin; p. 17–18). Yields abaixo de 25 bps entram como faltantes por causa do lower bound (p. 19). Os erros de medida dos surveys são fixados em 20/30/50 bps (6m/12m/5–10a) (p. 17).

## Resultados
- **O nível é incerto e as variações são precisas.** Só com yields (MF-3f), o desvio-padrão em torno do i* é ~1,0 p.p. em média (p. 5); em 1983–2007 é ~0,9 p.p., contra ~1,9 p.p. do Laubach-Williams (p. 23). Quase toda essa incerteza é de parâmetros, não de filtragem (Fig. 3, p. 24). A parte que vem de ΦQ, que governa a dinâmica, fica abaixo de ~20 bps, e o grosso vem de µQ, que fixa o nível (p. 24).
- **Surveys resolvem o nível sem mudar a dinâmica.** Com surveys (MF-3f-S), o erro-padrão médio cai para ~15 bps, com IC de 95% de ~60 bps (p. 6, p. 26). O LW tem IC de ~8 p.p. (p. 6). Com erro de medida do survey longo de 75 ou 100 bps, o erro-padrão fica em ~25 e ~35 bps (p. 26). A trajetória do i* praticamente não muda; o survey só desloca o nível (p. 26).
- **Trajetória:** o i* caiu ~6 p.p. entre meados dos anos 1980 e meados de 2020 e subiu ~2 p.p. até meados de 2024 (p. 6). No fim da amostra, a alta foi mais forte no i* do modelo do que no do survey (p. 22). *Leitura minha da Fig. 5 (p. 47), aproximada:* em meados de 2024, MF-3f-S ≈ 4,2–4,3% contra o survey ≈ 3,1%.
- **O 5y5y forward não é i*** (Tab. 4, p. 42; Δ = variação em 6 meses):

| | RMSE vs survey (p.p.) | DP de Δi* | Corr(Δi*, Δsurvey) |
|---|---|---|---|
| Survey | – | 0,27 | – |
| 5y5y forward | 1,69 | 0,68 | 0,33 |
| MF-3f (só yields) | 0,82 | 0,31 | 0,55 |
| MF-3f-S | 0,40 | 0,30 | 0,46 |
| MF-4f-S | 0,45 | 0,34 | 0,44 |

- **Robustez (autores):** o modelo de 4 fatores não muda o i* nem o erro-padrão (p. 28–29). A hipótese de i* "unspanned" (Bauer-Rudebusch 2020) é rejeitada, com Wald = 17,5, 146 e 152 (p. 31). Os números de condição da inversão são moderados (23 a 74, contra 6299 em Joslin-Konchitchki; p. 31–32). O i* só do cross-section e o filtrado ficam praticamente sobrepostos fora do lower bound (Fig. 10, p. 32).

## Leitura para mercado
- **Duration:** não leia alta do 5y5y como alta do neutro. Na amostra, as variações de 6 meses do forward têm DP de 0,68 p.p., contra 0,30 do i* do modelo com surveys (Tab. 4, p. 42). Pelo modelo, o resto é term premium. Quem opera o miolo e a parte longa da curva deve separar os dois antes de concluir algo sobre o ciclo.
- **Stance da política (leitura minha):** se o mercado precifica um i* bem acima do survey, como em meados de 2024, a política parece menos restritiva para o mercado do que para os previsores, e o espaço implícito de cortes é menor. Isso afeta a precificação da taxa terminal.
- **Horizonte:** o i* anda devagar. O σ₁₁ do MF-3f implica DP de ~1,3 p.p. nas variações em uma década (p. 20), então serve para alocação estratégica, não para trade tático.

## Risco de data mining / replicação
Baixo risco de garimpo: é um modelo-padrão, com uma única restrição de identificação (raiz unitária), e os autores mostram que os resultados se mantêm com 3 ou 4 fatores e com vários erros de medida (p. 6, p. 28–29). Fragilidades:
- **Ressalva dos autores:** o resultado depende de a dinâmica Q ser estruturalmente estável (p. 33).
- **Ressalva minha:** não há exercício em tempo real. Os parâmetros são estimados com a amostra toda, então a precisão "real-time" do i* não foi testada.
- **Ressalva minha:** os parâmetros P são muito imprecisos (ex.: ϕP₃₂ = −1,17 com ep 5,52; Tab. 1, p. 39), embora os autores mostrem que isso pesa pouco no i*.
- **Ressalva minha:** o modelo gaussiano é homocedástico, e os autores evitam o pré-1985 justamente por isso (p. 16).
- **Replicar o original:** os yields são públicos, mas o Blue Chip é pago, e o paper não menciona código.

## Implicações práticas
- **Alocação / portfólio:** use as *variações* de um i* extraído da curva como sinal lento para a duration estratégica. Para o *nível*, ancore em survey.
- **Risco / hedge:** um movimento do forward longo sem movimento do i* é term premium, risco que tende a reverter. Um movimento do i* é deslocamento permanente, e o hedge muda.
- **Juros e macro:** o gap entre o i* de mercado e o i* de survey é um indicador de quanto o mercado discorda do consenso sobre o "piso" do ciclo.

## Seria aplicável ao Brasil? Se sim, como replicar
**Aplicável:** parcialmente · **Replicabilidade com dados públicos:** média · **Prioridade para estudo de caso:** média

**O mecanismo vale aqui?** A parte técnica (não-arbitragem e fator de raiz unitária) vale para qualquer curva nominal líquida, e o Brasil tem uma vantagem: nunca houve lower bound (a meta Selic mínima foi 2,0%, em 2020-08). A identificação, porém, é mais frágil aqui, por três motivos:
- **π\* menos ancorado.** O i* nominal brasileiro mistura r* com a credibilidade da meta, então é a soma dos dois que está sendo medida.
- **Prêmio que muda de regime.** Os prêmios fiscal, de inflação e de câmbio são grandes e mudam de patamar (2002, 2015–16, 2024). O modelo só admite term premium *estacionário*, então qualquer deslocamento persistente do prêmio tende a ser classificado como i*.
- **Volatilidade.** A volatilidade muda de regime, o que pesa contra a hipótese gaussiana homocedástica.

**Hipótese para o Brasil:** as *variações* do i* devem ser recuperáveis. O nível, sem Focus, deve ser ainda mais incerto que nos EUA, por ter amostra menor e mais quebras. Se o i* estimado saltar nos episódios fiscais (2015, fim de 2024), é sinal de contaminação por prêmio de risco persistente e não de mudança do neutro. Esse seria o teste de falsificação.

**Evidência local:**
- O BCB já usa uma medida de neutro *real* extraída da curva: NTN-B descontada do term premium estimado pelo ACM (modelo afim gaussiano estacionário). No grupo "5 a 10 anos", essa medida foi de 5,7% (2023T2) para 5,6% (2024T2), e a mediana de todas as medidas foi de 4,8% para 5,0% ([RI jun/2024, boxe](https://www.bcb.gov.br/content/ri/inflationreport/202406/ri202406b11i.pdf); conferido no PDF).
- Um preprint de autor único, que combina vários modelos incluindo um modelo de curva em espaço de estado, chega a um "proxy operacional" de neutro real de 9,48% a.a. em mai/2026. O próprio autor avisa que o número reflete o ciclo restritivo e o prêmio de risco, não um neutro estrutural ([Santos 2026, arXiv 2606.19000](https://arxiv.org/abs/2606.19000); conferido no abstract). Isso ilustra o risco de contaminação descrito acima.
- Não encontrei, em busca rápida, estudo brasileiro com fator de raiz unitária num modelo afim.

**Receita de replicação:**

| No paper | Equivalente no Brasil | Fonte (`br_dados`) | Desde | Ressalva |
|---|---|---|---|---|
| Zero-cupom 3m–10a (GSW + H.15), fim de mês, p. 15 | **(preferível, desde 2026-12-19)** Curva DI x pré da B3 nos vértices 63, 126, 252, 504, 756, 1260, 1764 e 2520 du | `vertices_b3(curva_b3(freq="M"))` | Até 5a: 2003-01; 10a: 2005-09 (conferido) | É curva DI (mercado), não soberana; a GSW também é de Treasuries, então a diferença é conceitual |
| (alternativa) idem | Curva prefixada zero-cupom: LTN (já é zero-cupom) mais bootstrap das NTN-F, interpolada (ex.: Svensson) | `tesouro("Tesouro Prefixado")`, `tesouro("Tesouro Prefixado com Juros Semestrais")` | LTN 2004-12; NTN-F até ~10a a partir de 2007 | Taxas de balcão do TD (com spread), mediana de 5 LTN por data |
| Survey da T-bill 3m em 6m e 12m, p. 16 | Focus Selic por reunião do Copom | `focus(tipo="selic")` | 2004-11 | Por reunião, não por horizonte fixo: precisa interpolar |
| Survey 5–10a à frente, 2x/ano, p. 16 | Focus Selic de fim de ano, até t+5 (hoje até 2031) | `focus("Selic", "anuais")` | 2002 | Horizonte máximo ~5a, menor que 5–10a, mas com frequência semanal (melhor que 2x/ano) |
| Juro curto | Selic over anualizada | `sgs(1178)` | 1994 | – |

- **Especificação:** MF-3f-S (eqs. 1–9 e 25, normalização eq. 11, ϕP₁₁ = 1; p. 7–17) por máxima verossimilhança no `MLEModel` do statsmodels, que tem inicialização exata difusa. Isso fica fora do `econ_br.py`, então o modelo precisa ser escrito do zero. Há uma **versão leve**, que roda em horas e testa o recado de mercado: reproduzir a Tab. 4 com o forward 3y3y da curva do TD e o Focus Selic t+4/t+5. Se a variação do forward for muito maior que a do Focus, o 3y3y brasileiro também é dominado por term premium.
- **Amostra e poder:** com a curva da B3 (10a desde 2005-09), o mensal até 2026-11 dá ~255 meses; com o TD (2007–2026), ~235. Nos EUA são 498 (1983–2024). Mesmo nos EUA, só com yields, o nível já tem ep ~1 p.p. (p. 5). No Brasil o nível só sai com o Focus. As variações devem ter poder razoável. A comparação de Δ (versão leve) tem ~40 semestres sem sobreposição, ou mais se usar janelas mensais sobrepostas com HAC.
- **Obstáculos:** a curva já não é problema (curva DI x pré da B3 desde 2003, via `curva_b3`); quebras (2008, 2015–16, 2020) e heterocedasticidade; código não disponível.
- **Esforço:** semana+ para o modelo completo; horas para a versão leve.

## Avaliação
- **Veredito:** acompanhar
- **Confiança:** média. A econometria é cuidadosa e a robustez é boa. Mas falta um teste em tempo real, a estabilidade de Q é premissa, e é um único país e amostra.
- **Perguntas em aberto:**
  - O i* do modelo em tempo real, com os parâmetros reestimados recursivamente, mantém a precisão?
  - A alta de 2020–2024 acima do survey é neutro ou prêmio persistente classificado como i*?
  - O Fed ou os autores vão publicar a série?
