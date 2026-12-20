# paper-agent

Agente pessoal para ler papers de finanças e economia e acompanhar a fronteira de pesquisa.
Foco: asset pricing e mercados, macro e política monetária, com uso voltado a mercado e investimentos.

## Comandos
- `/radar`: coleta novidades (NBER, Fed, NY Fed, BIS, BCE, BCB), faz a triagem pelo `interesses.md` e gera `digests/AAAA-MM-DD.md`.
- `/paper <url | pdf | id NBER>`: lê o paper inteiro e salva a ficha em `biblioteca/<ano>/`, incluindo a seção "Seria aplicável ao Brasil? Se sim, como replicar".
- `/estudo-br [slug]`: pega um paper fichado e replicável e constrói o estudo de caso Brasil em `estudos/<slug>/` (plano pré-registrado → dados → análise → relatório). Sem argumento, lista os candidatos da biblioteca.

## Estrutura
- `radar.py`: coletor em Python, sem LLM. Fontes em `fontes.toml`, estado (itens já vistos) em `dados/estado.json`, candidatos em `dados/novos/`.
- `paper.py`: baixa o PDF e extrai o texto para `pdfs/`, com marcadores `=== p. N ===`.
- `interesses.md`: perfil usado na triagem. Atualize quando o usuário der feedback.
- `templates/ficha.md`: modelo da ficha.
- `biblioteca/`: fichas e `INDICE.md`. `digests/`: digests do radar.
- `br_dados.py`: dados públicos BR e EUA (SGS/BCB, Focus, Tesouro Direto, NEFIN, SIDRA, Ipeadata, FRED, COTAHIST, curvas referenciais da B3 desde 2003, CVM), com cache em `dados/br/`. `uv run br_dados.py fontes` lista a cobertura e as lacunas; `uv run br_dados.py teste` testa as fontes.
- `econ_br.py`: econometria padrão dos estudos (OLS HAC, regressão em fatores, local projections, estudo de evento, desempenho, tabela Markdown).
- `templates/estudo-br/`: modelos de `plano.md`, `analise.py` e `relatorio.md`. `estudos/`: estudos de caso e `INDICE.md`.

## Convenções
- Escreva em português; mantenha em inglês os termos técnicos que são jargão (alpha, SDF, term premium...).
- Todo número citado vem do paper, com a página. Não invente nem complete de memória.
- Nos estudos de caso, todo número do Brasil vem dos arquivos gerados por `analise.py`. A especificação principal é fixada no `plano.md` antes de rodar; desvios ficam registrados.
- Rode os scripts com `uv run` na raiz do projeto.

## Perguntas sobre o que já foi lido
Para pedidos como "o que eu já li sobre X?" ou "compare os papers sobre Y", busque em `biblioteca/` (Grep nas tags e no texto) e responda citando as fichas.
