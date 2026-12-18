"""Load the thesis datasets with the cleaning decisions recorded in docs/registro_decisioni.md.

Every loader reads the raw CSV from ``data/raw/`` and applies only *structural* cleaning:
types, target coding, duplicates and columns that must never be used. Anything that
learns from the data (imputation, encoding, scaling) belongs in a sklearn Pipeline,
fitted on the training set only, to avoid data leakage.

Usage:
    from churn_profit_driven_thesis.data import load_churn, load_hillstrom

    telco = load_churn("telco")              # telco.X, telco.y, telco.duration
    cell = load_churn("cell2cell", include_leakage=True)   # sensitivity analysis only
    hill = load_hillstrom("Womens E-Mail")   # treatment vs No E-Mail
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

FILES = {
    "telco": Path("telco") / "WA_Fn-UseC_-Telco-Customer-Churn.csv",
    "iranian": Path("iranian") / "Customer Churn.csv",
    "cell2cell": Path("cell2cell") / "cell2celltrain.csv",
    "hillstrom": Path("hillstrom") / "hillstorm_no_indices.csv",
}

# Columns that may be recorded after (or because of) the churn decision.
# Excluded from the main models; included only in the sensitivity analysis (decision 2026-11-30).
LEAKAGE_COLUMNS = {
    "telco": [],
    "iranian": ["Status"],
    "cell2cell": ["RetentionCalls", "RetentionOffersAccepted", "MadeCallToRetentionTeam"],
}

# Column with the months of customer relationship, used for survival analysis (RQ4).
DURATION_COLUMNS = {
    "telco": "tenure",
    "iranian": None,  # not used for survival (decision 2026-11-11)
    "cell2cell": "MonthsInService",  # starts at 6 months: left-truncated, approximate only
}

HILLSTROM_CONTROL = "No E-Mail"
HILLSTROM_TREATMENTS = ("Womens E-Mail", "Mens E-Mail")


@dataclass
class ChurnData:
    """A churn dataset ready for modelling: features, target (1 = churner) and duration column."""

    name: str
    X: pd.DataFrame
    y: pd.Series
    duration: str | None

    def __repr__(self) -> str:
        return (
            f"ChurnData({self.name}: {self.X.shape[0]} customers, {self.X.shape[1]} features, "
            f"churn rate {self.y.mean():.1%}, duration={self.duration!r})"
        )


def _read(name: str, raw_dir: Path) -> pd.DataFrame:
    path = Path(raw_dir) / FILES[name]
    if not path.exists():
        raise FileNotFoundError(
            f"{path} non trovato. Lancia prima: uv run python scripts/download_data.py"
        )
    return pd.read_csv(path)


def _yes_no_to_int(s: pd.Series) -> pd.Series:
    mapped = s.map({"Yes": 1, "No": 0})
    if mapped.isna().any():
        raise ValueError(f"Valori inattesi in {s.name}: {sorted(s[mapped.isna()].unique())}")
    return mapped.astype(int)


def _telco(raw_dir: Path) -> pd.DataFrame:
    df = _read("telco", raw_dir)
    # TotalCharges is text because of 11 blank cells, all customers with tenure 0:
    # they have not been billed yet, so the total is 0 (decision 2026-11-30).
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"].str.strip().replace("", "0"))
    df["Churn"] = _yes_no_to_int(df["Churn"])
    return df.drop(columns=["customerID"])


def _iranian(raw_dir: Path) -> pd.DataFrame:
    df = _read("iranian", raw_dir)
    # Some original names contain double spaces ("Call  Failure"): collapse them.
    df.columns = [" ".join(c.split()) for c in df.columns]
    # 300 exact duplicates, removed before any train/test split (decision 2026-11-11).
    df = df.drop_duplicates().reset_index(drop=True)
    # Age is a relabelling of Age Group (15, 25, 30, 45, 55): keep the documented code.
    return df.drop(columns=["Age"])


def _cell2cell(raw_dir: Path) -> pd.DataFrame:
    df = _read("cell2cell", raw_dir)
    df["Churn"] = _yes_no_to_int(df["Churn"])
    # HandsetPrice is a number stored as text, with "Unknown" for missing values.
    df["HandsetPrice"] = pd.to_numeric(df["HandsetPrice"].replace("Unknown", pd.NA))
    return df.drop(columns=["CustomerID"])


_LOADERS = {"telco": _telco, "iranian": _iranian, "cell2cell": _cell2cell}


def load_churn(name: str, include_leakage: bool = False, raw_dir: Path = RAW_DIR) -> ChurnData:
    """Load a churn dataset ("telco", "iranian" or "cell2cell").

    include_leakage=False (default) drops the columns in LEAKAGE_COLUMNS; set it to True
    only for the sensitivity analysis.
    """
    if name not in _LOADERS:
        raise ValueError(f"Dataset sconosciuto: {name!r}. Scegli tra {sorted(_LOADERS)}")
    df = _LOADERS[name](raw_dir)
    if not include_leakage:
        df = df.drop(columns=LEAKAGE_COLUMNS[name])
    y = df.pop("Churn").rename("churn")
    return ChurnData(name=name, X=df, y=y, duration=DURATION_COLUMNS[name])


def load_hillstrom(treatment: str = "Womens E-Mail", raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    """Load Hillstrom with one treatment arm against the control group.

    Returns the customers who received `treatment` or no e-mail, with a column
    `treatment` (1 = received the e-mail, 0 = control). Outcomes: `visit` (primary),
    `conversion` and `spend`. Duplicate rows are kept: in an experiment every row is a customer.
    """
    if treatment not in HILLSTROM_TREATMENTS:
        raise ValueError(f"Trattamento sconosciuto: {treatment!r}. Scegli tra {HILLSTROM_TREATMENTS}")
    df = _read("hillstrom", raw_dir)
    df = df[df["segment"].isin([treatment, HILLSTROM_CONTROL])].reset_index(drop=True)
    df["treatment"] = (df["segment"] == treatment).astype(int)
    return df.drop(columns=["segment"])
