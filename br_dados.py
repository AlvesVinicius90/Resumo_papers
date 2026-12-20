"""Dados públicos brasileiros (e alguns dos EUA) para replicar papers no Brasil.

Sem LLM. Cada função devolve um pandas.DataFrame e guarda o download em cache
(dados/br/cache/), para que o estudo seja reproduzível e não martele as APIs.

Uso como biblioteca (dentro de estudos/<slug>/*.py):
    import sys; sys.path.insert(0, "../..")      # ou rode da raiz com uv run
    from br_dados import sgs, focus, tesouro, nefin, sidra, ipea, fred, cotahist, cvm
    from br_dados import curva_b3, vertices_b3, taxas_b3       # curvas referenciais da B3 (DI x pré...)

Uso pela linha de comando (na raiz do projeto):
    uv run br_dados.py fontes                       o que existe, cobertura e armadilhas
    uv run br_dados.py buscar-sgs "swap pre"        acha códigos de séries do BCB
    uv run br_dados.py buscar-ipea "EMBI"           acha códigos de séries do Ipeadata
    uv run br_dados.py sgs 432 433 --inicio 2010-01-01 [--csv saida.csv]
    uv run br_dados.py focus IPCA [--tipo anuais|mensais|12m|selic] [--inicio AAAA-MM-DD]
    uv run br_dados.py tesouro [--titulo "Tesouro IPCA+"]
    uv run br_dados.py nefin fatores|fatores_mensal|curva|ivol|iliquidez|dy|short|...
    uv run br_dados.py fred DGS10 VIXCLS [--inicio AAAA-MM-DD]
    uv run br_dados.py curva-b3 2015-01-02 [--curva PRE] [--listar]
    uv run br_dados.py teste                        testa todas as fontes (smoke test)

Datas: sempre AAAA-MM-DD na entrada. Taxas vêm como a fonte publica (em geral % a.a.);
cada função diz a unidade na docstring. As funções de download não ajustam, interpolam nem
preenchem dados; a única interpolação é vertices_b3(), que só roda se chamada explicitamente.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
import time
import zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode

import httpx
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent
DIR_CACHE = RAIZ / "dados" / "br" / "cache"
DIR_GRANDES = RAIZ / "dados" / "br" / "arquivos"  # zips grandes (COTAHIST, CVM)
UA = "Mozilla/5.0 (compatible; paper-agent/0.1; personal research)"
HOJE = date.today()


class ErroFonte(Exception):
    pass


# ---------------------------------------------------------------- infraestrutura

def _arq_cache(url: str) -> Path:
    return DIR_CACHE / (hashlib.sha1(url.encode()).hexdigest()[:20] + ".bin")


def _espera(r: httpx.Response, tentativa: int) -> float:
    """Segundos até a próxima tentativa: respeita Retry-After numérico (até 60 s); senão 5, 10, 20..."""
    try:
        return min(float(r.headers.get("Retry-After", "")), 60.0)
    except ValueError:
        return 5.0 * 2**tentativa


def _baixar(url: str, *, validade_h: float = 24, timeout: float = 90, params: dict | None = None,
            repetir_status: tuple[int, ...] = (), tentativas: int = 3) -> bytes:
    """GET com cache em disco. validade_h=0 força novo download.
    repetir_status: códigos 4xx que a fonte usa como bloqueio temporário (ex.: 403/429 do FRED).
    Eles são tentados de novo com espera crescente e, se persistirem, caem no cache vencido."""
    if params:  # %20 em vez de '+': o Olinda (Focus) rejeita '+'
        url = url + "?" + urlencode(params, quote_via=quote, safe="$',")
    arq = _arq_cache(url)
    if arq.exists() and validade_h and (time.time() - arq.stat().st_mtime) < validade_h * 3600:
        return arq.read_bytes()
    ultimo_erro: Exception | None = None
    for tentativa in range(tentativas):
        try:
            with httpx.Client(headers={"User-Agent": UA}, follow_redirects=True, timeout=timeout) as cli:
                r = cli.get(url)
            if r.status_code in repetir_status:  # bloqueio temporário: espera e tenta de novo
                ultimo_erro = ErroFonte(f"HTTP {r.status_code} em {r.url} ({tentativas} tentativas)")
                if tentativa < tentativas - 1:
                    time.sleep(_espera(r, tentativa))
                continue
            if 400 <= r.status_code < 500:  # erro do pedido: não adianta tentar de novo
                raise ErroFonte(f"HTTP {r.status_code} em {r.url}: {r.text[:300]}")
            r.raise_for_status()
            DIR_CACHE.mkdir(parents=True, exist_ok=True)
            arq.write_bytes(r.content)
            return r.content
        except ErroFonte:
            raise
        except httpx.HTTPError as e:
            ultimo_erro = e
            time.sleep(2 * (tentativa + 1))
    if arq.exists():  # fonte fora do ar: usa o cache vencido e avisa
        print(f"  aviso: {url} falhou ({ultimo_erro}); usando cache antigo", file=sys.stderr)
        return arq.read_bytes()
    raise ErroFonte(f"falha ao baixar {url}: {ultimo_erro}")


def _data(s: str | date | None, padrao: date) -> date:
    if s is None:
        return padrao
    if isinstance(s, date):
        return s
    return datetime.strptime(s, "%Y-%m-%d").date()


# ---------------------------------------------------------------- BCB / SGS

# Séries conferidas em 2026-11 (código, nome, unidade, periodicidade). Para outras, use buscar_sgs().
SGS_CONHECIDAS: dict[int, tuple[str, str, str]] = {
    432: ("Meta Selic (Copom)", "% a.a.", "diária; inclui datas futuras até a próxima reunião"),
    11: ("Selic over", "% a.d.", "diária"),
    1178: ("Selic over anualizada (base 252)", "% a.a.", "diária"),
    12: ("CDI", "% a.d.", "diária"),
    4389: ("CDI anualizado (base 252)", "% a.a.", "diária"),
    4390: ("Selic acumulada no mês", "% a.m.", "mensal"),
    1: ("Dólar PTAX venda", "R$/US$", "diária"),
    10813: ("Dólar livre compra", "R$/US$", "diária"),
    433: ("IPCA", "% a.m.", "mensal"),
    13522: ("IPCA acumulado 12 meses", "%", "mensal"),
    189: ("IGP-M", "% a.m.", "mensal"),
    24364: ("IBC-Br dessazonalizado", "índice", "mensal"),
    4380: ("PIB mensal, valores correntes", "R$ milhões", "mensal"),
    13621: ("Reservas internacionais (liquidez)", "US$ milhões", "diária"),
    3546: ("Reservas internacionais (liquidez)", "US$ milhões", "mensal"),
}


def sgs(codigos: int | list[int] | dict[int, str], inicio: str | date | None = None,
        fim: str | date | None = None) -> pd.DataFrame:
    """Séries do SGS/BCB. Devolve DataFrame indexado por data, uma coluna por série.

    `codigos` pode ser dict {código: nome_da_coluna}. Séries diárias são baixadas em
    janelas de 10 anos (limite da API). Valores na unidade da série (ver SGS_CONHECIDAS).
    """
    if isinstance(codigos, int):
        codigos = [codigos]
    nomes = codigos if isinstance(codigos, dict) else {c: f"sgs_{c}" for c in codigos}
    ini, fim_ = _data(inicio, date(1994, 7, 1)), _data(fim, HOJE)
    colunas = []
    for cod, nome in nomes.items():
        partes, a = [], ini
        while a <= fim_:
            b = min(date(a.year + 10, a.month, 1) - timedelta(days=1), fim_)
            url = f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{cod}/dados"
            p = {"formato": "json", "dataInicial": a.strftime("%d/%m/%Y"), "dataFinal": b.strftime("%d/%m/%Y")}
            validade = 24 if b >= HOJE - timedelta(days=40) else 24 * 90  # janelas antigas mudam pouco
            try:
                dados = json.loads(_baixar(url, params=p, validade_h=validade))
            except ErroFonte as e:
                if "HTTP 404" not in str(e):
                    raise
                dados = []  # janela sem observações devolve 404
            if isinstance(dados, dict):  # erro da API vem como objeto
                raise ErroFonte(f"SGS {cod}: {dados.get('error') or dados}")
            partes.extend(dados)
            a = b + timedelta(days=1)
        if not partes:
            raise ErroFonte(f"SGS {cod}: nenhuma observação entre {ini} e {fim_}")
        s = pd.Series({pd.to_datetime(d["data"], dayfirst=True): float(d["valor"]) for d in partes}, name=nome)
        colunas.append(s[~s.index.duplicated()])
    df = pd.concat(colunas, axis=1).sort_index()
    df.index.name = "data"
    return df


def buscar_sgs(texto: str, n: int = 20) -> pd.DataFrame:
    """Busca séries no portal de dados abertos do BCB. Devolve código, título e URL."""
    url = "https://dadosabertos.bcb.gov.br/api/3/action/package_search"
    r = json.loads(_baixar(url, params={"q": texto, "rows": n}, validade_h=24 * 7))
    linhas = []
    for p in r["result"]["results"]:
        urls = [x.get("url", "") for x in p.get("resources", [])]
        cod = next((u.split("bcdata.sgs.")[1].split("/")[0] for u in urls if "bcdata.sgs." in u), None)
        linhas.append({"codigo_sgs": cod, "titulo": p.get("title"), "periodicidade": p.get("periodicidade"),
                       "url": urls[0] if urls else None})
    return pd.DataFrame(linhas)


# ---------------------------------------------------------------- BCB / Focus

_FOCUS = {
    "anuais": "ExpectativasMercadoAnuais",
    "mensais": "ExpectativaMercadoMensais",
    "12m": "ExpectativasMercadoInflacao12Meses",
    "selic": "ExpectativasMercadoSelic",
    "top5": "ExpectativasMercadoTop5Anuais",
}


def focus(indicador: str = "IPCA", tipo: str = "anuais", inicio: str | date | None = None) -> pd.DataFrame:
    """Expectativas do Focus (BCB/Olinda). Desde 2001 para a maioria dos indicadores.

    tipo: anuais (DataReferencia = ano), mensais, 12m (inflação 12 meses à frente),
    selic (por reunião do Copom), top5. Para `selic`, `indicador` é ignorado.
    Colunas: Data (da pesquisa), DataReferencia/Reuniao, Media, Mediana, DesvioPadrao,
    Minimo, Maximo, numeroRespondentes, baseCalculo (0 = 30 dias, 1 = 4 dias úteis).
    """
    if tipo not in _FOCUS:
        raise ValueError(f"tipo deve ser um de {list(_FOCUS)}")
    ini = _data(inicio, date(2000, 1, 1))
    filtro = f"Data ge '{ini.isoformat()}'"
    if tipo != "selic":
        filtro = f"Indicador eq '{indicador}' and " + filtro
    url = f"https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/{_FOCUS[tipo]}"
    linhas, pulo, lote = [], 0, 20000
    while True:
        p = {"$format": "json", "$filter": filtro, "$top": lote, "$skip": pulo, "$orderby": "Data"}
        v = json.loads(_baixar(url, params=p, timeout=180))["value"]
        linhas.extend(v)
        if len(v) < lote:
            break
        pulo += lote
    if not linhas:
        raise ErroFonte(f"Focus {tipo}/{indicador}: nada desde {ini}. Confira o nome do indicador.")
    df = pd.DataFrame(linhas)
    df["Data"] = pd.to_datetime(df["Data"])
    return df


# ---------------------------------------------------------------- Tesouro Direto

def tesouro(titulo: str | None = None) -> pd.DataFrame:
    """Taxas e PUs do Tesouro Direto (Tesouro Transparente), desde 2002, diário.

    Melhor fonte gratuita de curva após 2020: prefixados (LTN = 'Tesouro Prefixado',
    NTN-F = 'Tesouro Prefixado com Juros Semestrais') dão a curva nominal; NTN-B
    ('Tesouro IPCA+', 'Tesouro IPCA+ com Juros Semestrais') dão a curva real.
    Taxas em % a.a. (real para IPCA+; spread sobre Selic para Tesouro Selic).
    Atenção: são taxas de balcão do TD (com spread de compra/venda), não o secundário da ANBIMA.
    """
    url = ("https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3/"
           "resource/796d2059-14e9-44e3-80c9-2d9e30b405c1/download/PrecoTaxaTesouroDireto.csv")
    df = pd.read_csv(io.BytesIO(_baixar(url, timeout=180)), sep=";", decimal=",", encoding="latin-1")
    df.columns = ["titulo", "vencimento", "data", "taxa_compra", "taxa_venda", "pu_compra", "pu_venda", "pu_base"]
    df["vencimento"] = pd.to_datetime(df["vencimento"], dayfirst=True)
    df["data"] = pd.to_datetime(df["data"], dayfirst=True)
    df["anos_ate_venc"] = (df["vencimento"] - df["data"]).dt.days / 365.25
    if titulo:
        df = df[df["titulo"] == titulo]
        if df.empty:
            raise ErroFonte(f"título '{titulo}' não encontrado; veja df['titulo'].unique()")
    return df.sort_values(["data", "titulo", "vencimento"]).reset_index(drop=True)


# ---------------------------------------------------------------- NEFIN (FEA-USP)

_NEFIN_BASE = "https://nefin.com.br/nefindata/"
NEFIN: dict[str, tuple[str, str]] = {
    "fatores": ("risk-factors/nefin_factors.csv", "Rm-Rf, SMB, HML, WML, IML, Rf diários (VW), desde 2001"),
    "fatores_mensal": ("risk-factors/nefin_factors_monthly.csv", "idem, mensal"),
    "fatores_ew": ("risk-factors/nefin_factors_equally_weighted.csv", "fatores equal-weighted, diário"),
    "fatores_ew_mensal": ("risk-factors/nefin_factors_equally_weighted_monthly.csv", "idem, mensal"),
    "curva": ("spot-rate-curve/spot_rate_curve.csv", "curva pré spot 1m–5a. PAROU EM 2020-05-29"),
    "ivol": ("volatility-index/ivol_br.csv", "IVol-BR (vol implícita). PAROU EM 2022-04"),
    "iliquidez": ("illiquidity-index/illiquidity_index.csv", "índice de iliquidez agregado, mensal"),
    "dy": ("dividend-yield/dividend_yield.csv", "dividend yield de mercado, semanal"),
    "short": ("short-interest/average_short_interest.csv", "short interest médio, diário desde 2012"),
    "loan_fee": ("short-interest/average_loan_fee.csv", "taxa média de aluguel, diário desde 2012"),
    "days_to_cover": ("short-interest/average_days_to_cover.csv", "days to cover médio"),
    "port_tamanho": ("portfolios/3_portfolios_sorted_by_size.xls", "3 carteiras por tamanho"),
    "port_bm": ("portfolios/3_portfolios_sorted_by_book_to_market.xls", "3 carteiras por B/M"),
    "port_momentum": ("portfolios/3_portfolios_sorted_by_momentum.xls", "3 carteiras por momentum"),
    "port_iliquidez": ("portfolios/3_portfolios_sorted_by_illiquidity.xls", "3 carteiras por iliquidez"),
    "port_tam_bm": ("portfolios/4_portfolios_sorted_by_size_and_book_to_market_2x2.xls", "2x2 tamanho × B/M"),
    "port_tam_mom": ("portfolios/4_portfolios_sorted_by_size_and_momentum_2x2.xls", "2x2 tamanho × momentum"),
    "port_tam_ilq": ("portfolios/4_portfolios_sorted_by_size_and_illiquidity_2x2.xls", "2x2 tamanho × iliquidez"),
    "port_industria": ("portfolios/7_portfolios_sorted_by_industry.xls", "7 carteiras setoriais"),
}


def nefin(nome: str) -> pd.DataFrame:
    """Dados do NEFIN (FEA-USP), o 'Ken French' brasileiro. Ver NEFIN para a lista.

    Devolve DataFrame indexado por data quando a fonte tem data. Retornos em decimal
    (0,01 = 1%). Universo NEFIN: ações líquidas da B3, regras na página do NEFIN.
    """
    if nome not in NEFIN:
        raise ValueError(f"opções: {', '.join(NEFIN)}")
    caminho, _ = NEFIN[nome]
    bruto = _baixar(_NEFIN_BASE + caminho, validade_h=24 * 7)
    if caminho.endswith(".xls"):
        df = pd.read_excel(io.BytesIO(bruto), engine="calamine")
    else:
        df = pd.read_csv(io.BytesIO(bruto))
    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
    cols = {c.lower(): c for c in df.columns.astype(str)}
    if "date" in cols:
        df.index = pd.to_datetime(df.pop(cols["date"]))
    elif {"year", "month", "day"} <= cols.keys():
        df.index = pd.to_datetime(dict(year=df.pop(cols["year"]), month=df.pop(cols["month"]), day=df.pop(cols["day"])))
    elif {"ano", "mes", "dia"} <= cols.keys():
        df.index = pd.to_datetime(dict(year=df.pop(cols["ano"]), month=df.pop(cols["mes"]), day=df.pop(cols["dia"])))
    elif {"year", "month"} <= cols.keys():
        df.index = pd.to_datetime(dict(year=df.pop(cols["year"]), month=df.pop(cols["month"]), day=1)) + pd.offsets.MonthEnd(0)
    df.index.name = "data"
    return df


# ---------------------------------------------------------------- IBGE / SIDRA

def sidra(caminho: str) -> pd.DataFrame:
    """Consulta a API do SIDRA/IBGE. `caminho` no formato da API, ex.:
    't/1737/n1/all/v/63/p/all' (IPCA variação mensal, Brasil, todos os períodos).
    Monte o caminho em https://sidra.ibge.gov.br (aba 'Links de compartilhar' > API).
    Devolve as colunas da API com a 1ª linha como cabeçalho e 'Valor' numérico.
    """
    bruto = json.loads(_baixar("https://apisidra.ibge.gov.br/values/" + caminho.strip("/"), timeout=180))
    df = pd.DataFrame(bruto[1:]).rename(columns=bruto[0])
    df["Valor"] = pd.to_numeric(df["Valor"], errors="coerce")  # '...', '-', 'X' viram NaN
    return df


# ---------------------------------------------------------------- Ipeadata

def ipea(codigo: str) -> pd.Series:
    """Série do Ipeadata pelo código (ex.: 'JPM366_EMBI366' = EMBI+ Brasil, só até 2024-07). Use buscar_ipea()."""
    url = f"http://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{codigo}')"
    v = json.loads(_baixar(url, timeout=180))["value"]
    if not v:
        raise ErroFonte(f"Ipeadata {codigo}: série vazia ou código inexistente")
    df = pd.DataFrame(v)
    if "NIVNOME" in df and (df["NIVNOME"] != "").any():
        df = df[df["NIVNOME"].isin(["", "Brasil"])]  # séries regionais: fica com Brasil
    idx = pd.to_datetime(df["VALDATA"].str[:10])
    return pd.Series(df["VALVALOR"].astype(float).values, index=idx, name=codigo).sort_index()


def buscar_ipea(texto: str, n: int = 30) -> pd.DataFrame:
    """Busca por texto no catálogo do Ipeadata (baixado uma vez e guardado por 30 dias)."""
    meta = json.loads(_baixar("http://www.ipeadata.gov.br/api/odata4/Metadados", validade_h=24 * 30, timeout=240))
    df = pd.DataFrame(meta["value"])
    alvo = df["SERNOME"].fillna("") + " " + df["SERCODIGO"]
    achou = df[alvo.str.contains(texto, case=False, regex=False)]
    cols = [c for c in ["SERCODIGO", "SERNOME", "PERNOME", "UNINOME", "FNTSIGLA", "SERSTATUS", "SERMAXDATA"] if c in df]
    return achou[cols].head(n).reset_index(drop=True)


# ---------------------------------------------------------------- FRED (EUA)

def fred(ids: str | list[str], inicio: str | date | None = None) -> pd.DataFrame:
    """Séries do FRED sem chave de API (fredgraph.csv). Ex.: DGS10, DGS2, VIXCLS,
    DTWEXBGS (dólar amplo), BAMLH0A0HYM2 (HY OAS), T10YIE, NFCI. Pontos ('.') viram NaN.
    O FRED às vezes responde 403/429 a pedidos em sequência (bloqueio temporário do CDN):
    esses códigos são tentados de novo com espera de 5, 10 e 20 s."""
    if isinstance(ids, str):
        ids = [ids]
    ini = _data(inicio, date(1990, 1, 1))
    cols = []
    for i in ids:
        bruto = _baixar("https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": i, "cosd": ini.isoformat()},
                        timeout=120, repetir_status=(403, 429), tentativas=4)
        s = pd.read_csv(io.BytesIO(bruto), index_col=0, parse_dates=True, na_values=".").iloc[:, 0]
        cols.append(s.rename(i))
    df = pd.concat(cols, axis=1)
    df.index.name = "data"
    return df


# ---------------------------------------------------------------- B3 / COTAHIST

_COTAHIST_CAMPOS = [  # (nome, início, fim) 1-indexado, layout oficial da B3
    ("data", 3, 10), ("codbdi", 11, 12), ("ticker", 13, 24), ("tpmerc", 25, 27), ("nome", 28, 39),
    ("especi", 40, 49), ("abertura", 57, 69), ("maxima", 70, 82), ("minima", 83, 95), ("media", 96, 108),
    ("fechamento", 109, 121), ("negocios", 148, 152), ("quantidade", 153, 170), ("volume", 171, 188),
    ("fatcot", 211, 217), ("isin", 231, 242),
]


def cotahist(ano: int, so_lote_padrao: bool = True) -> pd.DataFrame:
    """Cotações diárias de todas as ações da B3 no ano (arquivo COTAHIST, ~80 MB zipado).

    ATENÇÃO: preços NÃO ajustados por proventos, splits ou grupamentos. Para retornos,
    prefira carteiras e fatores do NEFIN; se precisar de ação a ação, ajuste os eventos
    (dados da CVM/B3) e documente. Preços em R$ por unidade de cotação (fatcot).
    """
    DIR_GRANDES.mkdir(parents=True, exist_ok=True)
    arq = DIR_GRANDES / f"COTAHIST_A{ano}.ZIP"
    if not arq.exists() or (ano >= HOJE.year and time.time() - arq.stat().st_mtime > 86400):
        url = f"https://bvmf.bmfbovespa.com.br/InstDados/SerHist/COTAHIST_A{ano}.ZIP"
        with httpx.Client(headers={"User-Agent": UA}, follow_redirects=True, timeout=600) as cli:
            r = cli.get(url)
            r.raise_for_status()
        arq.write_bytes(r.content)
    with zipfile.ZipFile(arq) as z:
        texto = z.read(z.namelist()[0]).decode("latin-1")
    linhas = [l for l in texto.splitlines() if l.startswith("01")]
    df = pd.DataFrame({n: [l[a - 1:b] for l in linhas] for n, a, b in _COTAHIST_CAMPOS})
    for c in ["ticker", "nome", "especi", "codbdi", "tpmerc", "isin"]:
        df[c] = df[c].str.strip()
    df["data"] = pd.to_datetime(df["data"], format="%Y%m%d")
    for c in ["abertura", "maxima", "minima", "media", "fechamento", "volume"]:
        df[c] = df[c].astype("int64") / 100
    for c in ["negocios", "quantidade", "fatcot"]:
        df[c] = df[c].astype("int64")
    df = df[df["tpmerc"] == "010"]  # mercado à vista
    if so_lote_padrao:
        df = df[df["codbdi"] == "02"]
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- B3 / taxas referenciais (curvas)

# TaxaSwap.txt, posições 0-indexadas com fim exclusivo (conferidas em arquivos de 2003, 2015 e 2026)
_TS_CAMPOS = [("data", 11, 19), ("curva", 21, 26), ("descricao", 26, 41), ("dc", 41, 46), ("du", 46, 51),
              ("sinal", 51, 52), ("taxa", 52, 66), ("carac", 66, 67), ("vertice", 67, 72)]
_TS_COLS = ["data", "curva", "descricao", "dc", "du", "taxa", "carac", "vertice"]
DU_PADRAO = (21, 63, 126, 252, 504, 756, 1008, 1260, 1764, 2520)  # 1m, 3m, 6m, 1a, 2a, 3a, 4a, 5a, 7a, 10a


def _ts_url(d: date) -> str:
    return f"https://www.b3.com.br/pesquisapregao/download?filelist=TS{d:%y%m%d}.ex_,"


def _ler_ts(bruto: bytes) -> pd.DataFrame:
    try:
        externo = zipfile.ZipFile(io.BytesIO(bruto))
    except zipfile.BadZipFile:
        raise ErroFonte("B3 TaxaSwap: a resposta não é um zip")
    if not externo.namelist():  # dia sem pregão: a B3 devolve um zip vazio (22 bytes)
        return pd.DataFrame(columns=_TS_COLS)
    # O arquivo interno é um .ex_ (zip autoextraível do Windows): é LIDO como zip, nunca executado.
    with zipfile.ZipFile(io.BytesIO(externo.read(externo.namelist()[0]))) as interno:
        nome = next(n for n in interno.namelist() if n.lower().endswith(".txt"))
        linhas = [l for l in interno.read(nome).decode("latin-1").splitlines() if len(l) >= 67]
    df = pd.DataFrame({n: [l[a:b] for l in linhas] for n, a, b in _TS_CAMPOS})
    for c in ["curva", "descricao", "carac", "vertice"]:
        df[c] = df[c].str.strip()
    df["data"] = pd.to_datetime(df["data"], format="%Y%m%d")
    df["dc"] = df["dc"].astype("int64")
    df["du"] = df["du"].astype("int64")
    df["taxa"] = df["taxa"].astype("int64") / 1e7
    df.loc[df["sinal"] == "-", "taxa"] *= -1
    return df[_TS_COLS]


def taxas_b3(dia: str | date) -> pd.DataFrame:
    """Todas as curvas referenciais da B3 num pregão (arquivo TaxaSwap da "pesquisa por pregão"), 2003+.

    Colunas: data, curva (código), descricao, dc (dias corridos), du (dias úteis), taxa (% a.a., como
    a B3 publica), carac (F = vértice fixo, M = móvel), vertice. Códigos mais usados (descrição da B3):
      PRE DI x pré · DIC DI x IPCA · DOC cupom cambial limpo (DI x dólar) · ACC cupom cambial ajustado
      DOL DI x dólar · DP dólar x pré · SLP Selic x pré · TR/TP DI x TR / TR x pré · EUC cupom euro
    PRE e DIC: % a.a. base 252 (convenção exponencial). Cupom cambial: em geral linear base 360; confira.
    Dia sem pregão (fim de semana, feriado, data futura) devolve DataFrame vazio.
    Datas passadas ficam em cache sem expirar (o arquivo de um pregão encerrado não muda).
    """
    d = _data(dia, HOJE)
    if d.weekday() >= 5:
        return pd.DataFrame(columns=_TS_COLS)
    validade = 24 * 365 * 100 if (HOJE - d).days > 5 else 1  # recente: pode ainda não ter sido publicado
    return _ler_ts(_baixar(_ts_url(d), validade_h=validade, timeout=60))


def curva_b3(inicio: str | date | None = None, fim: str | date | None = None, curva: str = "PRE",
             freq: str = "M") -> pd.DataFrame:
    """Uma curva referencial da B3 ao longo do tempo, em formato longo (uma linha por data × vértice).

    curva: código da B3 (ver taxas_b3); "PRE" = DI x pré, a curva de juros nominal de mercado.
    freq="M": último pregão de cada mês (~12 downloads/ano); freq="D": todos os pregões (~250/ano).
    O 1º download é lento: um arquivo de 25–320 KB por pregão, ~4 s cada no servidor da B3
    (mensal 2003–hoje ≈ 20 min na 1ª vez). Depois vem do cache, que não expira para datas passadas.
    Cobertura conferida da PRE: vértice de 5a desde 2003-01; de 10a desde 2005-09.
    Para vértices fixos (ex.: 5 anos = 1260 du), passe o resultado para vertices_b3().
    """
    ini = _data(inicio, date(2003, 1, 1))
    fim_ = min(_data(fim, HOJE), HOJE)
    if freq not in ("M", "D"):
        raise ValueError('freq deve ser "M" (mensal) ou "D" (diária)')

    def baixar_dia(d: date) -> pd.DataFrame:
        novo = not _arq_cache(_ts_url(d)).exists()
        df = taxas_b3(d)
        if novo:
            time.sleep(0.2)  # educação com o servidor da B3 em downloads longos
        return df[df["curva"] == curva]

    partes, falhas = [], []
    if freq == "D":
        dias = [x.date() for x in pd.bdate_range(ini, fim_)]
        grupos = [[d] for d in dias]
    else:  # para cada mês, do último dia útil para trás, até achar um pregão
        grupos = []
        for fim_mes in pd.date_range(ini.replace(day=1), fim_, freq="MS"):
            ultimo = min((fim_mes + pd.offsets.MonthEnd(0)).date(), fim_)
            grupos.append([x.date() for x in reversed(pd.bdate_range(max(fim_mes.date(), ini), ultimo))][:10])
    for i, candidatos in enumerate(grupos, 1):
        for d in candidatos:
            try:
                df = baixar_dia(d)
            except ErroFonte as e:
                falhas.append(f"{d}: {e}")
                break
            if len(df):
                partes.append(df)
                break
        if i % 50 == 0:
            print(f"  curva_b3: {i}/{len(grupos)} períodos", file=sys.stderr)
    if falhas:
        print(f"  aviso: curva_b3 falhou em {len(falhas)} datas (ex.: {falhas[0]})", file=sys.stderr)
    if not partes:
        raise ErroFonte(f"curva_b3: nada para a curva '{curva}' entre {ini} e {fim_}")
    return pd.concat(partes, ignore_index=True)


def vertices_b3(df: pd.DataFrame, du: tuple[int, ...] | list[int] = DU_PADRAO) -> pd.DataFrame:
    """Interpola a curva em vértices fixos de dias úteis, por flat-forward (log do fator linear em du),
    a convenção do mercado para DI x pré. Use só com curvas em % a.a. base 252 (PRE, DIC).
    Sem extrapolação: fora dos vértices publicados no dia, NaN. Devolve data × du, em % a.a.
    É a única função deste módulo que interpola, e só roda quando chamada explicitamente."""
    linhas = {}
    for data, g in df[df["du"] > 0].groupby("data"):
        g = g.sort_values("du").drop_duplicates("du")
        x = g["du"].to_numpy(dtype=float)
        logf = x / 252 * np.log1p(g["taxa"].to_numpy() / 100)
        alvo = np.asarray(du, dtype=float)
        lf = np.interp(alvo, x, logf, left=np.nan, right=np.nan)
        linhas[data] = np.expm1(lf * 252 / alvo) * 100
    out = pd.DataFrame.from_dict(linhas, orient="index", columns=list(du))
    out.index.name = "data"
    out.columns.name = "du"
    return out


# ---------------------------------------------------------------- CVM (dados abertos)

def cvm(caminho: str) -> Path:
    """Baixa e extrai um zip de dados.cvm.gov.br/dados/. Devolve a pasta com os CSVs.

    Exemplos de `caminho`:
      CIA_ABERTA/DOC/DFP/DADOS/dfp_cia_aberta_2024.zip   demonstrações anuais (o 'Compustat' BR)
      CIA_ABERTA/DOC/ITR/DADOS/itr_cia_aberta_2024.zip   trimestrais
      FI/DOC/INF_DIARIO/DADOS/inf_diario_fi_202409.zip    cota e PL diários de fundos
    CSVs com sep=';' e encoding latin-1. Valores em VL_CONTA com ESCALA_MOEDA (UNIDADE/MIL).
    """
    destino = DIR_GRANDES / "cvm" / Path(caminho).stem
    if destino.exists() and any(destino.iterdir()):
        return destino
    url = "https://dados.cvm.gov.br/dados/" + caminho.lstrip("/")
    with httpx.Client(headers={"User-Agent": UA}, follow_redirects=True, timeout=600) as cli:
        r = cli.get(url)
        r.raise_for_status()
    destino.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        z.extractall(destino)
    return destino


# ---------------------------------------------------------------- catálogo e CLI

FONTES = """\
FONTE          FUNÇÃO           COBERTURA                         USO TÍPICO
BCB/SGS        sgs()            milhares de séries, 1980+          Selic, CDI, câmbio, IPCA, atividade, crédito, BP
BCB/Focus      focus()          2001+, semanal/diário              expectativas (surpresas = realizado − Focus)
Tesouro Direto tesouro()        2002+, diário                      curva nominal (LTN/NTN-F) e real (NTN-B)
NEFIN/USP      nefin()          2001+, diário/mensal               fatores de risco BR, carteiras, iliquidez, short
IBGE/SIDRA     sidra()          varia                              IPCA desagregado, PIB, PNAD, produção
Ipeadata       ipea()           varia                              EMBI+ Brasil, séries longas compiladas
FRED           fred()           1950+                              juros e condições financeiras dos EUA (choques externos)
B3/COTAHIST    cotahist(ano)    1986+, diário, ação a ação         preços NÃO ajustados; precisa tratar proventos
B3/Taxas ref.  curva_b3()       2003+, diário (1 arquivo/pregão)   curva DI x pré, DI x IPCA, cupom cambial...;
                                                                   vertices_b3() dá vértices fixos (5a = 1260 du)
CVM            cvm(caminho)     2010+ (DFP/ITR), fundos            balanços de companhias, cotas de fundos

LACUNAS CONHECIDAS (gratuito):
- Ajuste do DI1 contrato a contrato: a página antiga da BM&F não responde mais (testado em
  2026-12). A curva referencial DI x pré da B3 (curva_b3, derivada dos DI1) cobre 2003+.
  ETTJ da ANBIMA: não está aqui.
- Swaps DI×pré do SGS (7805-7817...) foram descontinuados em 2019 (use curva_b3).
- Opções/vol implícita: IVol-BR do NEFIN parou em 2022-04.
- EMBI+ Brasil no Ipeadata (JPM366_EMBI366) parou em 2024-07. Alternativa: CDS 5a (pago) ou
  spread de títulos soberanos em US$; diga a limitação no plano.
- Fundamentos ação a ação já prontos (book-to-market etc.): só montando a partir da CVM.
- Intraday / alta frequência (para surpresas de Copom em janela de 30 min): não disponível;
  use variação diária do DI/Tesouro no dia da decisão ou surpresa vs. Focus (com a ressalva).
"""


def _resumo(df: pd.DataFrame | pd.Series) -> str:
    d = df if isinstance(df, pd.DataFrame) else df.to_frame()
    return f"{len(d)} linhas · {d.index.min()} → {d.index.max()}\n{d.tail(3).to_string()}"


def _teste() -> int:
    casos = {
        "SGS 432 meta Selic": lambda: sgs(432, inicio="2024-01-01"),
        "SGS 1 PTAX (janelas de 10a)": lambda: sgs({1: "ptax"}, inicio="2005-01-01"),
        "buscar_sgs('swap')": lambda: buscar_sgs("swap", 3),
        "Focus IPCA anual": lambda: focus("IPCA", "anuais", inicio="2026-10-01"),
        "Focus Selic": lambda: focus(tipo="selic", inicio="2026-10-01"),
        "Tesouro Direto": lambda: tesouro().tail(3),
        "NEFIN fatores mensal": lambda: nefin("fatores_mensal"),
        "NEFIN carteiras (xls)": lambda: nefin("port_tamanho"),
        "SIDRA IPCA": lambda: sidra("t/1737/n1/all/v/63/p/last%203"),
        "Ipeadata EMBI+": lambda: ipea("JPM366_EMBI366"),
        "buscar_ipea('EMBI')": lambda: buscar_ipea("EMBI", 3),
        "FRED DGS10": lambda: fred("DGS10", inicio="2026-01-01"),
        "B3 curva DI x pré (2015-01-02)": lambda: curva_b3("2015-01-02", "2015-01-02", freq="D"),
    }
    falhas = 0
    for nome, f in casos.items():
        try:
            r = f()
            n = len(r)
            print(f"OK   {nome}: {n} linhas")
        except Exception as e:
            falhas += 1
            print(f"FALHA {nome}: {type(e).__name__}: {e}")
    print(f"\n{len(casos) - falhas}/{len(casos)} fontes OK")
    return 1 if falhas else 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 20)
    pd.set_option("display.max_colwidth", 70)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fontes")
    sub.add_parser("teste")
    p = sub.add_parser("buscar-sgs"); p.add_argument("texto")
    p = sub.add_parser("buscar-ipea"); p.add_argument("texto")
    p = sub.add_parser("sgs"); p.add_argument("codigos", nargs="+", type=int)
    p.add_argument("--inicio"); p.add_argument("--fim"); p.add_argument("--csv")
    p = sub.add_parser("focus"); p.add_argument("indicador", nargs="?", default="IPCA")
    p.add_argument("--tipo", default="anuais"); p.add_argument("--inicio")
    p = sub.add_parser("tesouro"); p.add_argument("--titulo")
    p = sub.add_parser("nefin"); p.add_argument("nome", nargs="?")
    p = sub.add_parser("ipea"); p.add_argument("codigo")
    p = sub.add_parser("fred"); p.add_argument("ids", nargs="+"); p.add_argument("--inicio")
    p = sub.add_parser("curva-b3"); p.add_argument("data", nargs="?")
    p.add_argument("--curva", default="PRE"); p.add_argument("--listar", action="store_true")
    a = ap.parse_args()

    if a.cmd == "fontes":
        print(FONTES)
        print("Séries SGS conferidas:")
        for c, (n, u, per) in SGS_CONHECIDAS.items():
            print(f"  {c:>6}  {n} [{u}, {per}]")
        print("\nNEFIN:")
        for k, (_, d) in NEFIN.items():
            print(f"  {k:<18} {d}")
    elif a.cmd == "teste":
        return _teste()
    elif a.cmd == "buscar-sgs":
        print(buscar_sgs(a.texto).to_string())
    elif a.cmd == "buscar-ipea":
        print(buscar_ipea(a.texto).to_string())
    elif a.cmd == "sgs":
        df = sgs(a.codigos, a.inicio, a.fim)
        print(_resumo(df))
        if a.csv:
            df.to_csv(a.csv); print(f"salvo em {a.csv}")
    elif a.cmd == "focus":
        df = focus(a.indicador, a.tipo, a.inicio)
        print(f"{len(df)} linhas\n{df.tail(5).to_string()}")
    elif a.cmd == "tesouro":
        df = tesouro(a.titulo)
        ult = df[df["data"] == df["data"].max()]
        print(f"{len(df)} linhas, {df['data'].min().date()} → {df['data'].max().date()}\nÚltima data:\n{ult.to_string()}")
    elif a.cmd == "nefin":
        if not a.nome:
            for k, (_, d) in NEFIN.items():
                print(f"{k:<18} {d}")
        else:
            print(_resumo(nefin(a.nome)))
    elif a.cmd == "ipea":
        print(_resumo(ipea(a.codigo)))
    elif a.cmd == "fred":
        print(_resumo(fred(a.ids, a.inicio)))
    elif a.cmd == "curva-b3":
        d = _data(a.data, HOJE)
        df = taxas_b3(d)
        if df.empty:
            print(f"{d}: sem pregão (ou arquivo ainda não publicado)")
        elif a.listar:
            r = df.groupby(["curva", "descricao"]).agg(vertices=("du", "size"), du_max=("du", "max"))
            print(r.reset_index().to_string(index=False))
        else:
            c = df[df["curva"] == a.curva]
            print(f"{a.curva} em {d}: {len(c)} vértices publicados, du de {c['du'].min()} a {c['du'].max()}")
            print("Vértices fixos (flat-forward, % a.a.):")
            print(vertices_b3(c).round(3).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())
