"""Baixa um paper e extrai o texto página a página, para o Claude ler.

Uso:
    uv run paper.py <url | caminho.pdf | id NBER (ex.: w35986) | id arXiv (ex.: 2401.12345)>

Saída: pdfs/<nome>.pdf e pdfs/<nome>.txt, com marcadores "=== p. N ===".
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx
import pymupdf

RAIZ = Path(__file__).resolve().parent
DIR_PDFS = RAIZ / "pdfs"
UA = "Mozilla/5.0 (compatible; paper-agent/0.1; personal research reader)"


class Falha(Exception):
    pass


def normalizar(entrada: str) -> str:
    if re.fullmatch(r"w?\d{4,6}", entrada, re.I):
        return f"https://www.nber.org/papers/w{entrada.lower().lstrip('w')}"
    if re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", entrada):
        return f"https://arxiv.org/abs/{entrada}"
    if not entrada.lower().startswith(("http://", "https://")):
        raise Falha(f"não reconheci '{entrada}': passe uma URL, um caminho de PDF ou um id NBER/arXiv")
    return entrada


def achar_pdf(cli: httpx.Client, url: str) -> str:
    if m := re.search(r"nber\.org/papers/(w\d+)", url):
        w = m.group(1)
        return f"https://www.nber.org/system/files/working_papers/{w}/{w}.pdf"
    if m := re.search(r"arxiv\.org/abs/([^?#]+)", url):
        return f"https://arxiv.org/pdf/{m.group(1)}"
    if urlparse(url).path.lower().endswith(".pdf"):
        return url

    resp = cli.get(url)
    resp.raise_for_status()
    if "pdf" in resp.headers.get("content-type", ""):
        return str(resp.url)
    t = resp.text
    padroes = [
        r'<meta\s+name="citation_pdf_url"\s+content="([^"]+)"',  # padrão de editoras/repositórios
        r'NAME="url"\s+VALUE="([^"]+\.pdf[^"]*)"',               # RePEc/IDEAS
        r'href="([^"]+\.pdf(?:\?[^"]*)?)"',                       # 1º link para .pdf da página
    ]
    for padrao in padroes:
        if m := re.search(padrao, t, re.I):
            return urljoin(str(resp.url), html.unescape(m.group(1)))
    raise Falha(f"não achei link de PDF em {url}. Baixe o PDF e passe o caminho do arquivo.")


def baixar(cli: httpx.Client, pdf_url: str) -> Path:
    resp = cli.get(pdf_url)
    resp.raise_for_status()
    if not resp.content.startswith(b"%PDF"):
        raise Falha(f"{pdf_url} não devolveu um PDF (paywall ou login?). "
                    "Baixe pelo navegador e passe o caminho do arquivo.")
    nome = re.sub(r"[^\w.-]+", "_", Path(urlparse(str(resp.url)).path).name) or "paper"
    if not nome.lower().endswith(".pdf"):
        nome += ".pdf"
    DIR_PDFS.mkdir(exist_ok=True)
    destino = DIR_PDFS / nome
    destino.write_bytes(resp.content)
    return destino


def extrair(pdf: Path) -> tuple[Path, int, str, str]:
    with pymupdf.open(pdf) as doc:
        paginas = [f"=== p. {i} ===\n\n{pag.get_text('text').strip()}\n" for i, pag in enumerate(doc, 1)]
        titulo = (doc.metadata or {}).get("title", "") or ""
    texto = "\n".join(paginas)
    DIR_PDFS.mkdir(exist_ok=True)
    txt = DIR_PDFS / f"{pdf.stem}.txt"
    txt.write_text(texto, encoding="utf-8")
    return txt, len(paginas), texto, titulo


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    entrada = " ".join(sys.argv[1:]).strip().strip('"')

    try:
        local = Path(entrada)
        if local.suffix.lower() == ".pdf" and local.exists():
            pdf, origem = local.resolve(), str(local.resolve())
        else:
            origem = normalizar(entrada)
            with httpx.Client(headers={"User-Agent": UA}, follow_redirects=True, timeout=60) as cli:
                pdf = baixar(cli, achar_pdf(cli, origem))
        txt, n_pag, texto, titulo = extrair(pdf)
    except (Falha, httpx.HTTPError) as e:
        print(f"ERRO: {e}")
        return 1

    n_linhas = texto.count("\n") + 1
    print(f"Origem:   {origem}")
    print(f"PDF:      {pdf}")
    print(f"Texto:    {txt}")
    print(f"Páginas:  {n_pag} · linhas: {n_linhas:,} · ~{len(texto) // 4:,} tokens".replace(",", "."))
    if titulo:
        print(f"Título (metadados do PDF): {titulo}")
    if len(texto) / max(n_pag, 1) < 300:
        print("AVISO: pouco texto por página; o PDF pode ser escaneado. Leia as páginas como imagem.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
