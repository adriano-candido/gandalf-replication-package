"""Inter-rater agreement for the Q8 thematic coding (multi-coder design).

Compares the original coding (frozen pre-resolution in
``irr/original_codes_pre_resolution.csv``; the live
``tables/q8_codes.csv`` carries the post-resolution final codes)
with the two independent blind recodings collected in July 2026:

    - irr/codificacao_cega_q8_coder_A.xlsx (external researcher with
      no ties to the project or the company)
    - irr/codificacao_cega_q8_coder_B.xlsx (co-author, did not
      participate in the original coding)

Both blind coders worked from the standalone code book
(``irr/codebook_q8.md``) and the raw responses only, without access
to the original code assignments. Empty cells are deliberate "no code
applies" decisions (confirmed with both coders on 2026-07-22) and enter the
computation as such.

Reported statistics, over binary code-by-cell decisions (85 cells x codes of
the corresponding question):

    - pairwise raw agreement and Cohen's kappa (original x coder A,
      original x coder B, coder A x coder B), pooled and per question;
    - Krippendorff's alpha (binary nominal) across the three coders, the
      headline statistic of the multi-coder design, robust for rare codes
      where kappa is unstable (the "kappa paradox");
    - per-code assignment counts and agreement.

Also emits the mechanical starting point for divergence resolution
(decision D-3 of docs/PLANO_IRR_TRES_CODIFICADORES.md): per code-by-cell
majority vote (2-of-3) plus a flag for cells that carry a coder comment and
therefore require explicit discussion.

No external dependency beyond pandas/numpy/openpyxl: the coefficients are
implemented directly.

Usage:
    python scripts/irr_q8.py

Outputs:
    - irr/agreement_by_code.csv
    - irr/agreement_by_question.csv
    - irr/divergences.csv (cells where any pair differs, with the
      three code sets, the majority proposal and the discussion flag)
    - irr/majority_codes.csv (2-of-3 majority codes for all 85 cells)
    - console summary
"""

from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from code_q8 import Q8_CODEBOOK  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[1]
IRR_DIR = PROJECT_ROOT / "irr"
ORIGINAL_CSV = IRR_DIR / "original_codes_pre_resolution.csv"
BLIND_XLSX = {
    "coder_a": IRR_DIR / "codificacao_cega_q8_coder_A.xlsx",
    "coder_b": IRR_DIR / "codificacao_cega_q8_coder_B.xlsx",
}
BLIND_SHEET = "Codificação (85 células)"

QUESTIONS = list(Q8_CODEBOOK.keys())
CODERS = ["original", "coder_a", "coder_b"]


def normalize_question(raw: object) -> str:
    """Accept both ``q8_1`` and ``Q8.1`` spellings."""
    return str(raw).strip().lower().replace(".", "_")


def parse_codes(cell: object) -> set[str]:
    if cell is None or (isinstance(cell, float) and np.isnan(cell)):
        return set()
    text = str(cell).strip()
    if not text or text == "(nenhum)":
        return set()
    return {c.strip() for c in text.split(";") if c.strip()}


def load_original(path: Path) -> dict[tuple[int, str], set[str]]:
    df = pd.read_csv(path)
    out: dict[tuple[int, str], set[str]] = {}
    for _, row in df.iterrows():
        key = (int(row["respondent_id"]), normalize_question(row["question"]))
        out[key] = parse_codes(row.get("codes"))
    return out


def load_blind(path: Path) -> tuple[dict[tuple[int, str], set[str]],
                                    dict[tuple[int, str], str]]:
    """Read a blind-coding workbook: codes in 'Código 1..3', comment column."""
    df = pd.read_excel(path, sheet_name=BLIND_SHEET)
    codes: dict[tuple[int, str], set[str]] = {}
    comments: dict[tuple[int, str], str] = {}
    for _, row in df.iterrows():
        key = (int(float(row["R"])), normalize_question(row["Questão"]))
        cell_codes: set[str] = set()
        for col in ("Código 1", "Código 2", "Código 3"):
            cell_codes |= parse_codes(row.get(col))
        codes[key] = cell_codes
        comment = row.get("Comentário")
        if isinstance(comment, str) and comment.strip():
            comments[key] = comment.strip()
    return codes, comments


def cohen_kappa_binary(a: np.ndarray, b: np.ndarray) -> float:
    """Cohen's kappa for two binary vectors (presence/absence of a code)."""
    po = float((a == b).mean())
    pe = float(a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()))
    if np.isclose(pe, 1.0):
        return float("nan")
    return (po - pe) / (1 - pe)


def krippendorff_alpha_binary(columns: list[np.ndarray]) -> float:
    """Krippendorff's alpha for m raters, binary nominal data, no missing."""
    values = np.column_stack(columns).astype(int)  # units x raters
    n_units, m = values.shape
    total = n_units * m
    ones = int(values.sum())
    zeros = total - ones
    if ones == 0 or zeros == 0:
        return float("nan")
    s = values.sum(axis=1)
    # Average within-unit pairwise disagreement.
    do = float((s * (m - s) / (m - 1)).sum()) / total * 2
    de = 2.0 * (ones / total) * (zeros / total) * (total / (total - 1))
    if np.isclose(de, 0.0):
        return float("nan")
    return 1.0 - do / de


def binary_vectors(matrices: dict[str, dict[tuple[int, str], set[str]]],
                   respondents: list[int],
                   questions: list[str]) -> dict[str, np.ndarray]:
    """Stack binary code-by-cell decisions per coder, in a fixed order."""
    out = {}
    for coder, matrix in matrices.items():
        vec = []
        for q in questions:
            for code in Q8_CODEBOOK[q]:
                for rid in respondents:
                    vec.append(1 if code in matrix.get((rid, q), set()) else 0)
        out[coder] = np.array(vec)
    return out


def main() -> None:
    for path in BLIND_XLSX.values():
        if not path.exists():
            raise SystemExit(f"Blind coding not found: {path}")

    matrices = {"original": load_original(ORIGINAL_CSV)}
    comments: dict[str, dict[tuple[int, str], str]] = {}
    for coder, path in BLIND_XLSX.items():
        matrices[coder], comments[coder] = load_blind(path)

    respondents = sorted({rid for rid, _ in matrices["original"]})
    cells = [(rid, q) for rid in respondents for q in QUESTIONS]
    for coder in BLIND_XLSX:
        missing = [key for key in cells if key not in matrices[coder]]
        if missing:
            raise SystemExit(
                f"Coder '{coder}' is missing {len(missing)} cell(s), "
                f"e.g. {missing[:5]}"
            )
        invalid = sorted({
            code for (rid, q), cs in matrices[coder].items()
            for code in cs if code not in Q8_CODEBOOK[q]
        })
        if invalid:
            raise SystemExit(f"Coder '{coder}' uses codes outside the code "
                             f"book: {invalid}")

    # Per-code agreement --------------------------------------------------
    rows = []
    for q in QUESTIONS:
        for code in Q8_CODEBOOK[q]:
            vecs = {
                coder: np.array([
                    1 if code in matrices[coder].get((rid, q), set()) else 0
                    for rid in respondents
                ])
                for coder in CODERS
            }
            row = {"question": q, "code": code}
            for coder in CODERS:
                row[f"n_{coder}"] = int(vecs[coder].sum())
            for c1, c2 in combinations(CODERS, 2):
                row[f"kappa_{c1}_{c2}"] = round(
                    cohen_kappa_binary(vecs[c1], vecs[c2]), 3)
            row["alpha_3coders"] = round(
                krippendorff_alpha_binary([vecs[c] for c in CODERS]), 3)
            rows.append(row)
    by_code = pd.DataFrame(rows)
    by_code.to_csv(IRR_DIR / "agreement_by_code.csv", index=False)

    # Pooled and per-question ---------------------------------------------
    def pooled_stats(questions: list[str]) -> dict[str, float]:
        vecs = binary_vectors(matrices, respondents, questions)
        stats: dict[str, float] = {}
        for c1, c2 in combinations(CODERS, 2):
            stats[f"raw_{c1}_{c2}"] = float((vecs[c1] == vecs[c2]).mean())
            stats[f"kappa_{c1}_{c2}"] = cohen_kappa_binary(vecs[c1], vecs[c2])
        stats["alpha_3coders"] = krippendorff_alpha_binary(
            [vecs[c] for c in CODERS])
        return stats

    overall = pooled_stats(QUESTIONS)
    q_rows = []
    for q in QUESTIONS:
        stats = pooled_stats([q])
        q_rows.append({"question": q,
                       **{k: round(v, 3) for k, v in stats.items()}})
    q_rows.append({"question": "all",
                   **{k: round(v, 3) for k, v in overall.items()}})
    by_question = pd.DataFrame(q_rows)
    by_question.to_csv(IRR_DIR / "agreement_by_question.csv", index=False)

    # Majority (2-of-3) and divergence list --------------------------------
    maj_rows, div_rows = [], []
    for rid, q in cells:
        sets = {c: matrices[c].get((rid, q), set()) for c in CODERS}
        votes = {
            code: sum(1 for c in CODERS if code in sets[c])
            for code in Q8_CODEBOOK[q]
        }
        majority = {code for code, v in votes.items() if v >= 2}
        cell_comments = "; ".join(
            f"{coder}: {comments[coder][(rid, q)]}"
            for coder in BLIND_XLSX if (rid, q) in comments[coder]
        )
        maj_rows.append({
            "respondent_id": rid,
            "question": q,
            "majority_codes": ";".join(sorted(majority)),
            "changes_original": majority != sets["original"],
            "needs_discussion": bool(cell_comments),
        })
        if len({frozenset(sets[c]) for c in CODERS}) > 1:
            div_rows.append({
                "respondent_id": rid,
                "question": q,
                "original": ";".join(sorted(sets["original"])),
                "coder_a": ";".join(sorted(sets["coder_a"])),
                "coder_b": ";".join(sorted(sets["coder_b"])),
                "majority_codes": ";".join(sorted(majority)),
                "blind_consensus_vs_original": (
                    sets["coder_a"] == sets["coder_b"] != sets["original"]),
                "comments": cell_comments,
            })
    pd.DataFrame(maj_rows).to_csv(IRR_DIR / "majority_codes.csv", index=False)
    divergences = pd.DataFrame(div_rows)
    divergences.to_csv(IRR_DIR / "divergences.csv", index=False)

    # Console summary ------------------------------------------------------
    n_cells = len(cells)
    print(f"Respondents: {len(respondents)}; cells: {n_cells}; "
          f"coders: {', '.join(CODERS)}")
    for c1, c2 in combinations(CODERS, 2):
        ident = sum(
            1 for key in cells
            if matrices[c1].get(key, set()) == matrices[c2].get(key, set())
        )
        print(f"{c1} x {c2}: identical cells {ident}/{n_cells}, "
              f"raw {overall[f'raw_{c1}_{c2}']:.3f}, "
              f"kappa {overall[f'kappa_{c1}_{c2}']:.3f}")
    print(f"Krippendorff's alpha (3 coders, binary): "
          f"{overall['alpha_3coders']:.3f}")
    print()
    n_changed = sum(1 for r in maj_rows if r["changes_original"])
    n_flagged = sum(1 for r in maj_rows if r["needs_discussion"])
    print(f"Divergent cells (any pair differs): {len(div_rows)}/{n_cells}")
    print(f"Blind consensus against original: "
          f"{sum(1 for r in div_rows if r['blind_consensus_vs_original'])}")
    print(f"2-of-3 majority changes the original codes in {n_changed} cells")
    print(f"Cells flagged for discussion (coder comments): {n_flagged}")
    print()
    print(by_question.to_string(index=False))


if __name__ == "__main__":
    main()
