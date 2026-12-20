"""Ferramentas econométricas padrão para os estudos de caso Brasil.

A ideia é que todo estudo use os mesmos métodos, com erros-padrão robustos por padrão,
e devolva tabelas prontas para o relatório. Importe em estudos/<slug>/analise.py:

    from econ_br import ols_hac, regressao_fatores, local_projections, estudo_de_evento, \
        desempenho, tabela_md, salvar_figura

Convenções: retornos em decimal; frequência informada em `periodos_ano` (12 mensal,
252 diário, 52 semanal); erros-padrão Newey-West (HAC) com lags informados ou pela
regra floor(4·(T/100)^(2/9)).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm


def lags_nw(t: int) -> int:
    """Regra de bolso de Newey-West para o número de lags."""
    return int(np.floor(4 * (t / 100) ** (2 / 9)))


def ols_hac(y: pd.Series, X: pd.DataFrame | pd.Series, lags: int | None = None, constante: bool = True):
    """OLS com erros-padrão Newey-West. Alinha e descarta NaN. Devolve o resultado do statsmodels."""
    X = X.to_frame() if isinstance(X, pd.Series) else X
    dados = pd.concat([y.rename("_y"), X], axis=1).dropna()
    Xd = sm.add_constant(dados.drop(columns="_y")) if constante else dados.drop(columns="_y")
    lags = lags_nw(len(dados)) if lags is None else lags
    return sm.OLS(dados["_y"], Xd).fit(cov_type="HAC", cov_kwds={"maxlags": lags})


def regressao_fatores(ret_excesso: pd.Series, fatores: pd.DataFrame, periodos_ano: int = 12,
                      lags: int | None = None) -> pd.Series:
    """Regressão de séries temporais em fatores (CAPM, FF3, Carhart...). Alpha anualizado
    por multiplicação simples (alpha × periodos_ano). Devolve alpha, t(alpha), betas, t, R², N."""
    r = ols_hac(ret_excesso, fatores, lags)
    out = {"alpha_aa": r.params["const"] * periodos_ano, "t_alpha": r.tvalues["const"]}
    for c in fatores.columns:
        out[f"beta_{c}"] = r.params[c]
        out[f"t_{c}"] = r.tvalues[c]
    out["r2"] = r.rsquared
    out["n"] = int(r.nobs)
    return pd.Series(out, name=ret_excesso.name)


def desempenho(ret: pd.Series, periodos_ano: int = 12, rf: pd.Series | None = None) -> pd.Series:
    """Média, vol, Sharpe (anualizados), t-stat da média (HAC), max drawdown, N e período.
    Se `rf` for dado, o Sharpe usa o excesso sobre rf; senão assume que `ret` já é excesso."""
    ret = ret.dropna()
    exc = (ret - rf.reindex(ret.index)).dropna() if rf is not None else ret
    media = exc.mean() * periodos_ano
    vol = exc.std() * np.sqrt(periodos_ano)
    t = ols_hac(exc, pd.DataFrame(index=exc.index), constante=True).tvalues["const"]
    acum = (1 + ret).cumprod()
    dd = (acum / acum.cummax() - 1).min()
    return pd.Series({"media_aa": media, "vol_aa": vol, "sharpe": media / vol if vol else np.nan,
                      "t_media": t, "max_drawdown": dd, "n": len(exc),
                      "inicio": exc.index.min().date(), "fim": exc.index.max().date()}, name=ret.name)


def local_projections(y: pd.Series, choque: pd.Series, horizontes: int = 12,
                      controles: pd.DataFrame | None = None, lags_y: int = 2,
                      cumulativo: bool = True, lags_hac: int | None = None) -> pd.DataFrame:
    """Local projections (Jordà, 2005): para h = 0..H, regride y(t+h) − y(t−1) (cumulativo)
    ou y(t+h) no choque em t, com lags de Δy e controles. Devolve beta, ep, IC 90% e 68%, N por h.
    Erros HAC com lags = h + 1 por padrão (sobreposição dos resíduos)."""
    linhas = []
    dy = y.diff()
    for h in range(horizontes + 1):
        dep = (y.shift(-h) - y.shift(1)) if cumulativo else y.shift(-h)
        X = pd.DataFrame({"choque": choque})
        for l in range(1, lags_y + 1):
            X[f"dy_l{l}"] = dy.shift(l)
        if controles is not None:
            X = X.join(controles, how="left")
        r = ols_hac(dep.rename(f"h{h}"), X, lags=(h + 1) if lags_hac is None else lags_hac)
        b, ep = r.params["choque"], r.bse["choque"]
        linhas.append({"h": h, "beta": b, "ep": ep, "ic90_inf": b - 1.645 * ep, "ic90_sup": b + 1.645 * ep,
                       "ic68_inf": b - ep, "ic68_sup": b + ep, "n": int(r.nobs)})
    return pd.DataFrame(linhas).set_index("h")


def estudo_de_evento(serie: pd.Series, datas: list, antes: int = 1, depois: int = 1,
                     em_diferenca: bool = True) -> pd.DataFrame:
    """Variação de `serie` numa janela em torno de cada data de evento (em observações,
    não dias corridos). em_diferenca=True: nível(t+depois) − nível(t−antes−... ) em pontos;
    False: retorno log. Datas fora do índice usam a próxima observação disponível."""
    s = serie.dropna().sort_index()
    idx = s.index
    linhas = []
    for d in pd.to_datetime(pd.Index(datas)):
        pos = idx.searchsorted(d)
        if pos - antes < 0 or pos + depois >= len(idx):
            continue
        a, b = s.iloc[pos - antes], s.iloc[pos + depois]
        var = (b - a) if em_diferenca else np.log(b / a)
        linhas.append({"evento": d.date(), "data_obs": idx[pos].date(), "variacao": var})
    return pd.DataFrame(linhas)


def tabela_md(df: pd.DataFrame | pd.Series, casas: int = 3) -> str:
    """DataFrame -> tabela Markdown com vírgula decimal."""
    if isinstance(df, pd.Series):
        df = df.to_frame()
    def fmt(v):
        if isinstance(v, (float, np.floating)):
            if np.isnan(v):
                return ""
            if float(v).is_integer() and abs(v) >= 2:  # contagens (N) sem casas decimais
                return f"{int(v):,}".replace(",", ".")
            return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        return str(v)
    cab = "| " + " | ".join([str(df.index.name or "")] + [str(c) for c in df.columns]) + " |"
    sep = "|" + "---|" * (len(df.columns) + 1)
    corpo = ["| " + " | ".join([str(i)] + [fmt(v) for v in row]) + " |" for i, row in zip(df.index, df.values)]
    return "\n".join([cab, sep, *corpo])


def salvar_figura(fig, pasta: str | Path, nome: str) -> Path:
    """Salva PNG (150 dpi) em <pasta>/figuras/<nome>.png e devolve o caminho."""
    destino = Path(pasta) / "figuras"
    destino.mkdir(parents=True, exist_ok=True)
    arq = destino / f"{nome}.png"
    fig.savefig(arq, dpi=150, bbox_inches="tight")
    return arq


if __name__ == "__main__":  # autoteste com dados sintéticos: os parâmetros verdadeiros devem ser recuperados
    rng = np.random.default_rng(0)
    idx = pd.date_range("2000-01-31", periods=600, freq="ME")
    f = pd.DataFrame(rng.normal(0, 0.04, (600, 2)), index=idx, columns=["mkt", "smb"])
    r = 0.002 + 1.2 * f["mkt"] + 0.5 * f["smb"] + rng.normal(0, 0.01, 600)
    print(regressao_fatores(r.rename("teste"), f).round(3).to_string())  # alpha_aa≈0,024, betas≈1,2/0,5
    choque = pd.Series(rng.normal(0, 1, 600), index=idx)
    y = (choque + pd.Series(rng.normal(0, 0.1, 600), index=idx)).cumsum()  # choque desloca o nível em 1, para sempre
    print(local_projections(y, choque, horizontes=3)[["beta", "ep", "n"]].round(3).to_string())  # beta≈1 em todo h
    print(desempenho(r.rename("teste")).to_string())
    print(estudo_de_evento(y, ["2010-06-15", "2015-01-31"], 1, 1))
    print(tabela_md(local_projections(y, choque, horizontes=2)[["beta", "ep"]]))
