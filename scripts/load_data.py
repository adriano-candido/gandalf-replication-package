"""Phase 0 - load and normalize.

Reads the raw questionnaire export, discards Q2.1 (system name), normalizes
Q2.3 (project purpose) into a controlled English vocabulary
(``system_domain``), renames columns to short keys, and returns the canonical
in-memory dataframe consumed by the rest of the pipeline.

The raw responses file is read-only. No intermediate file is written.

Note on raw data availability: the survey was administered in Portuguese,
and the raw responses file is not redistributed in this replication package
to preserve participant confidentiality. The aggregated artifacts in
``tables/`` and ``figures/`` reproduce all numbers reported in the
manuscript without requiring access to the raw file. This script is shipped
as documentation of the analytical methodology.
"""

from __future__ import annotations

import unicodedata
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXCEL_PATH = PROJECT_ROOT / "data" / "raw_responses.xlsx"
SHEET_NAME = "responses"

COLUMN_RENAME_ORDER = [
    "timestamp",
    "consent",
    "q1_1", "q1_2", "q1_3", "q1_4",
    "q2_1", "q2_2", "q2_3", "q2_4", "q2_5", "q2_6",
    "q3_1", "q3_2", "q3_3", "q3_4",
    "q4_1", "q4_2", "q4_3", "q4_4", "q4_5",
    "q5_1", "q5_2", "q5_3",
    "q6_1", "q6_2", "q6_3",
    "q7_1", "q7_2", "q7_3", "q7_4",
    "q8_1", "q8_2", "q8_3", "q8_4", "q8_5",
]

# Q2.3 is collected as free text in the original survey language and mapped
# here to a controlled English domain vocabulary. The dictionary is built
# from the 17 known responses; an unknown answer aborts the pipeline so the
# curator can extend the vocabulary explicitly.
Q2_3_TO_DOMAIN: dict[str, str] = {
    "atendimento ao cliente": "customer service",
    "provisionamento de dispositivos": "device provisioning",
    "fornecer autosservicos para parceiros externos": "internal innovation",
    "gestao crm": "crm",
    "cargas de dados para diversos setores": "data engineering",
    "sistema de provisionamento de dispositivos": "device provisioning",
    "financeiro": "billing",
    (
        "o sistema e uma interface entre o usuario e a empresa, integrando "
        "ferramentas de sac, faq, financeiro, suporte e elementos de vendas"
    ): "customer service",
    "financeiro: orquestramento de pagamentos da empresa.": "billing",
    "vendas": "sales",
    "crm de atendimento ao cliente": "crm",
}

# Strings accepted as explicit positive consent in the raw export. The raw
# consent answers are kept in their original survey language; the comparison
# is case-insensitive and tolerates a range of common positive tokens so the
# pipeline does not require post-hoc translation of the consent column.
POSITIVE_CONSENT_VALUES = {"sim", "yes", "y", "true", "1"}

ALLOWED_DOMAINS = {
    "customer service",
    "device provisioning",
    "billing",
    "sales",
    "data engineering",
    "crm",
    "internal innovation",
}


def _strip_accents(text: str) -> str:
    """Normalize unicode and strip combining marks for stable dict lookup."""
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _normalize_q2_3(text: str) -> str:
    return _strip_accents(text.strip().lower())


def map_system_domain(raw: str) -> str:
    """Map a raw Q2.3 free-text answer to the controlled English domain.

    Aborts (raises ``ValueError``) when an unknown answer is encountered, so
    the curator must extend ``Q2_3_TO_DOMAIN`` explicitly instead of letting
    the script silently fall back to a default.
    """
    key = _normalize_q2_3(raw)
    if key not in Q2_3_TO_DOMAIN:
        raise ValueError(
            "Q2.3 answer not in controlled vocabulary, please review and "
            f"extend Q2_3_TO_DOMAIN in load_data.py: {raw!r}"
        )
    domain = Q2_3_TO_DOMAIN[key]
    if domain not in ALLOWED_DOMAINS:
        raise ValueError(
            f"Mapped domain {domain!r} for {raw!r} is not in ALLOWED_DOMAINS."
        )
    return domain


def load_responses() -> pd.DataFrame:
    """Return the canonical dataframe of valid responses (N=17).

    Columns:
        timestamp, consent, q1_1..q1_4, q2_2, q2_3, q2_4..q2_6,
        q3_1..q7_4 (Likert items, original survey language),
        q8_1..q8_5 (open-ended responses, original survey language),
        respondent_id (1..17), system_domain (controlled English vocabulary).

    Q2.1 (system name) is dropped entirely on load and never re-exposed by
    ``load_responses()``. The original Q2.3 free text is kept solely for
    auditing; downstream artifacts must use ``system_domain``.
    """
    if not EXCEL_PATH.exists():
        raise FileNotFoundError(
            "Raw responses file not found: "
            f"{EXCEL_PATH}. The raw file is not redistributed in this "
            "replication package; aggregated artifacts in ``tables/`` and "
            "``figures/`` reproduce all reported numbers without it."
        )

    df = pd.read_excel(EXCEL_PATH, sheet_name=SHEET_NAME)
    if df.shape[1] != len(COLUMN_RENAME_ORDER):
        raise ValueError(
            "Unexpected column count in raw export: "
            f"got {df.shape[1]}, expected {len(COLUMN_RENAME_ORDER)}"
        )
    df.columns = COLUMN_RENAME_ORDER

    df = df[
        df["consent"].astype(str).str.strip().str.lower().isin(POSITIVE_CONSENT_VALUES)
    ].copy()
    df = df.reset_index(drop=True)
    df["respondent_id"] = df.index + 1

    df["system_domain"] = df["q2_3"].astype(str).apply(map_system_domain)

    df = df.drop(columns=["q2_1"])

    expected_n = 17
    if len(df) != expected_n:
        raise ValueError(
            f"Expected N={expected_n} valid responses; got {len(df)}."
        )

    final_cols = (
        ["respondent_id", "timestamp", "consent"]
        + [c for c in COLUMN_RENAME_ORDER if c not in ("timestamp", "consent", "q2_1")]
        + ["system_domain"]
    )
    final_cols = [c for c in final_cols if c in df.columns]
    df = df[final_cols]
    return df


if __name__ == "__main__":
    df = load_responses()
    print(f"Loaded N={len(df)} responses, columns={len(df.columns)}.")
    print(df[["respondent_id", "system_domain"]].to_string(index=False))
