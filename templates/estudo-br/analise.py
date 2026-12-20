"""Estudo de caso Brasil: {título curto}.

Roda de ponta a ponta a partir da raiz do projeto:
    uv run estudos/<slug>/analise.py

Etapas: 1) dados (via br_dados, com cache) -> dados/*.csv
        2) checagens de sanidade -> resultados/checagens.md
        3) especificação principal (a do plano.md, sem mudar) -> resultados/principal.md
        4) robustez planejada -> resultados/robustez.md
        5) figuras -> figuras/*.png
Nenhum número do relatório pode vir de fora dos arquivos gerados aqui.
"""

from __future__ import annotations

import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1]))  # raiz do projeto: br_dados, econ_br

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from br_dados import sgs, focus, tesouro, nefin, sidra, ipea, fred  # noqa: E402,F401
from econ_br import ols_hac, regressao_fatores, local_projections, estudo_de_evento, \
    desempenho, tabela_md, salvar_figura  # noqa: E402,F401

DADOS = AQUI / "dados"
RES = AQUI / "resultados"


def carregar_dados() -> pd.DataFrame:
    """Baixa, transforma e salva. Cada transformação comentada (unidade de entrada -> saída)."""
    raise NotImplementedError


def checagens(df: pd.DataFrame) -> str:
    """Período efetivo, N, NaN por coluna, estatísticas descritivas, extremos com data.
    Confirma as unidades (% vs decimal, a.a. vs a.m.)."""
    linhas = [f"Período: {df.index.min().date()} → {df.index.max().date()} · N = {len(df)}", "",
              "NaN por coluna:", tabela_md(df.isna().sum().rename("nan"), 0), "",
              "Descritivas:", tabela_md(df.describe().T), "",
              "Datas dos extremos:", tabela_md(pd.DataFrame({"min": df.idxmin(), "max": df.idxmax()}).astype(str))]
    return "\n".join(linhas)


def principal(df: pd.DataFrame) -> str:
    """Exatamente a especificação da seção 6 do plano."""
    raise NotImplementedError


def robustez(df: pd.DataFrame) -> str:
    """Os testes da seção 8 do plano, na mesma ordem."""
    raise NotImplementedError


def figuras(df: pd.DataFrame) -> None:
    raise NotImplementedError


def main() -> None:
    DADOS.mkdir(exist_ok=True)
    RES.mkdir(exist_ok=True)
    df = carregar_dados()
    df.to_csv(DADOS / "painel.csv")
    (RES / "checagens.md").write_text(checagens(df), encoding="utf-8")
    (RES / "principal.md").write_text(principal(df), encoding="utf-8")
    (RES / "robustez.md").write_text(robustez(df), encoding="utf-8")
    figuras(df)
    print(f"ok: resultados em {RES}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
