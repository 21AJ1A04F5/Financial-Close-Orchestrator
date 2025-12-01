from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pandas as pd

DATA_DIR = Path("data")


class LedgerConnector:
    def __init__(self, data_path: Path | None = None):
        self.data_path = data_path or DATA_DIR / "sample_ledgers.csv"

    def fetch_trial_balance(self) -> pd.DataFrame:
        return pd.read_csv(self.data_path)


class BankConnector:
    def __init__(self, data_path: Path | None = None):
        self.data_path = data_path or DATA_DIR / "sample_bank.csv"

    def fetch_statements(self) -> pd.DataFrame:
        return pd.read_csv(self.data_path)


def detect_variances(trial_balance: pd.DataFrame, threshold: float = 0.02) -> List[Dict]:
    variances: List[Dict] = []
    for _, row in trial_balance.iterrows():
        prior = row["prior_balance"]
        current = row["current_balance"]
        if prior == 0:
            continue
        delta = (current - prior) / prior
        if abs(delta) >= threshold:
            variances.append(
                {
                    "account": row["account"],
                    "description": row["description"],
                    "delta_pct": round(delta * 100, 2),
                    "current": current,
                    "prior": prior,
                }
            )
    return variances


def reconcile_bank(statements: pd.DataFrame) -> Dict:
    statements["difference"] = statements["bank_balance"] - statements["book_balance"]
    unresolved = statements[statements["difference"].abs() > 100]
    return {
        "items": statements.to_dict(orient="records"),
        "unresolved_count": int(len(unresolved)),
        "unresolved_accounts": unresolved["account"].tolist(),
    }


def tie_out_intercompany(trial_balance: pd.DataFrame) -> Dict:
    interco = trial_balance[trial_balance["account"].astype(str).str.startswith("7")]
    net = interco["current_balance"].sum()
    return {
        "net": float(net),
        "status": "balanced" if abs(net) <= 500 else "imbalance",
        "accounts": interco.to_dict(orient="records"),
    }
