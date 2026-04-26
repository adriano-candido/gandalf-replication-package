"""Phase 1 - orchestrator.

Reads the canonical dataframe (load_data), applies Likert coding
(code_likert), builds the Q8 long-format table (code_q8), and emits:

- ``tables/T1_sample_demographics.{csv,tex}``
- ``tables/T2_project_context.{csv,tex}``
- ``tables/T3_likert_descriptives.{csv,tex}``
- ``tables/T4_cronbach_alpha.{csv,tex}``
- ``tables/T5_trust_quadrants.{csv,tex}``
- ``tables/T6_q8_thematic_frequencies.{csv,tex}``
- ``tables/q8_codes.csv`` (Q8 codes per respondent, one row per cell)
- ``figures/F1_likert_stacked.{pdf,png}``
- ``figures/F2_trust_validation_quadrant.{pdf,png}``
- ``figures/F3_spearman_heatmap.{pdf,png}``
- ``figures/F4_means_by_role.{pdf,png}``
- ``figures/F5_means_by_exposure.{pdf,png}``
- ``figures/F6_means_by_experience.{pdf,png}``
- ``figures/F7_q8_thematic_frequencies.{pdf,png}``
- ``REPORT.md`` (English curatorial summary)

All artifacts are regenerated from scratch on every run; the raw responses
file is never modified.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from code_likert import (  # noqa: E402
    CONSTRUCTS,
    CONSTRUCT_LABELS,
    LIKERT_ITEMS,
    code_likert,
    construct_score,
)
from code_q8 import (  # noqa: E402
    Q8_CODEBOOK,
    build_q8_codes,
    write_q8_codes_csv,
)
from load_data import EXCEL_PATH, load_responses  # noqa: E402
from plot_style import (  # noqa: E402
    ACCENT_WARM,
    LIKERT_LABELS,
    LIKERT_PALETTE,
    QUADRANT_DEFAULT,
    QUADRANT_HEALTHY,
    configure as configure_style,
    diverging_stacked_bar,
    save_figure,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLES_DIR = PROJECT_ROOT / "tables"
FIGURES_DIR = PROJECT_ROOT / "figures"
REPORT_PATH = PROJECT_ROOT / "REPORT.md"

ITEM_LABELS_EN: dict[str, str] = {
    "q3_1": "PEOU1 - Easy to learn in the review flow",
    "q3_2": "PEOU2 - Interaction is clear and understandable",
    "q3_3": "PEOU3 - Requires little extra effort during review",
    "q3_4": "PEOU4 - Easy CI/CD integration",
    "q4_1": "PU1 - Surfaces issues missed by humans",
    "q4_2": "PU2 - Suggestions improve review quality",
    "q4_3": "PU3 - Improves architectural code quality",
    "q4_4": "PU4 - Reduces cognitive load during review",
    "q4_5": "PU5 - Accelerates the review cycle",
    "q5_1": "TR1 - I trusted Gandalf's recommendations",
    "q5_2": "TR2 - Suggestions were technically correct",
    "q5_3": "TR3 - I felt the need to validate manually",
    "q6_1": "BI1 - Would accept continued use in workflow",
    "q6_2": "BI2 - Intend to keep using whenever possible",
    "q6_3": "BI3 - Would recommend to other teams",
    "q7_1": "AI1 - Influenced architectural decisions",
    "q7_2": "AI2 - Encouraged architectural standardization",
    "q7_3": "AI3 - Helped team collaboration",
    "q7_4": "AI4 - Could reduce technical debt over time",
}


# ---------------------------------------------------------------------------
# Demographics & subgroup attributes
# ---------------------------------------------------------------------------
#
# The dictionaries below map the raw answers as they appear in the survey
# export (in the original survey language) to the controlled English labels
# used throughout the analysis and in the manuscript. The keys are literal
# strings copied from the questionnaire choices and must not be translated;
# the values are the canonical English labels reported in tables and figures.
# See ``codebook/DATA_DICTIONARY.md`` for the full subgroup vocabulary.

ROLE_GROUP: dict[str, str] = {
    "Desenvolvedor": "Developer",
    "Desenvolvedor Sênior": "Developer",
    "Tech Lead / Arquiteto": "Tech Lead/Architect",
    "Scrum Master": "Other",
}
EXPERIENCE_LABEL: dict[str, str] = {
    "2–5 anos": "2-5 yrs",
    "6–10 anos": "6-10 yrs",
}
EXPOSURE_LABEL: dict[str, str] = {
    "1–3 meses": "1-3 mo",
    "3–6 meses": "3-6 mo",
    "> 6 meses": ">6 mo",
}
FAMILIARITY_LABEL: dict[str, str] = {
    "Nenhuma": "None",
    "Baixa": "Low",
    "Moderada": "Moderate",
    "Alta": "High",
}
INVOLVEMENT_LABEL: dict[str, str] = {
    "Alto – atuação frequente ou central no projeto": "High",
    "Médio – participação recorrente": "Medium",
    "Baixo – interação pontual": "Low",
}
IMPACT_LABEL: dict[str, str] = {
    "Alto – falhas geram prejuízos significativos ou afetam clientes diretamente": "High",
    "Médio – falhas geram impacto operacional moderado": "Medium",
    "Baixo – falhas têm impacto reduzido": "Low",
}
LIFECYCLE_LABEL: dict[str, str] = {
    "Início / desenvolvimento inicial": "Early development",
    "Em evolução contínua": "Continuous evolution",
    "Estável": "Stable",
    "Legado (manutenção predominante)": "Legacy (mostly maintenance)",
}
TEAM_SIZE_LABEL: dict[str, str] = {
    "1–5 pessoas": "1-5 people",
    "6–10 pessoas": "6-10 people",
    "11–20 pessoas": "11-20 people",
    "Mais de 20 pessoas": ">20 people",
}


def add_subgroup_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["role_group"] = out["q1_2"].map(ROLE_GROUP).fillna("Other")
    out["experience_group"] = out["q1_1"].map(EXPERIENCE_LABEL).fillna(out["q1_1"])
    out["exposure_group"] = out["q1_4"].map(EXPOSURE_LABEL).fillna(out["q1_4"])
    out["familiarity_group"] = out["q1_3"].map(FAMILIARITY_LABEL).fillna(out["q1_3"])
    out["involvement_group"] = out["q2_2"].map(INVOLVEMENT_LABEL).fillna(out["q2_2"])
    out["impact_group"] = out["q2_4"].map(IMPACT_LABEL).fillna(out["q2_4"])
    out["lifecycle_group"] = out["q2_5"].map(LIFECYCLE_LABEL).fillna(out["q2_5"])
    out["team_size_group"] = out["q2_6"].map(TEAM_SIZE_LABEL).fillna(out["q2_6"])
    return out


# ---------------------------------------------------------------------------
# LaTeX (booktabs) helpers
# ---------------------------------------------------------------------------


def _escape_latex(value: object) -> str:
    s = str(value)
    s = s.replace("\\", r"\textbackslash{}")
    replacements = {
        "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    return s


def write_booktabs(
    df: pd.DataFrame,
    path: Path,
    *,
    caption: str,
    label: str,
    column_format: str | None = None,
    align_numeric: bool = True,
    full_width: bool = False,
) -> Path:
    cols = list(df.columns)
    if column_format is None:
        if align_numeric:
            column_format = "l" + "r" * (len(cols) - 1)
        else:
            column_format = "l" * len(cols)
    # In two-column layouts (elsarticle 5p) the default ``table`` env
    # restricts the float to a single column. Wide tables need ``table*``
    # to span the full text width.
    env = "table*" if full_width else "table"
    lines = []
    lines.append("% Auto-generated by scripts/run_analysis.py")
    lines.append(f"\\begin{{{env}}}[t]")
    lines.append("\\centering")
    lines.append(f"\\caption{{{_escape_latex(caption)}}}")
    lines.append(f"\\label{{{label}}}")
    lines.append(f"\\begin{{tabular}}{{{column_format}}}")
    lines.append("\\toprule")
    lines.append(" & ".join(_escape_latex(c) for c in cols) + " \\\\")
    lines.append("\\midrule")
    for _, row in df.iterrows():
        lines.append(
            " & ".join(_escape_latex(row[c]) for c in cols) + " \\\\"
        )
    lines.append("\\bottomrule")
    lines.append("\\end{tabular}")
    lines.append(f"\\end{{{env}}}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def write_table(df: pd.DataFrame, basename: str, *, caption: str,
                label: str, column_format: str | None = None,
                align_numeric: bool = True,
                full_width: bool = False) -> tuple[Path, Path]:
    csv_path = TABLES_DIR / f"{basename}.csv"
    tex_path = TABLES_DIR / f"{basename}.tex"
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)
    write_booktabs(
        df, tex_path,
        caption=caption, label=label,
        column_format=column_format, align_numeric=align_numeric,
        full_width=full_width,
    )
    return csv_path, tex_path


# ---------------------------------------------------------------------------
# Tables T1..T6
# ---------------------------------------------------------------------------


def _freq_pct(series: pd.Series, n_total: int, order: list[str] | None = None) -> pd.DataFrame:
    counts = series.value_counts()
    if order:
        counts = counts.reindex(order, fill_value=0)
    rows = []
    for level, n in counts.items():
        rows.append({"level": level, "n": int(n), "pct": f"{(n / n_total) * 100:.1f}%"})
    return pd.DataFrame(rows)


def build_t1_sample_demographics(df: pd.DataFrame, n_total: int) -> pd.DataFrame:
    rows = []
    for label, series, order in [
        ("Role", df["role_group"], ["Developer", "Tech Lead/Architect", "Other"]),
        ("Experience", df["experience_group"], ["2-5 yrs", "6-10 yrs"]),
        (
            "Prior automated review familiarity",
            df["familiarity_group"],
            ["None", "Low", "Moderate", "High"],
        ),
        ("Exposure to Gandalf", df["exposure_group"], ["1-3 mo", "3-6 mo", ">6 mo"]),
    ]:
        sub = _freq_pct(series, n_total, order=order)
        for _, r in sub.iterrows():
            if r["n"] == 0:
                continue
            rows.append({
                "category": label,
                "level": r["level"],
                "n": r["n"],
                "pct": r["pct"],
            })
    return pd.DataFrame(rows)


def build_t2_project_context(df: pd.DataFrame, n_total: int) -> pd.DataFrame:
    rows = []
    for label, series, order in [
        ("Involvement (Q2.2)", df["involvement_group"], ["Low", "Medium", "High"]),
        ("Organizational impact (Q2.4)", df["impact_group"], ["Low", "Medium", "High"]),
        (
            "Lifecycle stage (Q2.5)",
            df["lifecycle_group"],
            [
                "Early development",
                "Continuous evolution",
                "Stable",
                "Legacy (mostly maintenance)",
            ],
        ),
        (
            "Team size (Q2.6)",
            df["team_size_group"],
            [
                "1-5 people", "6-10 people", "11-20 people", ">20 people",
            ],
        ),
        (
            "System domain (Q2.3, controlled)",
            df["system_domain"],
            sorted(df["system_domain"].unique()),
        ),
    ]:
        sub = _freq_pct(series, n_total, order=order)
        for _, r in sub.iterrows():
            if r["n"] == 0:
                continue
            rows.append({
                "category": label,
                "level": r["level"],
                "n": r["n"],
                "pct": r["pct"],
            })
    return pd.DataFrame(rows)


def build_t3_likert_descriptives(df_likert: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for item in LIKERT_ITEMS:
        x = df_likert[item].astype(float)
        agree = (x >= 4).sum()
        rows.append({
            "item": item,
            "label": ITEM_LABELS_EN[item],
            "n": int(x.notna().sum()),
            "median": f"{x.median():.1f}",
            "mean": f"{x.mean():.2f}",
            "sd": f"{x.std(ddof=1):.2f}",
            "pct_agree": f"{(agree / x.notna().sum()) * 100:.1f}%",
        })
    return pd.DataFrame(rows)


def cronbach_alpha(matrix: np.ndarray) -> float:
    """Standard Cronbach's alpha for a (n_subjects x k_items) numeric matrix."""
    matrix = np.asarray(matrix, dtype=float)
    n_items = matrix.shape[1]
    if n_items < 2:
        return float("nan")
    item_var = matrix.var(axis=0, ddof=1).sum()
    total_var = matrix.sum(axis=1).var(ddof=1)
    if total_var <= 0:
        return float("nan")
    return float((n_items / (n_items - 1)) * (1 - item_var / total_var))


def build_t4_cronbach(df_likert: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for construct, items in CONSTRUCTS.items():
        mat = df_likert[items].astype(float).to_numpy()
        alpha = cronbach_alpha(mat)
        rows.append({
            "construct": construct,
            "label": CONSTRUCT_LABELS[construct],
            "k_items": len(items),
            "alpha": f"{alpha:.3f}",
        })
    return pd.DataFrame(rows)


def build_t5_quadrants(df_likert: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    q5_1 = df_likert["q5_1"].astype(float)
    q5_3 = df_likert["q5_3"].astype(float)
    high_trust = q5_1 >= 4
    high_validation = q5_3 >= 4

    counts = {
        "calibrated": int(((high_trust) & (high_validation)).sum()),
        "blind": int(((high_trust) & (~high_validation)).sum()),
        "defensive": int(((~high_trust) & (high_validation)).sum()),
        "disengaged": int(((~high_trust) & (~high_validation)).sum()),
    }

    rows = [
        {
            "trust_q5_1": "high (4-5)",
            "validation_q5_3": "high (4-5)",
            "label": "calibrated trust",
            "n": counts["calibrated"],
        },
        {
            "trust_q5_1": "high (4-5)",
            "validation_q5_3": "low (1-3)",
            "label": "blind trust",
            "n": counts["blind"],
        },
        {
            "trust_q5_1": "low (1-3)",
            "validation_q5_3": "high (4-5)",
            "label": "defensive distrust",
            "n": counts["defensive"],
        },
        {
            "trust_q5_1": "low (1-3)",
            "validation_q5_3": "low (1-3)",
            "label": "disengagement",
            "n": counts["disengaged"],
        },
    ]
    return pd.DataFrame(rows), counts


def build_t6_q8_thematic(df_q8: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for q, codes in Q8_CODEBOOK.items():
        sub = df_q8[df_q8["question"] == q]
        for code in codes:
            mask = sub["codes"].apply(lambda lst: code in lst)
            n = int(mask.sum())
            if n == 0:
                rep_quote = ""
            else:
                # pick the longest English translation among matched cells
                # as the representative quote (most informative)
                matched = sub[mask].copy()
                matched["len"] = matched["translation_en"].str.len()
                rep_quote = matched.sort_values("len", ascending=False).iloc[0][
                    "translation_en"
                ]
            rows.append({
                "question": q,
                "code": code,
                "frequency": n,
                "representative_quote_en": rep_quote,
            })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Figures F1..F7
# ---------------------------------------------------------------------------


def fig_f1_likert_stacked(df_likert: pd.DataFrame, n_total: int) -> Path:
    panels = [
        ("PEOU - Perceived Ease of Use", ["q3_1", "q3_2", "q3_3", "q3_4"]),
        ("PU - Perceived Usefulness",
         ["q4_1", "q4_2", "q4_3", "q4_4", "q4_5"]),
        ("Trust", ["q5_1", "q5_2", "q5_3"]),
        ("BI - Behavioral Intention", ["q6_1", "q6_2", "q6_3"]),
        ("Architectural Impact", ["q7_1", "q7_2", "q7_3", "q7_4"]),
    ]
    fig, axes = plt.subplots(
        len(panels), 1,
        figsize=(8.5, sum(len(items) for _, items in panels) * 0.42 + 1.6),
        gridspec_kw={"height_ratios": [len(items) for _, items in panels]},
    )
    if len(panels) == 1:
        axes = [axes]
    for ax, (title, items) in zip(axes, panels):
        counts = np.zeros((len(items), 5), dtype=int)
        for i, it in enumerate(items):
            vals = df_likert[it].astype("Int64")
            for v in [1, 2, 3, 4, 5]:
                counts[i, v - 1] = int((vals == v).sum())
        labels = [ITEM_LABELS_EN[it] for it in items]
        diverging_stacked_bar(ax, labels, counts, n_total=n_total)
        ax.set_title(title, loc="left")
    handles = []
    for color, lbl in zip(LIKERT_PALETTE, LIKERT_LABELS):
        handles.append(plt.Rectangle((0, 0), 1, 1, color=color))
    fig.legend(
        handles, LIKERT_LABELS,
        loc="lower center", ncol=5, frameon=False,
        bbox_to_anchor=(0.5, -0.01),
    )
    fig.suptitle(
        f"Likert distribution per item (N={n_total})",
        y=1.0, fontsize=12,
    )
    fig.tight_layout(rect=(0, 0.03, 1, 0.99))
    pdf, _ = save_figure(fig, "F1_likert_stacked", tight=False)
    return pdf


def fig_f2_quadrant(quadrant_counts: dict, n_total: int) -> Path:
    fig, ax = plt.subplots(figsize=(5.6, 5.0))
    cells = [
        # row, col, label, key, color
        (1, 0, "defensive distrust", "defensive", QUADRANT_DEFAULT),
        (1, 1, "calibrated trust", "calibrated", QUADRANT_HEALTHY),
        (0, 0, "disengagement", "disengaged", QUADRANT_DEFAULT),
        (0, 1, "blind trust", "blind", ACCENT_WARM),
    ]
    for row, col, label, key, color in cells:
        ax.add_patch(plt.Rectangle(
            (col, row), 1, 1,
            facecolor=color, edgecolor="black", linewidth=0.8, alpha=0.7,
        ))
        ax.text(
            col + 0.5, row + 0.62,
            label, ha="center", va="center", fontsize=10, fontweight="bold",
        )
        n = quadrant_counts[key]
        ax.text(
            col + 0.5, row + 0.30,
            f"n={n}", ha="center", va="center", fontsize=14,
        )
    ax.set_xlim(0, 2)
    ax.set_ylim(0, 2)
    ax.set_xticks([0.5, 1.5])
    ax.set_xticklabels(["Low validation\n(Q5.3 disagree)", "High validation\n(Q5.3 agree)"])
    ax.set_yticks([0.5, 1.5])
    ax.set_yticklabels(["Low trust\n(Q5.1 disagree)", "High trust\n(Q5.1 agree)"])
    ax.set_aspect("equal")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(f"Trust x Manual Validation quadrants (N={n_total})")
    pdf, _ = save_figure(fig, "F2_trust_validation_quadrant")
    return pdf


def fig_f3_spearman(df_likert: pd.DataFrame) -> Path:
    mat = df_likert[LIKERT_ITEMS].astype(float)
    rho = mat.corr(method="spearman").to_numpy()
    fig, ax = plt.subplots(figsize=(8.6, 7.6))
    im = ax.imshow(rho, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(LIKERT_ITEMS)))
    ax.set_yticks(range(len(LIKERT_ITEMS)))
    ax.set_xticklabels(LIKERT_ITEMS, rotation=45, ha="right")
    ax.set_yticklabels(LIKERT_ITEMS)
    cbar = fig.colorbar(im, ax=ax, fraction=0.045, pad=0.04)
    cbar.set_label(r"Spearman $\rho$")
    for i in range(len(LIKERT_ITEMS)):
        for j in range(len(LIKERT_ITEMS)):
            v = rho[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}",
                        ha="center", va="center",
                        color="black" if abs(v) < 0.6 else "white",
                        fontsize=6.5)
    ax.set_title("Spearman correlation between Likert items (19 items)")
    pdf, _ = save_figure(fig, "F3_spearman_heatmap")
    return pdf


def _construct_means_by_group(df_likert: pd.DataFrame, group_col: str,
                              group_order: list[str]) -> pd.DataFrame:
    rows = []
    for grp in group_order:
        sub = df_likert[df_likert[group_col] == grp]
        if sub.empty:
            continue
        for c in CONSTRUCTS:
            rows.append({
                "group": grp,
                "construct": c,
                "n": len(sub),
                "mean": float(construct_score(sub, c).mean()),
            })
    return pd.DataFrame(rows)


def _grouped_bar(ax, df_means: pd.DataFrame, group_order: list[str],
                 construct_order: list[str], colors: list[str]) -> None:
    n_groups = len(group_order)
    n_constructs = len(construct_order)
    x = np.arange(n_constructs)
    bar_w = 0.8 / max(n_groups, 1)
    for gi, grp in enumerate(group_order):
        sub = df_means[df_means["group"] == grp]
        means = []
        for c in construct_order:
            row = sub[sub["construct"] == c]
            means.append(float(row["mean"].iloc[0]) if not row.empty else np.nan)
        n = int(sub["n"].iloc[0]) if not sub.empty else 0
        ax.bar(
            x + gi * bar_w - 0.4 + bar_w / 2, means,
            width=bar_w, color=colors[gi % len(colors)],
            label=f"{grp} (n={n})",
            edgecolor="white", linewidth=0.4,
        )
    ax.set_xticks(x)
    ax.set_xticklabels([CONSTRUCT_LABELS[c] for c in construct_order],
                       rotation=20, ha="right")
    ax.set_ylim(1, 5)
    ax.set_ylabel("Mean (1-5 scale)")
    ax.axhline(3, color="black", linewidth=0.5, linestyle=":")
    ax.legend(frameon=False, fontsize=9)


def fig_f4_means_by_role(df_likert: pd.DataFrame) -> Path:
    group_order = ["Developer", "Tech Lead/Architect"]
    df_means = _construct_means_by_group(df_likert, "role_group", group_order)
    construct_order = list(CONSTRUCTS.keys())
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    _grouped_bar(ax, df_means, group_order, construct_order,
                 colors=[QUADRANT_HEALTHY, ACCENT_WARM])
    ax.set_title("Construct means by role")
    fig.text(
        0.02, 0.01,
        "Note: descriptive only; Scrum Master (n=1) excluded as non-reviewer role.",
        fontsize=8, color="#444",
    )
    pdf, _ = save_figure(fig, "F4_means_by_role")
    return pdf


def fig_f5_means_by_exposure(df_likert: pd.DataFrame) -> Path:
    group_order = ["1-3 mo", "3-6 mo", ">6 mo"]
    df_means = _construct_means_by_group(df_likert, "exposure_group", group_order)
    construct_order = list(CONSTRUCTS.keys())
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    palette = ["#878787", QUADRANT_HEALTHY, "#1f4f72"]
    for gi, grp in enumerate(group_order):
        sub = df_means[df_means["group"] == grp]
        if sub.empty:
            continue
        means = [
            float(sub[sub["construct"] == c]["mean"].iloc[0])
            for c in construct_order
        ]
        n = int(sub["n"].iloc[0])
        ax.plot(
            range(len(construct_order)), means,
            marker="o", color=palette[gi % len(palette)],
            label=f"{grp} (n={n})", linewidth=1.4,
        )
    ax.set_xticks(range(len(construct_order)))
    ax.set_xticklabels([CONSTRUCT_LABELS[c] for c in construct_order],
                       rotation=20, ha="right")
    ax.set_ylim(1, 5)
    ax.axhline(3, color="black", linewidth=0.5, linestyle=":")
    ax.set_ylabel("Mean (1-5 scale)")
    ax.set_title("Construct means by exposure time to Gandalf")
    ax.legend(frameon=False, fontsize=9)
    fig.text(
        0.02, 0.01,
        "Note: descriptive only. Small n in two of three groups.",
        fontsize=8, color="#444",
    )
    pdf, _ = save_figure(fig, "F5_means_by_exposure")
    return pdf


def fig_f6_means_by_experience(df_likert: pd.DataFrame) -> Path:
    group_order = ["2-5 yrs", "6-10 yrs"]
    df_means = _construct_means_by_group(df_likert, "experience_group", group_order)
    construct_order = list(CONSTRUCTS.keys())
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    _grouped_bar(ax, df_means, group_order, construct_order,
                 colors=[QUADRANT_HEALTHY, "#1f4f72"])
    ax.set_title("Construct means by professional experience")
    fig.text(
        0.02, 0.01,
        "Note: descriptive only.",
        fontsize=8, color="#444",
    )
    pdf, _ = save_figure(fig, "F6_means_by_experience")
    return pdf


def fig_f7_q8_thematic(t6: pd.DataFrame, n_total: int) -> Path:
    questions = ["q8_1", "q8_2", "q8_3", "q8_4", "q8_5"]
    titles = {
        "q8_1": "Q8.1 - Perceived benefits",
        "q8_2": "Q8.2 - Perceived limitations",
        "q8_3": "Q8.3 - Distrust scenarios",
        "q8_4": "Q8.4 - Required improvements",
        "q8_5": "Q8.5 - Use in critical projects",
    }
    fig, axes = plt.subplots(len(questions), 1,
                             figsize=(8.0, 1.9 * len(questions) + 1))
    last_idx = len(questions) - 1
    for i, (ax, q) in enumerate(zip(axes, questions)):
        sub = t6[(t6["question"] == q) & (t6["frequency"] > 0)]
        sub = sub.sort_values("frequency", ascending=True)
        if sub.empty:
            ax.set_axis_off()
            ax.set_title(titles[q] + " (no codes)")
            continue
        ax.barh(
            sub["code"], sub["frequency"],
            color=QUADRANT_HEALTHY, edgecolor="white", linewidth=0.5,
        )
        ax.set_title(titles[q], loc="left")
        if i == last_idx:
            ax.set_xlabel("Respondents")
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.set_xlim(0, max(sub["frequency"].max() + 1, 5))
    fig.suptitle(
        f"Q8 thematic frequencies (N={n_total})",
        y=1.0, fontsize=12,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.99))
    pdf, _ = save_figure(fig, "F7_q8_thematic_frequencies", tight=False)
    return pdf


# ---------------------------------------------------------------------------
# REPORT.md (English)
# ---------------------------------------------------------------------------


def _top_codes(df_q8: pd.DataFrame, q: str, n: int = 3) -> list[tuple[str, int]]:
    counter = Counter()
    for codes in df_q8[df_q8["question"] == q]["codes"]:
        for c in codes:
            counter[c] += 1
    return counter.most_common(n)


def _quote_for_code(df_q8: pd.DataFrame, q: str, code: str) -> tuple[int, str]:
    sub = df_q8[(df_q8["question"] == q) & (df_q8["codes"].apply(lambda lst: code in lst))]
    if sub.empty:
        return -1, ""
    sub = sub.copy()
    sub["len"] = sub["translation_en"].str.len()
    pick = sub.sort_values("len", ascending=False).iloc[0]
    return int(pick["respondent_id"]), str(pick["translation_en"])


def _correlation_pairs(df_likert: pd.DataFrame, top_n: int = 5) -> list[tuple[str, str, float]]:
    mat = df_likert[LIKERT_ITEMS].astype(float)
    rho = mat.corr(method="spearman").to_numpy()
    items = LIKERT_ITEMS
    pairs = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            pairs.append((items[i], items[j], float(rho[i, j])))
    pairs.sort(key=lambda t: abs(t[2]), reverse=True)
    return pairs[:top_n]


def write_report(
    df_likert: pd.DataFrame,
    df_q8: pd.DataFrame,
    t1: pd.DataFrame,
    t3: pd.DataFrame,
    t4: pd.DataFrame,
    quadrant_counts: dict,
    n_total: int,
) -> Path:
    lines: list[str] = []
    lines.append("# Gandalf Study - Curatorial Summary")
    lines.append("")
    lines.append(
        "This report summarizes the quantitative and qualitative artifacts "
        f"produced by the pipeline in this replication package. Sample: N={n_total} "
        "valid respondents, all of whom provided informed consent."
    )
    lines.append("")

    # Sample summary
    lines.append("## 1. Sample summary")
    lines.append("")
    for cat in t1["category"].unique():
        sub = t1[t1["category"] == cat]
        lines.append(f"- **{cat}**: " + "; ".join(
            f"{r['level']} ({r['n']}, {r['pct']})" for _, r in sub.iterrows()
        ))
    lines.append("")
    domain_counts = df_likert["system_domain"].value_counts()
    lines.append(
        "**System domain (Q2.3 normalized to controlled English vocabulary):** "
        + ", ".join(f"{k} ({v})" for k, v in domain_counts.items())
    )
    lines.append("")

    # Constructs
    lines.append("## 2. Constructs")
    lines.append("")
    lines.append(
        "| Construct | k items | Mean | alpha | Highest-agreement item | Lowest-agreement item |"
    )
    lines.append("|---|---|---|---|---|---|")
    for c, items in CONSTRUCTS.items():
        mean_construct = float(construct_score(df_likert, c).mean())
        alpha_row = t4[t4["construct"] == c].iloc[0]
        means_per_item = {it: df_likert[it].astype(float).mean() for it in items}
        max_item = max(means_per_item, key=means_per_item.get)
        min_item = min(means_per_item, key=means_per_item.get)
        lines.append(
            f"| {CONSTRUCT_LABELS[c]} ({c}) | {alpha_row['k_items']} | "
            f"{mean_construct:.2f} | {alpha_row['alpha']} | "
            f"{max_item} ({means_per_item[max_item]:.2f}) | "
            f"{min_item} ({means_per_item[min_item]:.2f}) |"
        )
    lines.append("")

    # Trust pattern
    lines.append("## 3. Calibrated-trust pattern")
    lines.append("")
    lines.append(
        "2x2 quadrant cross-tabulating declared trust (Q5.1) with the need for "
        "manual validation (Q5.3); each axis is dichotomized into agreement "
        "(scores 4-5) vs. otherwise (1-3)."
    )
    lines.append("")
    lines.append("| Quadrant | n |")
    lines.append("|---|---|")
    for label, key in [
        ("calibrated trust (Q5.1 high + Q5.3 high)", "calibrated"),
        ("blind trust (Q5.1 high + Q5.3 low)", "blind"),
        ("defensive distrust (Q5.1 low + Q5.3 high)", "defensive"),
        ("disengagement (Q5.1 low + Q5.3 low)", "disengaged"),
    ]:
        lines.append(f"| {label} | {quadrant_counts[key]} |")
    lines.append("")
    dominant = max(quadrant_counts, key=quadrant_counts.get)
    lines.append(
        f"**Reading:** the dominant quadrant is *{dominant}* "
        f"(n={quadrant_counts[dominant]} / {n_total}), consistent with the "
        "qualitative pattern of using Gandalf as support under human review."
    )
    lines.append("")

    # Subgroup splits
    lines.append("## 4. Subgroup splits by role and by exposure time")
    lines.append("")
    lines.append(
        "Small subgroups; reported as illustrative descriptive means only. "
        "No inferential testing."
    )
    lines.append("")
    lines.append("**By role (Scrum Master excluded, n=1):**")
    role_means = _construct_means_by_group(
        df_likert, "role_group",
        ["Developer", "Tech Lead/Architect"],
    )
    lines.append("")
    lines.append("| Construct | Developer (n=12) | Tech Lead/Architect (n=4) |")
    lines.append("|---|---|---|")
    for c in CONSTRUCTS:
        d = role_means[(role_means["construct"] == c) & (role_means["group"] == "Developer")]
        t = role_means[(role_means["construct"] == c) & (role_means["group"] == "Tech Lead/Architect")]
        d_v = f"{float(d['mean'].iloc[0]):.2f}" if not d.empty else "-"
        t_v = f"{float(t['mean'].iloc[0]):.2f}" if not t.empty else "-"
        lines.append(f"| {CONSTRUCT_LABELS[c]} | {d_v} | {t_v} |")
    lines.append("")
    lines.append("**By exposure time:**")
    exp_means = _construct_means_by_group(
        df_likert, "exposure_group",
        ["1-3 mo", "3-6 mo", ">6 mo"],
    )
    lines.append("")
    lines.append("| Construct | 1-3 mo (n=2) | 3-6 mo (n=4) | >6 mo (n=11) |")
    lines.append("|---|---|---|---|")
    for c in CONSTRUCTS:
        vals = []
        for grp in ["1-3 mo", "3-6 mo", ">6 mo"]:
            sub = exp_means[(exp_means["construct"] == c) & (exp_means["group"] == grp)]
            vals.append(f"{float(sub['mean'].iloc[0]):.2f}" if not sub.empty else "-")
        lines.append(f"| {CONSTRUCT_LABELS[c]} | {vals[0]} | {vals[1]} | {vals[2]} |")
    lines.append("")

    # Correlation pairs
    lines.append("## 5. Notable correlation pairs (Spearman)")
    lines.append("")
    pairs = _correlation_pairs(df_likert, top_n=5)
    for a, b, r in pairs:
        lines.append(f"- {a} x {b}: rho = {r:+.2f}")
    lines.append("")

    # Q8 coded
    lines.append("## 6. Q8 thematic codes")
    lines.append("")
    q8_titles = {
        "q8_1": "Q8.1 - Perceived benefits",
        "q8_2": "Q8.2 - Perceived limitations",
        "q8_3": "Q8.3 - Distrust scenarios",
        "q8_4": "Q8.4 - Required improvements",
        "q8_5": "Q8.5 - Use in critical projects",
    }
    for q, title in q8_titles.items():
        lines.append(f"### {title}")
        lines.append("")
        for code, freq in _top_codes(df_q8, q, n=3):
            rid, en = _quote_for_code(df_q8, q, code)
            lines.append(f"- **`{code}`** ({freq} respondents)")
            if rid > 0:
                lines.append(f"  - R{rid}: \"{en}\"")
        lines.append("")

    # Editorial mapping (artifact -> manuscript destination)
    lines.append("## 7. Artifact mapping")
    lines.append("")
    lines.append(
        "Indicative mapping between artifacts in this package and the "
        "destination in the manuscript."
    )
    lines.append("")
    lines.append("| Artifact | Suggested destination | Rationale |")
    lines.append("|---|---|---|")
    editorial = [
        ("F1 Likert stacked", "Paper - Section 6", "Visual synthesis of the 19 Likert items."),
        ("F2 Trust x Validation", "Paper - Section 6", "Calibrated-trust pattern; central qualitative finding."),
        ("F3 Spearman heatmap", "Appendix / Supplementary", "N=17 limits formal interpretation."),
        ("F4 Means by role", "Appendix / Supplementary", "Small subgroups; illustrative."),
        ("F5 Means by exposure", "Appendix / Supplementary", "Small N in two groups; illustrative."),
        ("F6 Means by experience", "Appendix / Supplementary", "N=11 vs. 6; illustrative."),
        ("F7 Q8 thematic", "Paper - Section 6", "Qualitative synthesis underpinning Section 7."),
        ("T1 Sample demographics", "Paper - Section 5/6", "Sample characterization."),
        ("T2 Project context", "Paper - Section 5/6", "Contextualizes N=17."),
        ("T3 Likert descriptives", "Paper / Appendix", "Item-level detail."),
        ("T4 Cronbach alpha", "Paper - Section 6", "Internal consistency per construct."),
        ("T5 Trust quadrants", "Paper - Section 6", "Companion to F2."),
        ("T6 Q8 thematic", "Paper / Appendix", "Companion to F7 with English quotes."),
    ]
    for art, dest, just in editorial:
        lines.append(f"| {art} | {dest} | {just} |")
    lines.append("")
    lines.append("_End of REPORT._")
    lines.append("")
    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    return REPORT_PATH


# ---------------------------------------------------------------------------
# Pipeline entry-point
# ---------------------------------------------------------------------------


def main() -> None:
    configure_style()
    df_raw = load_responses()
    excel_mtime_before = EXCEL_PATH.stat().st_mtime
    excel_size_before = EXCEL_PATH.stat().st_size

    df_lk = code_likert(df_raw)
    df_lk = add_subgroup_columns(df_lk)
    n_total = len(df_lk)

    df_q8 = build_q8_codes(df_raw)
    write_q8_codes_csv(df_q8)

    # Tables ----------------------------------------------------------------
    # T1, T2, T3 and T6 use ``table*`` (full text width) because the
    # elsarticle 5p layout is two-column and these tables would otherwise
    # overflow the column width.
    t1 = build_t1_sample_demographics(df_lk, n_total)
    write_table(
        t1, "T1_sample_demographics",
        caption="Demographic profile of the participants (N=17).",
        label="tab:t1-demographics",
        full_width=True,
    )

    t2 = build_t2_project_context(df_lk, n_total)
    write_table(
        t2, "T2_project_context",
        caption="Project and system context reported by the participants "
                "(N=17).",
        label="tab:t2-context",
        full_width=True,
    )

    t3 = build_t3_likert_descriptives(df_lk)
    write_table(
        t3, "T3_likert_descriptives",
        caption="Item-level descriptive statistics for the 19 Likert items "
                "(N=17). Pct. agree is the share of responses scoring 4 or 5.",
        label="tab:t3-likert",
        full_width=True,
    )

    t4 = build_t4_cronbach(df_lk)
    write_table(
        t4, "T4_cronbach_alpha",
        caption="Cronbach's alpha for each construct (N=17); item Q5.3 is "
                "reverse-coded before aggregation in Trust.",
        label="tab:t4-alpha",
    )

    t5, quadrant_counts = build_t5_quadrants(df_lk)
    write_table(
        t5, "T5_trust_quadrants",
        caption="Joint distribution of declared trust (Q5.1) and need for "
                "manual validation (Q5.3), dichotomised at agreement "
                "(scores 4-5).",
        label="tab:t5-quadrants",
    )

    t6 = build_t6_q8_thematic(df_q8)
    write_table(
        t6, "T6_q8_thematic_frequencies",
        caption="Frequency of thematic codes assigned to the open-ended "
                "responses Q8.1-Q8.5 (N=17).",
        label="tab:t6-q8",
    )
    # The full table includes a long ``representative_quote_en'' column that
    # would not fit on a printed page. The .tex export drops it (the CSV
    # keeps it intact) and the prose in the Results section already cites
    # representative quotes inline.
    t6_tex = t6[["question", "code", "frequency"]].copy()
    write_booktabs(
        t6_tex, TABLES_DIR / "T6_q8_thematic_frequencies.tex",
        caption="Frequency of thematic codes assigned to the open-ended "
                "responses Q8.1-Q8.5 (N=17).",
        label="tab:t6-q8",
        full_width=True,
    )

    # Figures ---------------------------------------------------------------
    fig_f1_likert_stacked(df_lk, n_total)
    fig_f2_quadrant(quadrant_counts, n_total)
    fig_f3_spearman(df_lk)
    fig_f4_means_by_role(df_lk)
    fig_f5_means_by_exposure(df_lk)
    fig_f6_means_by_experience(df_lk)
    fig_f7_q8_thematic(t6, n_total)

    # Report ----------------------------------------------------------------
    write_report(df_lk, df_q8, t1, t3, t4, quadrant_counts, n_total)

    # Read-only assertion on the raw responses file
    excel_mtime_after = EXCEL_PATH.stat().st_mtime
    excel_size_after = EXCEL_PATH.stat().st_size
    if (excel_mtime_after, excel_size_after) != (excel_mtime_before, excel_size_before):
        raise RuntimeError(
            "Raw responses file was modified during pipeline run; aborting."
        )

    print("Pipeline OK. Tables, figures, q8_codes.csv and REPORT.md generated.")


if __name__ == "__main__":
    main()
