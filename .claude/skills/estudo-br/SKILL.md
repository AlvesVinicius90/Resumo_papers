---
name: estudo-br
description: Constrói um estudo de caso para o Brasil a partir de um paper já fichado: pré-registra o plano, baixa dados públicos brasileiros (BCB, Focus, Tesouro, NEFIN, IBGE, Ipeadata, FRED, B3, CVM), roda a replicação e escreve o relatório comparando paper e Brasil. Use quando o usuário pedir para replicar, testar ou aplicar um paper no Brasil, ou quiser ver quais papers da biblioteca são replicáveis.
argument-hint: "[slug da ficha | caminho da ficha | vazio para listar candidatos]"
---

# /estudo-br: o paper vale no Brasil?

Entrada: $ARGUMENTS

Seu papel aqui é de pesquisador aplicado, não de redator. O valor do estudo está em ser
**honesto e reproduzível**: um "não replica" bem feito vale tanto quanto um "replica".

## 0. Escolher o paper
- **Entrada vazia:** liste os candidatos. Use Grep no frontmatter de `biblioteca/**/*.md` procurando `replicavel_br: alta` ou `media` com `estudo_br: ""`. Ordene pela prioridade da seção Brasil e mostre uma tabela (paper, aplicável, replicável, prioridade, esforço). Pergunte qual estudar.
- **Paper sem ficha:** rode antes a skill `paper`; a seção Brasil da ficha é o ponto de partida.
- **Ficha antiga, sem a seção Brasil:** preencha a seção antes (seguindo a skill `paper`) e só então continue.

O slug do estudo é o mesmo da ficha. Pasta: `estudos/<slug>/`.

## 1. Entender o alvo
Leia a ficha e depois volte ao texto do paper (`pdfs/<arquivo>.txt`; o caminho está no frontmatter da ficha) nas partes que importam para replicar:
- a equação da especificação principal, a definição de cada variável e a tabela de resultados de referência (abra a página do PDF com Read para ler os números da tabela);
- frequência, amostra, tipo de erro-padrão, controles.

Anote tudo com página. Esse é o alvo da comparação.

## 2. Pré-registrar o plano (antes de ver qualquer resultado brasileiro)
Copie `templates/estudo-br/plano.md` para `estudos/<slug>/plano.md` e preencha.
- **Dados:** rode `uv run br_dados.py fontes` para ver o catálogo e as lacunas. Para cada proxy, confira com uma chamada rápida (`uv run br_dados.py sgs <código> --inicio ...`, `buscar-sgs`, `buscar-ipea`, `nefin <nome>`) que a série existe, tem a unidade esperada e cobre o período. Olhar se o dado existe não é olhar o resultado; rodar a regressão é.
- **Uma especificação principal.** Fique o mais perto possível do paper. Adapte só o que o Brasil obriga e explique cada adaptação.
- **Critério de replicação** e **robustez** (no máximo 5 testes) ficam fixados aqui.
- **Poder:** faça a conta aproximada (erro-padrão esperado ≈ σ_resíduo / (σ_x·√N)). Se o efeito do tamanho do paper não for detectável, diga isso agora; o resultado provável será "inconclusivo".

Mostre ao usuário um resumo do plano (pergunta, proxies principais, especificação, critério, maior risco) e pergunte se pode seguir. Pule essa pausa só se ele pediu para rodar direto.

## 3. Dados
Copie `templates/estudo-br/analise.py` para `estudos/<slug>/analise.py` e implemente `carregar_dados()` usando `br_dados` (cache automático em `dados/br/cache/`).

Antes de qualquer regressão, rode as checagens e **leia** `resultados/checagens.md`:
- **Unidades:** SGS 11/12 vêm em % a.d.; 432/1178/4389 em % a.a.; 433 em % a.m.; fatores NEFIN em decimal; Tesouro em % a.a. Converta tudo explicitamente e comente a conversão no código.
- **Alinhamento temporal:** data de referência ≠ data de divulgação (IPCA sai ~10 dias depois do mês; PIB, ~60 dias). Num teste de previsibilidade, use só o que era conhecido na data, senão há look-ahead.
- **A meta Selic (432) tem datas futuras** até a próxima reunião: corte em hoje.
- **Fim de mês:** padronize (`resample("ME").last()` para níveis, soma ou composição para retornos).
- **Quebras:** 1999 (câmbio flutuante e metas), 2008, 2015–16, 2020. Plote as séries e olhe.
- **Lacunas de cobertura:** curva NEFIN até 2020-05 (para juros, use `curva_b3()`: a curva DI x pré da B3, de 2003 até hoje, coincide com a do NEFIN no período comum), IVol-BR até 2022-04, EMBI+ (Ipeadata) até 2024-07. COTAHIST não é ajustado por proventos.

Se um dado do plano não existir ou estiver ruim, registre em "Desvios do plano" com data e motivo antes de trocar a proxy.

## 4. Análise
Implemente `principal()` exatamente como na seção 6 do plano e `robustez()` com os testes da seção 8, na ordem. Prefira as funções de `econ_br.py`: `ols_hac`, `regressao_fatores`, `local_projections`, `estudo_de_evento`, `desempenho`, `tabela_md`, `salvar_figura`. Elas usam erros-padrão HAC por padrão.

Rode `uv run estudos/<slug>/analise.py` na raiz. O script precisa rodar de ponta a ponta sem intervenção.

Regras:
- **Não mude a especificação principal depois de ver o resultado.** Teste extra que surgir no meio do caminho entra como "exploratório" no relatório, rotulado assim.
- **Reporte tudo o que rodou.** Robustez que derruba o resultado aparece no relatório.
- **Magnitudes:** compare em unidades comparáveis (bps por 1 desvio-padrão do choque, % a.a., Sharpe), não só t-stats. Juros e vol brasileiros são maiores; um coeficiente bruto maior pode significar efeito relativo menor.
- **Estratégias:** reporte desempenho bruto e uma estimativa de custo. A bolsa brasileira é pouco líquida; carteiras de small caps e short são caras ou inviáveis.

## 5. Relatório
Copie `templates/estudo-br/relatorio.md` para `estudos/<slug>/relatorio.md` e preencha.
- Todo número do Brasil vem de `resultados/*.md`; todo número do paper vem com página. Não arredonde nem complete de memória.
- O veredito segue o critério do plano, não a sua impressão.
- Separe a evidência do estudo da sua interpretação ("o resultado é consistente com...", não "o resultado prova...").
- A seção de implicações responde: isso muda alguma decisão de alocação, risco ou leitura de juros e câmbio no Brasil?
- Figuras: 1 a 3, as que carregam o argumento, com título, eixos e unidades.
- Atualize `status` no `plano.md` para `concluido` (ou `abandonado`, com o motivo).

## 6. Registrar
- Na ficha, preencha `estudo_br: estudos/<slug>/relatorio.md`.
- Em `estudos/INDICE.md`, adicione uma linha logo abaixo do cabeçalho:
  `| AAAA-MM-DD | [Título curto](<slug>/relatorio.md) | [ficha](../biblioteca/<ano>/<slug>.md) | resultado | 1 linha com o achado |`

## 7. Responder no chat
Mostre o veredito, a tabela Paper × Brasil, a principal ressalva e o caminho do relatório. Se o resultado for útil para investir, diga em uma frase como usar. Não cole o relatório inteiro.

## Quando parar e perguntar
- O dado central só existe pago: proponha a melhor proxy gratuita e o custo dela em validade, e pergunte.
- O plano não tem poder: pergunte se vale seguir ("inconclusivo" anunciado) ou trocar de pergunta.
- O paper é teórico ou estrutural: proponha testar uma implicação empírica dele em vez de "replicar".
