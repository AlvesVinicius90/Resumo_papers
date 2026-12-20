---
titulo: "Long-run Uncovered Interest Parity in Emerging Markets"
autores: [Alessandro Rebucci, Sinem Yagmur Toraman, Giorgio Valente]
ano: 2026
fonte: "NBER WP 36052 (lido: rascunho ABFER de 2026-01-07)"
url: "https://www.nber.org/papers/w36052"
pdf: "pdfs/AC26P1033_Long-run-Uncovered-Interest-Parity-in-Emerging-Markets.pdf"
lido_em: 2026-12-19
tipo: "empírico"
tags: [uip, carry, fx, emerging-markets, credit-risk, cds, sovereign-risk, brl, term-structure]
relevancia: 4
confianca: "média"
brasil: "sim"
replicavel_br: "media"
estudo_br: ""
---

# Long-run Uncovered Interest Parity in Emerging Markets

**Alessandro Rebucci (Johns Hopkins Carey), Sinem Yagmur Toraman (Johns Hopkins), Giorgio Valente (HKIMR/HKMA)** · NBER WP 36052 · 2026 · [link](https://www.nber.org/papers/w36052)

> **Versão lida:** o PDF do NBER deu 403 (acesso de assinante). Li o rascunho aberto da conferência ABFER, datado de 7/jan/2026, com 3 autores ([PDF](https://abfer.org/media/abfer-events-2026/annual-conference/papers-immb/AC26P1033_Long-run-Uncovered-Interest-Parity-in-Emerging-Markets.pdf)). Segundo o resumo da página do NBER, a versão do NBER inclui um 4º autor (Nicolò Capirone) e usa dados até 2025. **Os números abaixo podem mudar na versão do NBER.** Aqui, a página do PDF coincide com a página impressa.

> **TL;DR:** nas 10 moedas emergentes de câmbio mais flutuante (o Brasil está entre elas), a paridade descoberta de juros falha até no horizonte de 5 a 10 anos: o coeficiente da depreciação sobre o diferencial de juros é negativo, ou seja, o carry longo "paga". Quando se controla pelo CDS soberano, o coeficiente sobe para perto de 1. Para quem investe, o carry longo em moeda emergente seria prêmio de risco de crédito soberano, e não almoço grátis. A evidência para esse segundo passo, porém, é mais fraca do que o paper sugere.

## Ideia central
No G10, a UIP falha no curto prazo, mas tende a valer em 7–10 anos (Chinn-Meredith, Lustig-Stathopoulos-Verdelhan). Nos emergentes, o desvio médio da UIP *cresce* com o prazo (Fig. 1, p. 3). Os autores argumentam que o yield longo em moeda local de um emergente embute risco de default soberano. Num modelo de não-arbitragem com mercados incompletos (à la Jiang-Krishnamurthy-Lustig 2021) e risco soberano (à la Du-Schreger 2016), a variação de longo prazo do câmbio é igual ao diferencial de juros *menos* o prêmio de crédito, somado a termos de convenience yield e a um termo quanto (p. 14–21). Se a regressão de UIP omite o risco de crédito, o β fica viesado para baixo (p. 21).

## Dados & período
- **Amostra:** G10 contra EM10, as 10 moedas emergentes mais flutuantes pela classificação Ilzetzki-Reinhart-Rogoff: Brasil, Chile, Colômbia, Israel, Coreia, México, Filipinas, Polônia, África do Sul e Tailândia. O EM14 acrescenta Indonésia, Peru, Rússia e Turquia; Grécia e Itália servem de comparação (p. 9). Dados mensais de 2000 a 2023, sujeitos a disponibilidade (p. 9–10). No 10Y, perdem-se até 120 observações no fim da amostra (p. 10). A curva do Brasil só começa em 2007m3 (Tab. 2A, p. 46).
- **Fontes de dados:** yields zero-cupom de Bloomberg e Refinitiv (para o Brasil, "BRL Brazil Govt Benchmark (IYC393)"; Tab. 2A, p. 46); câmbio em médias mensais; CDS soberano em US$ de 2000 a 2020; ratings S&P; desvios de CIP de Du-Im-Schreger (p. 9–11, 24).
- **Método:** regressão de Fama em horizonte longo, Δs(t, t+k) = β·(i\* − i^US)(t, k) + efeito fixo, com k de 3M a 10Y. É estimada em painel (GMM) e país a país (eq. 1, p. 12), com erros-padrão por block bootstrap: bloco de 6 meses, 1.000 replicações, com reamostragem nas dimensões de tempo e de país (p. 48–49). Depois a regressão é aumentada com log do CDS ou com interação com o rating (eqs. 24–25, p. 28–29). Há também regressões mensais da variação do câmbio sobre inovações nos drivers do modelo (Tabs. 7–8, p. 25–26).

## Resultados
- **Sem controle de crédito, a LRUIP vale no G10 e falha no EM10** (Tab. 5, p. 12; o asterisco indica rejeição de β = 1):

| β (ep) | 3M | 1Y | 2Y | 3Y | 5Y | 7Y | 10Y |
|---|---|---|---|---|---|---|---|
| G10 | −0,238\* (0,661) | −0,339\*\*\* (0,418) | −0,152\*\*\* (0,287) | −0,110\*\*\* (0,224) | 0,184\*\*\* (0,249) | 0,581 (0,276) | 0,707 (0,189) |
| EM10 | −0,129\* (0,636) | −0,509\*\*\* (0,313) | −0,693\*\*\* (0,210) | −0,634\*\*\* (0,162) | −0,392\*\*\* (0,127) | −0,467\*\*\* (0,121) | −0,571\*\*\* (0,095) |
| **BRL** (Tabs. 6A–12A, p. 50–56) | −0,175 (1,703) | −0,692 (1,083) | −0,627\*\* (0,721) | −0,492\*\* (0,596) | 0,232 (0,559) | −0,061 (0,702) | – |

  No G10, β = 1 não é rejeitado em 7Y e 10Y. No EM10, β = 1 é rejeitado em todos os prazos; no 3M, só a 10% (p. 13). Itália e Grécia mostram padrão parecido com o dos emergentes (Tab. 6, p. 14). Em média, no 5Y o desvio da UIP do EM10 é de 8,44%, para um diferencial de juros de 19,00%, ambos acumulados no horizonte (Tabs. 3A e 5A, p. 47).
- **Controlando pelo crédito, o β do 5Y vai para perto de 1** (EM10, 2000M1–2020M1; Tab. 9, p. 29 = Tab. 21A, p. 62):
  - Sem controle (col. 1), β = −0,430 (0,187).
  - Com log do CDS 5Y (col. 3), β = 0,734 (0,308) e o CDS entra com −2,144 (0,397). β = 1 deixa de ser rejeitado (p. 30).
  - Com controles de prêmio de risco cambial e de CIP médio dos AEs (col. 6), β = 0,728 (0,276) e o CDS vai para −1,105 (0,482), perto do −1 que a teoria prevê como custo de hedge (p. 30). R² = 0,230 com N = 1.275.
  - Com interação com o rating (col. 2), β = 1,133 (0,640) e a interação entra com −0,243 (0,081): quanto pior o rating, mais negativo o efeito do diferencial (p. 30–31).
  - Fora do 5Y o resultado enfraquece. No 1Y, com CDS, β = 0,875 (0,548) (Tab. 23A, p. 63). No 7Y, β = 0,466 (0,296), e β = 1 é rejeitado a 10% (Tab. 24A, p. 64). Os autores atribuem isso à maior liquidez do vértice de 5 anos, tanto nos títulos quanto no CDS (p. 31). Nos AEs, o controle de crédito não tem o mesmo papel (Tab. 25A, p. 64).
- **Mês a mês, moeda emergente se comporta como ativo de crédito** (médias do grupo, 2003m1–2020m1, N = 204):
  - A ΔCDS sozinha explica R² = 0,528 da variação cambial do EM10, com coef. 1,728 (0,115); nos AEs, R² = 0,230 (Tab. 8, p. 26; Tab. 7, p. 25).
  - O term premium explica pouco nos EMs: R² = 0,023 (Tab. 8, p. 26).
  - A inovação no diferencial de juros tem sinal oposto ao dos AEs: −0,700 (0,129), contra 1,068 (0,205). Nos EMs, juro local mais alto vem junto com *depreciação* (p. 26).
- **Brasil na amostra:**
  - O rating S&P de longo prazo do Brasil é o pior do EM10, com média de 10,32 na escala em que 1 = AAA, contra 6,65 do EM10 (Tab. 4, p. 11). O CDS 5Y médio é de 186,95 bps (Tab. 2, p. 10).
  - No 5Y, o diferencial médio acumulado é de 47,22%, a depreciação de 42,04% e o prêmio de UIP de apenas 5,18%, com desvio-padrão de 22,37 e 142 observações (Tab. 30A, p. 87).
  - A reta ajustada verde da Fig. 2 exclui Brasil e Filipinas (p. 4).

## Leitura para mercado
Não é um paper de estratégia: não há custos, nem out-of-sample, nem carteira. A leitura é de precificação:
- **Carry longo em EM é prêmio de crédito.** O EM10 entregou, em média, 8,44% acumulados em 5 anos acima da UIP (Tab. 3A, p. 47), ≈ 1,7 p.p./ano *(cálculo meu)*. Pelo paper, isso remunera risco soberano.
  - No BRL, o prêmio foi de só 5,18% em 5 anos, ≈ 1 p.p./ano *(cálculo meu)*, com desvio-padrão de 22,37 e janelas que vão de −38,20% a +73,18% (Tab. 30A, p. 87). Ou seja, de 2007 a 2023 a depreciação comeu quase todo o diferencial, e o risco foi enorme.
- **CDS alto é ponto de entrada (leitura minha).** Na regressão de 5Y, dado o diferencial, o CDS entra com sinal negativo: CDS alto hoje vem seguido de menos depreciação à frente (Tab. 9, p. 29). Os autores leem isso como mistura de prêmio de risco com custo de hedge (p. 30). A resposta prática seria "carry condicionado ao spread", mas é um resultado dentro da amostra, sem teste fora dela.
- **Hedge:** no curto prazo, a moeda emergente anda com o CDS (R² 0,528; Tab. 8, p. 26). Cenários de estresse devem mover câmbio e spread soberano juntos. Além disso, a alta de juro local não sustenta a moeda nesses países (sinal negativo, p. 26).
- **Horizonte:** é um resultado de 5 anos. Não serve para trade tático, e sim para a política de hedge cambial de longo prazo e para a leitura de "quão barato" está o diferencial longo.

## Risco de data mining / replicação
- **Ressalva dos autores:** o CDS é o de dívida em US$, não em moeda local, e por isso ignora o "twin default"; os autores usam o rating em moeda local como robustez (p. 24).
- **Ressalva dos autores:** as regressões aumentadas param em 2020M1 para excluir a Covid (p. 30). Foi justamente um choque com alta de CDS e depreciação forte nos EMs.
- **Ressalva dos autores, com leitura minha:** o resultado funciona no 5Y e não no 1Y nem no 7Y (p. 31). A explicação por liquidez é plausível, mas também é o padrão de quem escolhe o vértice que deu certo.
- **Ressalva minha (inferência):** o bootstrap usa blocos de 6 meses (p. 48), mas o erro de uma regressão de 5Y com dados mensais sobrepostos é um MA(59). Blocos curtos assim devem *subestimar* os erros-padrão. Isso enfraquece as rejeições ("LRUIP falha no EM10"; CDS significativo). Já a não-rejeição de β = 1 é, por construção, evidência fraca: na col. 3, o IC de 95% vai de ~0,13 a ~1,34 *(cálculo meu: 0,734 ± 1,96 × 0,308)*.
- **Ressalva minha (interação com rating):** na col. 2, o β = 1,133 é a inclinação no rating 0, fora da escala. Supondo a mesma escala da Tab. 4, a inclinação implícita é de ≈ −0,48 no rating médio do EM10 (6,65) e de ≈ −1,38 no rating do Brasil (10,32) *(cálculo meu, com números das p. 11 e 29)*. Lida ao pé da letra, essa especificação diz que a LRUIP *falha* nos ratings típicos de EM, e não que ela vale.
- **Ressalva minha (país a país):** o β do BRL no 5Y usa 142 observações sobrepostas, o equivalente a ~2,4 janelas independentes de 5 anos *(cálculo meu)*. Com ep de 0,559, não distingue β = 0 de β = 1 (Tab. 10A, p. 54).
- **Replicar o original:** os yields e o CDS vêm de Bloomberg e Refinitiv (pagos). Não vi menção a código ou a pacote de dados.

## Implicações práticas
- **Alocação / portfólio:** ao avaliar o carry longo em BRL (ou em qualquer EM), use o diferencial *líquido* do spread soberano, não o bruto. No diferencial bruto, a média histórica do BRL quase não pagou o risco (Tab. 30A, p. 87).
- **Risco / hedge:** trate a exposição cambial em EM como exposição de crédito soberano. O CDS (ou o EMBI) é o hedge natural, e o estresse deve ser simulado em conjunto.
- **Juros e macro:** nos EMs, juro mais alto vem junto com moeda mais fraca (Tab. 8, p. 26). O diferencial de juros sozinho não prevê apreciação; o que importa é o diferencial menos o prêmio soberano.

## Seria aplicável ao Brasil? Se sim, como replicar
**Aplicável:** sim · **Replicabilidade com dados públicos:** média · **Prioridade para estudo de caso:** média

**O mecanismo vale aqui?** Sim, e o Brasil é o caso extremo da própria amostra: tem o pior rating do EM10 (Tab. 4, p. 11) e um CDS 5Y médio de 186,95 bps (Tab. 2, p. 10). O canal "juro alto → risco de default → moeda fraca" é o mesmo de Blanchard (2004) para 2002–03. Três diferenças pesam:
- O prêmio da curva local mistura risco fiscal, de inflação e de "redenominação". O CDS em US$ não captura isso, como os próprios autores reconhecem (p. 24).
- O BCB intervém com swaps cambiais, o que pode amortecer a relação câmbio-CDS em episódios específicos.
- Houve quebras de regime (2008, 2015–16, 2020) e controles de capital, como o IOF sobre a entrada estrangeira em renda fixa no início dos anos 2010, que mexem com o carry.

**Hipótese para o Brasil:**
- **Regressão de 5Y:** com amostra mais longa (2003–2026), o β incondicional do BRL deve ficar perto de zero ou negativo; com o EMBI como controle, deve subir em direção a 1, com o spread entrando negativo. A expectativa é de pouca significância nos dois casos.
- **Regressão mensal:** a ΔEMBI deve explicar uma parcela grande da variação do BRL, possivelmente acima do R² médio do EM10. A Δ do diferencial deve ter sinal negativo nos episódios fiscais (2002, 2015, 2024) e talvez positivo nos períodos calmos, o que é testável por subamostra.

**Evidência local:**
- Blanchard (2004) argumenta que, em 2002–03, a alta de juros pode ter depreciado o real por elevar o risco de default ([NBER w10389](https://www.nber.org/papers/w10389); conferido pelo resumo da página, não li o PDF).
- Um working paper do BCB usa a UIP com o spread do C-Bond como prêmio de risco para prever o câmbio, com dados mensais desde 1999 ([BCB WPS 42](https://www.bcb.gov.br/pec/wps/port/wps42.pdf); conferido pelo resumo da busca, não li o PDF).
- Uma dissertação de mestrado analisa o BRL de 2012 a 2022 pela UIP, com o CDS como proxy de risco-país ([Menezes 2023, IDP](https://repositorio.idp.edu.br/bitstream/123456789/5025/1/DISSERTA%C3%87%C3%83O_Alan%20Coaglio%20Silva%20Menezes_MESTRADO%20EM%20ECONOMIA.pdf); idem).
- Não achei, em busca rápida, teste brasileiro de UIP no horizonte de 5 anos.

**Receita de replicação:**

| No paper | Equivalente no Brasil | Fonte (`br_dados`) | Desde | Ressalva |
|---|---|---|---|---|
| Δs: log do câmbio (média mensal) contra o US$ (p. 9–10, 12) | PTAX venda diária, transformada em média mensal | `sgs(1)` | 2000-01 (conferido até 2026-12-18) | – |
| Zero-cupom soberano 5Y do BRL (Bloomberg IYC393, desde 2007m3; p. 46) | Curva DI x pré da B3 no vértice de 1260 du (flat-forward) | `vertices_b3(curva_b3(freq="M"), du=[1260])` | 5Y: 2003-01 em diante, sem buracos (conferido) | É a curva DI (mercado), não a soberana do Bloomberg. Coincide com a curva do NEFIN no período comum (conferido em 2015). Como checagem, use o Tesouro prefixado: no TD não há título com 4–6 anos até o vencimento em 2010, 2013 e 2014 (conferido) |
| Zero-cupom 5Y dos EUA | Curva GSW do Fed (SVENY05) ou, como aproximação, DGS5 (par) | GSW: fora do `br_dados` ([CSV](https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv), acessível hoje); `fred("DGS5")` | DGS5: 1990-01 (início padrão do `br_dados`; conferido até 2026-12-17) | DGS5 é yield par, não zero-cupom (diferença pequena no 5Y). O FRED deu 403 intermitente hoje |
| Log do CDS soberano 5Y em US$ (p. 28) | EMBI+ Risco-Brasil (bps), em log | `ipea("JPM366_EMBI366")` | 1994-04 (conferido), **inativa desde 2024-07-30** | Spread de bônus em US$, não CDS. Depois de 2024-07, só o CDS 5Y, que é pago |
| Rating S&P de longo prazo (p. 11, 29) | Histórico de ratings S&P do Brasil, codificado à mão | fora do `br_dados` | – | Poucas mudanças: quase não há variação temporal num país só |
| Prêmio de risco cambial e CIP médio dos AEs (Tab. 9, col. 6; p. 30) | Mesmo CIP médio dos AEs (Du-Im-Schreger) | fora do `br_dados`; disponibilidade pública não verificada | – | Opcional |
| (extra) Desvio de CIP do próprio BRL | Cupom cambial limpo da B3 contra a Libor/SOFR em US$ | `taxas_b3(dia)`, curva `DOC` | 2003 (curva presente no arquivo de 2003-01-02) | Convenção do cupom (linear 360) a conferir; a taxa em US$ fica fora do `br_dados` |

- **Especificação:**
  - **(A) Teste central, eq. 1 e eq. 24 (p. 12 e 28), só para o BRL:** Δs(t, t+60) = α + β·(i5Y_BR − i5Y_US) [+ γ·log EMBI], com os yields acumulados no horizonte, como no paper (log(1 + y) do prazo k; p. 12), e com HAC de ≥ 60 lags (`econ_br.ols_hac`). Como checagem, block bootstrap com bloco ≥ 60 e a estimativa só com janelas não sobrepostas.
  - **(B) Inovações, eqs. 21–22 (Tab. 8, p. 26):** Δs mensal sobre Δ do diferencial 5Y, ΔEMBI e Δ do term premium relativo (5Y − 1Y, BR menos EUA), por OLS HAC, com subamostras (antes e depois de 2015).
  - **(C) Descritivo:** atualizar a Tab. 30A para o BRL de 2003 a 2026, com o prêmio realizado de 5 anos por mês de início, comparado ao EMBI no início da janela.
- **Amostra e poder:**
  - **(A):** inícios de 2003-02 a 2021-11, ≈ 226 meses, o equivalente a ≈ 3,8 janelas independentes de 5 anos *(cálculo meu)*. Na amostra do paper, o ep do BRL já é 0,559 (p. 54). **Não há poder** para separar β = 0 de β = 1, e o resultado será dominado por 2008, 2015 e 2020.
  - **(B):** 2003-02 a 2024-07, ≈ 257 meses *(cálculo meu)*. **Tem poder:** no EM10, o coef. da ΔCDS tem t ≈ 15 (1,728/0,115; p. 26).
  - **(C):** é descritivo e não tem teste.
- **Obstáculos:**
  - ~~Montar uma curva 5Y consistente (emenda NEFIN → TD)~~: resolvido em 2026-12-19 com `curva_b3()`. Resta a diferença conceitual entre curva DI (mercado) e curva soberana.
  - O EMBI está inativo desde 2024-07, e o CDS é pago.
  - O FRED oscila (403); desde 2026-12-19, o `br_dados.fred()` tenta de novo com espera. O GSW é baixado direto do site do Fed.
  - Quebras de regime (2008, 2015–16, 2020).
- **Esforço:** 1–2 dias para (A)–(C).

## Avaliação
- **Veredito:** acompanhar
- **Confiança:** média. Os fatos estilizados são sólidos: desvio de UIP crescente com o prazo nos EMs (p. 47) e moeda emergente movida por CDS (Tab. 8, p. 26). Já a conclusão central ("a LRUIP vale com controle de crédito") se apoia em não-rejeições com erro-padrão largo, num único vértice (5Y), e numa interação que, lida ao pé da letra, diz o contrário para ratings típicos de EM. A inferência com blocos de 6 meses para horizonte de 60 meses também me preocupa.
- **Perguntas em aberto:**
  - A versão do NBER, com dados até 2025 e possivelmente incluindo a Covid e 2022, mantém o β ≈ 0,73 com CDS?
  - O resultado sobrevive a uma inferência própria para horizonte longo (Hodrick, janelas não sobrepostas, bloco ≥ 60)?
  - O spread soberano prevê o excesso de retorno do carry fora da amostra?
  - Uma medida de risco em moeda local (rating local, ou o spread entre a curva soberana e o DI) muda o resultado no caso do Brasil?
