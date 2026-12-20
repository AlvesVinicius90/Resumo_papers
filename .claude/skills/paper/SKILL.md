---
name: paper
description: Lê um paper acadêmico de finanças ou economia (PDF, link ou ID do NBER/arXiv) e gera uma ficha estruturada com foco em mercado e investimentos, salva na biblioteca. Use quando o usuário pedir para ler, resumir ou fichar um paper.
argument-hint: <url | caminho.pdf | id NBER como w35986>
---

# /paper: ficha de leitura

Entrada: $ARGUMENTS
Se estiver vazia, pergunte qual paper ler.

## 1. Obter o texto
Na raiz do projeto, rode `uv run paper.py "<entrada>"`. O script baixa o PDF e grava um `.txt` com marcadores `=== p. N ===`, informando páginas, linhas e tokens estimados.
- **Paywall ou link sem PDF:** peça ao usuário para baixar o PDF e passar o caminho do arquivo.
- **Aviso de PDF escaneado:** leia o PDF direto com Read, usando `pages` (até 20 páginas por chamada).

## 2. Ler o paper inteiro
Leia o `.txt` completo, em blocos com offset/limit quando passar de ~2000 linhas. Não resuma só pelo abstract e pela introdução.
- **Tabelas:** costumam sair embaralhadas no texto. Para os números das tabelas principais, abra as páginas do PDF com Read (`pages: "N"`) e leia os valores na imagem.
- **Apêndice:** passe os olhos procurando robustez relevante (subamostras, out-of-sample, custos).

## 3. Escrever a ficha
Siga `templates/ficha.md`.
- **Idioma:** português, com termos técnicos em inglês quando forem o jargão (alpha, Sharpe ratio, SDF, term premium, local projections).
- **Números:** todo número vem do paper, com a página. Ex.: "alpha de 0,45%/mês (t = 3,1), p. 18". Não arredonde nem complete de memória.
- **Fidelidade:** as seções reportam o que o paper diz; só "Avaliação" é a sua opinião. Quando apontar uma fraqueza, diga se ela é dos autores (reconhecida no paper) ou sua.
- **Adaptar ao tipo de paper:** em paper macro ou de política monetária, "Sobrevive a custos e capacidade?" vira "Leitura para mercado". Se uma seção não se aplica, escreva "Não se aplica" e explique em uma linha. Não invente conteúdo para preencher.
- **Tamanho:** a ficha deve ser lida em 3 a 5 minutos (a seção Brasil pode somar mais 1–2).

### Seção "Seria aplicável ao Brasil?"
É a seção que alimenta o `/estudo-br`, então seja concreto e honesto:
1. **Mecanismo primeiro.** Antes de falar de dados, diga se a lógica econômica sobrevive às diferenças do Brasil. "Não" é uma resposta válida: um paper sobre a estrutura do mercado de repo dos EUA pode não ter análogo aqui.
2. **Mapeie com fontes reais.** Rode `uv run br_dados.py fontes` para ver o catálogo, a cobertura e as lacunas conhecidas. Para achar uma série específica, use `uv run br_dados.py buscar-sgs "<termo>"` ou `buscar-ipea "<termo>"`. Na tabela, só ponha um código de série depois de conferir que ele existe e cobre o período. Se o dado só existe pago (Bloomberg, Economatica, DI1 intraday), diga isso; não finja que há proxy gratuita boa.
3. **Poder estatístico.** O Brasil tem amostras curtas (ações a partir de 2001 no NEFIN; metas de inflação desde 1999) e poucos ativos. Estime T ou o nº de eventos e diga se dá para detectar um efeito do tamanho reportado no paper.
4. **Evidência local:** cite só o que verificou (pode usar WebSearch). Sem verificação, escreva "não verificado".
5. **Critério para as notas:**
   - `replicavel_br: alta`: todos os dados centrais são públicos e o método cabe em `econ_br.py` ou em poucas linhas de statsmodels.
   - `media`: exige proxy imperfeita ou montar um painel (ex.: CVM + COTAHIST).
   - `baixa`: o dado central é pago ou a amostra brasileira não tem poder.
   - `inviavel`: não há análogo.
   - **Prioridade alta:** replicável (alta/média) **e** o resultado, se valer no Brasil, mudaria uma decisão de alocação, risco ou leitura de juros e câmbio.
6. Preencha `brasil` e `replicavel_br` no frontmatter com os mesmos valores do texto. Deixe `estudo_br` vazio.

Salve em `biblioteca/<ano>/<slug>.md`. O slug é `sobrenome-do-1o-autor-ano-2-a-4-palavras-do-titulo`, em minúsculas, com hífens e sem acento. Ex.: `biblioteca/2026/drechsel-2026-investment-channel-monetary.md`.

## 4. Atualizar o índice
Em `biblioteca/INDICE.md`, adicione uma linha logo abaixo do cabeçalho da tabela (a mais recente fica no topo):
`| AAAA-MM-DD | [Título curto](ano/slug.md) | Fonte | tags | relevância | veredito | BR |`

Na coluna BR, use `aplicável / replicável`, ex.: `sim / alta`, `parcial / média`, `não / –`.

## 5. Responder no chat
Mostre o TL;DR, os 3 resultados mais importantes, o veredito, a linha "Brasil" (aplicável / replicável / prioridade) e o caminho da ficha. Não cole a ficha inteira.
Se a prioridade para estudo de caso for alta, ofereça rodar `/estudo-br <slug>`.
