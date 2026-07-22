"""Phase 1 - Likert text -> 1..5 numeric coding.

Applies a single deterministic mapping to every Likert item across the
PEOU, PU, Trust, BI and Architectural Impact constructs (19 items total).
Q5.3 (need for manual validation; reverse-worded in the original
instrument) is not aggregated into any construct: it is analyzed as a
separate validation-behavior measure, on its original scale, and feeds
the Trust x Manual Validation quadrant.
"""

from __future__ import annotations

import pandas as pd

LIKERT_MAP: dict[str, int] = {
    "Discordo totalmente": 1,
    "Discordo parcialmente": 2,
    "Nem concordo, nem discordo": 3,
    "Concordo parcialmente": 4,
    "Concordo totalmente": 5,
}

LIKERT_ITEMS: list[str] = [
    "q3_1", "q3_2", "q3_3", "q3_4",
    "q4_1", "q4_2", "q4_3", "q4_4", "q4_5",
    "q5_1", "q5_2", "q5_3",
    "q6_1", "q6_2", "q6_3",
    "q7_1", "q7_2", "q7_3", "q7_4",
]

CONSTRUCTS: dict[str, list[str]] = {
    "PEOU": ["q3_1", "q3_2", "q3_3", "q3_4"],
    "PU": ["q4_1", "q4_2", "q4_3", "q4_4", "q4_5"],
    # Q5.3 is deliberately excluded: it measures validation behavior, not
    # declared trust, and is reported as a separate single-item measure.
    "Trust": ["q5_1", "q5_2"],
    "BI": ["q6_1", "q6_2", "q6_3"],
    "ArchImpact": ["q7_1", "q7_2", "q7_3", "q7_4"],
}

# Single-item measure analyzed separately from the constructs above:
# need for manual validation (kept on its original 1..5 scale; feeds the
# Q5.1 x Q5.3 quadrant).
VALIDATION_ITEM: str = "q5_3"

CONSTRUCT_LABELS: dict[str, str] = {
    "PEOU": "Perceived Ease of Use",
    "PU": "Perceived Usefulness",
    "Trust": "Trust",
    "BI": "Behavioral Intention",
    "ArchImpact": "Architectural Impact",
}


def code_likert(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of ``df`` with all Likert items coded to 1..5.
    Aborts on any unmapped value.
    """
    out = df.copy()
    for col in LIKERT_ITEMS:
        if col not in out.columns:
            raise ValueError(f"Expected Likert column missing: {col}")
        unmapped = set(out[col].dropna().unique()) - set(LIKERT_MAP.keys())
        if unmapped:
            raise ValueError(
                f"Unmapped Likert value(s) in {col}: {sorted(unmapped)!r}"
            )
        out[col] = out[col].map(LIKERT_MAP).astype("Int64")
    return out


def construct_score(df: pd.DataFrame, construct: str) -> pd.Series:
    """Mean of the construct's items per respondent (1..5 scale)."""
    items = CONSTRUCTS[construct]
    return df[items].astype(float).mean(axis=1)


if __name__ == "__main__":
    from load_data import load_responses

    df = code_likert(load_responses())
    print(df[LIKERT_ITEMS].head().to_string())
    print()
    for c in CONSTRUCTS:
        print(f"{c} mean: {construct_score(df, c).mean():.3f}")
    print(f"Validation (q5_3) mean: {df[VALIDATION_ITEM].astype(float).mean():.3f}")
