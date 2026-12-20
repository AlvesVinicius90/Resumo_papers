---
name: radar
description: Coleta os papers novos de finanças e economia das fontes configuradas (NBER, Fed, NY Fed, BIS, BCE, BCB), faz a triagem pelo perfil de interesses e gera o digest. Use quando o usuário pedir novidades, o radar, o digest da semana ou "o que saiu de novo".
argument-hint: "[--dias N] [--so nber,bis]"
---

# /radar: digest da fronteira

## 1. Coletar
Na raiz do projeto, rode `uv run radar.py $ARGUMENTS`. O script imprime quantos papers novos achou por fonte, os erros, e o caminho do arquivo de candidatos (`dados/novos/<data>.md`).
- Se uma fonte der erro, siga com as outras e registre o erro no digest.
- Se não houver nada novo, diga isso e pare.

## 2. Triar
Leia `interesses.md` e o arquivo de candidatos inteiro. Dê nota de 0 a 3 a cada paper, com base em título, abstract e autores:
- **3, leitura recomendada:** tema de prioridade alta e resultado capaz de mudar uma decisão
- **2, vale olhar:** relevante, mas incremental ou de prioridade média
- **0–1, fora do foco**

Seja seletivo. Numa semana típica, 3 a 6 papers recebem nota 3; não infle as notas. Abstract vago leva nota menor. Fontes sem autores no feed (BCE) não perdem nota por isso.

## 3. Escrever o digest
Salve em `digests/AAAA-MM-DD.md`; se o arquivo já existir, acrescente o sufixo `-2`.

```markdown
# Radar: AAAA-MM-DD
{N} papers novos ({contagem por fonte}) → {k} recomendados, {m} para olhar.

## Leitura recomendada
### {Título}
{Autores} · {Fonte e número} · [página]({url}) · [PDF]({pdf})
- **Achado:** {resultado principal segundo o abstract, com magnitude se houver}
- **Por que importa:** {ângulo de mercado: o que muda para alocação, risco ou leitura de juros e câmbio}

## Vale olhar
- **{Título}** ({Fonte}). {Uma linha.} [link]({url})

## Fora do foco
<details><summary>{n} papers</summary>

- {Título} ({Fonte})
</details>
```

Na seção "Leitura recomendada", use a ordem de prioridade, não a ordem das fontes. Se houve erros de coleta, liste-os numa linha no final.

## 4. Responder no chat
Mostre os recomendados (título + 1 linha cada) e o caminho do digest. Pergunte quais o usuário quer fichar; para cada escolhido, siga a skill `paper` com o link da página ou do PDF.

## 5. Feedback
Se o usuário disser que algo não interessa, ou que quer mais de um tema, atualize as seções de prioridade de `interesses.md` e registre o ajuste, com data, em "Feedback acumulado".
