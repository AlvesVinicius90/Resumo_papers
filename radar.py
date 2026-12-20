"""Radar de papers: coleta o que saiu de novo nas fontes de fontes.toml.

Não usa LLM. Só busca, deduplica e grava os candidatos para a triagem do /radar.

Uso:
    uv run radar.py                  novidades desde a última execução
    uv run radar.py --dias 30        janela da 1ª execução de cada fonte (padrão: 14)
    uv run radar.py --so nber,bis    roda só algumas fontes
    uv run radar.py --nao-marcar     não marca os itens como vistos (para testar)
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tomllib
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urljoin

import feedparser
import httpx

RAIZ = Path(__file__).resolve().parent
ARQ_FONTES = RAIZ / "fontes.toml"
ARQ_ESTADO = RAIZ / "dados" / "estado.json"
DIR_NOVOS = RAIZ / "dados" / "novos"

UA = "Mozilla/5.0 (compatible; paper-agent/0.1; personal research reader)"
MAX_VISTOS_POR_FONTE = 3000
SEM_DATA_PRIMEIRA_VEZ = 5  # itens sem data: quantos pegar na 1ª execução de uma fonte


@dataclass
class Paper:
    id: str
    fonte: str
    titulo: str
    autores: list[str]
    url: str
    abstract: str = ""
    data: str | None = None  # AAAA-MM-DD
    pdf: str | None = None
    novo_semana: bool = False  # sinal "novo nesta semana" da própria fonte (NBER)


# ---------------------------------------------------------------- utilidades

_TAG = re.compile(r"<[^>]+>")


def limpar(texto: str | None) -> str:
    if not texto:
        return ""
    t = html.unescape(_TAG.sub(" ", texto))
    return re.sub(r"\s+", " ", t).strip()


def dividir_autores(s: str) -> list[str]:
    s = re.sub(r",?\s+(and|&)\s+", ", ", s)
    return [a.strip() for a in re.split(r"[;,]", s) if a.strip()]


def decodificar(resp: httpx.Response) -> str:
    try:
        return resp.content.decode("utf-8")
    except UnicodeDecodeError:
        return resp.content.decode("cp1252", errors="replace")


# ---------------------------------------------------------------- coletores

_PREFIXO_FED = re.compile(r"^(FEDS Paper|IFDP Paper|FEDS Notes?|IFDP)\s*:\s*", re.I)


def coletar_rss(cli: httpx.Client, fonte: dict) -> list[Paper]:
    resp = cli.get(fonte["url"])
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)
    if not feed.entries:
        raise RuntimeError(f"feed sem itens ({feed.get('bozo_exception', 'formato inesperado')})")

    papers = []
    for e in feed.entries[: fonte.get("max_itens", 100)]:
        link = re.sub(r"(?<!:)//+", "/", e.get("link") or e.get("id") or "")
        resumo_html = e.get("summary") or e.get("description") or ""
        autores = [a["name"] for a in e.get("authors", []) if a.get("name")]
        abstract_html = resumo_html

        # Fed: "<a>Autor</a>, <a>Autor</a><br><br>Abstract..."
        partes = re.split(r"<br\s*/?>\s*<br\s*/?>", resumo_html, maxsplit=1, flags=re.I)
        if len(partes) == 2 and "<a" in partes[0].lower():
            if not autores:
                autores = dividir_autores(limpar(partes[0]))
            abstract_html = partes[1]
        if len(autores) == 1 and ("," in autores[0] or " and " in autores[0]):
            autores = dividir_autores(autores[0])

        dt = e.get("published_parsed") or e.get("updated_parsed")
        pdf = next(
            (l["href"] for l in e.get("links", [])
             if l.get("type") == "application/pdf" or l.get("href", "").lower().endswith(".pdf")),
            None,
        )
        papers.append(Paper(
            id=f"{fonte['id']}:{link}",
            fonte=fonte["id"],
            titulo=_PREFIXO_FED.sub("", limpar(e.get("title"))),
            autores=autores,
            url=link,
            abstract=limpar(abstract_html),
            data=date(*dt[:3]).isoformat() if dt else None,
            pdf=re.sub(r"(?<!:)//+", "/", pdf) if pdf else None,
        ))
    return papers


NBER_API = "https://www.nber.org/api/v1/working_page_listing/contentType/working_paper/_/_/search"
NBER_RSS = "https://www.nber.org/rss/new.xml"


def _abstracts_nber_rss(cli: httpx.Client) -> dict[str, str]:
    """A API corta o abstract em ~300 caracteres; o RSS da semana traz o texto completo."""
    try:
        resp = cli.get(NBER_RSS)
        resp.raise_for_status()
    except httpx.HTTPError:
        return {}
    out = {}
    for e in feedparser.parse(resp.content).entries:
        if m := re.search(r"/papers/(w\d+)", e.get("link", "")):
            out[m.group(1)] = limpar(e.get("summary") or e.get("description"))
    return out


def coletar_nber(cli: httpx.Client, fonte: dict) -> list[Paper]:
    # A API aceita no máximo 100 por página (acima disso devolve 50): pagina até max_itens.
    max_itens, por_pagina = fonte.get("max_itens", 60), 50
    resultados, ids_vistos = [], set()
    for pagina in range(1, max_itens // por_pagina + 2):
        resp = cli.get(NBER_API, params={"page": pagina, "perPage": por_pagina, "sortBy": "public_date"})
        resp.raise_for_status()
        lote = resp.json().get("results", [])
        for r in lote:  # a ordem dentro da mesma data varia entre chamadas: deduplica
            if (u := r.get("url")) and u not in ids_vistos:
                ids_vistos.add(u)
                resultados.append(r)
        if len(lote) < por_pagina or len(resultados) >= max_itens:
            break
    completos = _abstracts_nber_rss(cli)
    papers = []
    for r in resultados[:max_itens]:
        rel = r.get("url") or ""
        wid = rel.rstrip("/").split("/")[-1]  # ex.: w35986
        papers.append(Paper(
            id=f"nber:{wid}",
            fonte=fonte["id"],
            titulo=limpar(r.get("title")),
            autores=[limpar(a) for a in r.get("authors") or []],
            url=urljoin("https://www.nber.org", rel),
            abstract=completos.get(wid) or limpar(r.get("abstract")) + " [abstract truncado pela fonte]",
            pdf=(f"https://www.nber.org/system/files/working_papers/{wid}/{wid}.pdf"
                 if re.fullmatch(r"w\d+", wid) else None),
            novo_semana=bool(r.get("newthisweek")),
        ))
    return papers


_ITEM_IDEAS = re.compile(
    r'<LI class="list-group-item[^"]*">\s*<B>[^<]*<A HREF="(/p/[^"]+)">(.*?)</A>\s*</B>'
    r'(?:\s*<BR>\s*<I>by</I>\s*([^<\n]+))?',
    re.I | re.S,
)


def coletar_ideas(cli: httpx.Client, fonte: dict) -> list[Paper]:
    """Lista a série no IDEAS (mais recentes primeiro). Abstract vem depois, em enriquecer_ideas."""
    resp = cli.get(f"https://ideas.repec.org/s/{fonte['serie']}.html")
    resp.raise_for_status()
    papers = []
    for href, titulo, autores in _ITEM_IDEAS.findall(decodificar(resp))[: fonte.get("max_itens", 20)]:
        papers.append(Paper(
            id=f"{fonte['id']}:{href}",
            fonte=fonte["id"],
            titulo=limpar(titulo),
            autores=[a.strip() for a in limpar(autores).split("&") if a.strip()],
            url=urljoin("https://ideas.repec.org", href),
        ))
    if not papers:
        raise RuntimeError("nenhum item encontrado na página da série (layout do IDEAS mudou?)")
    return papers


def _meta(t: str, nome: str) -> str:
    m = re.search(rf'<META\s+NAME="{nome}"\s+CONTENT="([^"]*)"', t, re.I)
    return html.unescape(m.group(1)).strip() if m else ""


def enriquecer_ideas(cli: httpx.Client, p: Paper) -> None:
    t = decodificar(cli.get(p.url))
    p.abstract = limpar(_meta(t, "citation_abstract")) or p.abstract
    if d := _meta(t, "citation_publication_date"):
        p.data = d.replace("/", "-")[:10]
    if m := re.search(r'NAME="url"\s+VALUE="([^"]+)"', t, re.I):
        p.pdf = m.group(1)


COLETORES = {"rss": coletar_rss, "nber": coletar_nber, "ideas": coletar_ideas}
ENRIQUECEDORES = {"ideas": enriquecer_ideas}


# ---------------------------------------------------------------- seleção e estado

def carregar_estado() -> dict:
    if ARQ_ESTADO.exists():
        try:
            return json.loads(ARQ_ESTADO.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"AVISO: {ARQ_ESTADO.name} corrompido; começando do zero.")
    return {"vistos": {}}


def selecionar(papers: list[Paper], fonte_id: str, estado: dict, dias: int) -> list[Paper]:
    if fonte_id in estado["vistos"]:
        vistos = set(estado["vistos"][fonte_id])
        return [p for p in papers if p.id not in vistos]

    # 1ª execução desta fonte: só o recente, para não despejar o histórico inteiro
    corte = (date.today() - timedelta(days=dias)).isoformat()
    usa_flag = any(p.novo_semana for p in papers)
    sel, sem_data = [], 0
    for p in papers:
        if p.data:
            ok = p.data >= corte
        elif usa_flag:
            ok = p.novo_semana
        else:
            ok = sem_data < SEM_DATA_PRIMEIRA_VEZ
            sem_data += 1
        if ok:
            sel.append(p)
    return sel


def marcar_vistos(estado: dict, fonte_id: str, papers: list[Paper]) -> None:
    antigos = estado["vistos"].get(fonte_id, [])
    novos = [p.id for p in papers if p.id not in set(antigos)]
    estado["vistos"][fonte_id] = (antigos + novos)[-MAX_VISTOS_POR_FONTE:]


# ---------------------------------------------------------------- saída

def escrever_saida(resultado: dict[str, list[Paper]], nomes: dict[str, str],
                   erros: dict[str, str]) -> Path:
    agora = datetime.now()
    DIR_NOVOS.mkdir(parents=True, exist_ok=True)
    base = DIR_NOVOS / agora.strftime("%Y-%m-%d_%H%M")
    n = 2
    while base.with_suffix(".md").exists():  # duas execuções no mesmo minuto não se sobrescrevem
        base = DIR_NOVOS / f"{agora:%Y-%m-%d_%H%M}_{n}"
        n += 1
    todos = [p for ps in resultado.values() for p in ps]

    base.with_suffix(".json").write_text(
        json.dumps([asdict(p) for p in todos], ensure_ascii=False, indent=2), encoding="utf-8")

    contagem = " · ".join(f"{nomes[f]} {len(ps)}" for f, ps in resultado.items() if ps)
    linhas = [
        f"# Candidatos do radar — {agora:%Y-%m-%d %H:%M}",
        "",
        f"Total: {len(todos)} papers novos" + (f" ({contagem})" if contagem else ""),
    ]
    if erros:
        linhas += ["", "Fontes com erro:"] + [f"- {nomes[f]}: {msg}" for f, msg in erros.items()]
    for fonte_id, ps in resultado.items():
        if not ps:
            continue
        linhas += ["", f"## {nomes[fonte_id]} ({len(ps)})"]
        for p in ps:
            linhas += [
                "",
                f"### [{p.id}] {p.titulo}",
                f"- Autores: {', '.join(p.autores) or '—'}",
                f"- Data: {p.data or '—'} · Página: {p.url}" + (f" · PDF: {p.pdf}" if p.pdf else ""),
                "",
                p.abstract or "(sem abstract)",
            ]
    arq = base.with_suffix(".md")
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return arq


# ---------------------------------------------------------------- main

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dias", type=int, default=14, help="janela da 1ª execução de cada fonte")
    ap.add_argument("--so", help="ids de fontes separados por vírgula")
    ap.add_argument("--nao-marcar", action="store_true", help="não marca itens como vistos")
    args = ap.parse_args()

    fontes = [f for f in tomllib.loads(ARQ_FONTES.read_text(encoding="utf-8"))["fonte"] if f.get("ativa", True)]
    if args.so:
        quero = {s.strip() for s in args.so.split(",")}
        fontes = [f for f in fontes if f["id"] in quero]
    nomes = {f["id"]: f["nome"] for f in fontes}

    estado = carregar_estado()
    resultado: dict[str, list[Paper]] = {}
    erros: dict[str, str] = {}

    with httpx.Client(headers={"User-Agent": UA}, follow_redirects=True, timeout=30) as cli:
        for f in fontes:
            try:
                papers = COLETORES[f["tipo"]](cli, f)
                sel = selecionar(papers, f["id"], estado, args.dias)
                if enriquecer := ENRIQUECEDORES.get(f["tipo"]):
                    for p in sel:
                        try:
                            enriquecer(cli, p)
                        except httpx.HTTPError as e:
                            print(f"  aviso: não consegui detalhar {p.url}: {e}")
                resultado[f["id"]] = sel
                if not args.nao_marcar:
                    marcar_vistos(estado, f["id"], papers)
                print(f"{f['nome']}: {len(sel)} novos (de {len(papers)} na fonte)")
                if f["id"] in estado["vistos"] and papers and len(sel) == len(papers):
                    print(f"  AVISO: todos os {len(papers)} itens são novos; pode haver papers além do limite. "
                          f"Aumente max_itens de '{f['id']}' em fontes.toml e rode de novo com --so {f['id']}.")
            except Exception as e:  # uma fonte quebrada não derruba as outras
                erros[f["id"]] = f"{type(e).__name__}: {e}"
                print(f"{f['nome']}: ERRO — {erros[f['id']]}")

    if not args.nao_marcar:
        estado["ultima_execucao"] = datetime.now().isoformat(timespec="seconds")
        ARQ_ESTADO.parent.mkdir(parents=True, exist_ok=True)
        ARQ_ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding="utf-8")

    total = sum(len(ps) for ps in resultado.values())
    arq = escrever_saida(resultado, nomes, erros)
    print(f"\nTotal: {total} papers novos. Candidatos em: {arq}")
    return 1 if len(erros) == len(fontes) else 0


if __name__ == "__main__":
    sys.exit(main())
