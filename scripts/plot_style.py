"""Phase 1 - matplotlib/seaborn style.

Neutral grey palette plus two accent colors to highlight the healthy
quadrant in the Trust x Validation figure. Latin Modern serif font to
match the LaTeX paper. DPI 300, no heavy grid, both PDF (vector) and
PNG (raster) outputs.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = PROJECT_ROOT / "figures"

DPI = 300

# Diverging Likert palette: strong-disagree -> neutral -> strong-agree.
# Neutral greys with a subtle warm/cool divergence so that the figure stays
# legible in greyscale print as well.
LIKERT_PALETTE = [
    "#4d4d4d",  # 1 - Strongly disagree (dark grey)
    "#878787",  # 2 - Disagree (mid grey)
    "#cccccc",  # 3 - Neutral (light grey)
    "#7fbfdf",  # 4 - Agree (cool blue)
    "#2c7fb8",  # 5 - Strongly agree (deep blue)
]

QUADRANT_HEALTHY = "#2c7fb8"   # calibrated trust
QUADRANT_DEFAULT = "#cccccc"   # other quadrants
ACCENT_WARM = "#d6604d"        # for highlights when needed

LIKERT_LABELS = [
    "Strongly disagree",
    "Disagree",
    "Neutral",
    "Agree",
    "Strongly agree",
]


def configure() -> None:
    """Apply the global matplotlib/seaborn style. Idempotent."""
    mpl.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": [
                "Latin Modern Roman",
                "CMU Serif",
                "DejaVu Serif",
                "serif",
            ],
            "mathtext.fontset": "cm",
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "savefig.dpi": DPI,
            "figure.dpi": 110,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def save_figure(fig, basename: str, *, tight: bool = True) -> tuple[Path, Path]:
    """Save ``fig`` as both PDF and PNG into ``analysis/figures/``."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    if tight:
        fig.tight_layout()
    pdf_path = FIGURES_DIR / f"{basename}.pdf"
    png_path = FIGURES_DIR / f"{basename}.png"
    fig.savefig(pdf_path)
    fig.savefig(png_path, dpi=DPI)
    plt.close(fig)
    return pdf_path, png_path


def diverging_stacked_bar(ax, item_labels, counts_matrix, *, n_total: int) -> None:
    """Plot a diverging stacked bar centered on the neutral category.

    Parameters
    ----------
    ax: matplotlib axes.
    item_labels: list of item labels (one per row, plotted top-down).
    counts_matrix: numpy array shape (n_items, 5) with the Likert counts
        in order [strongly_disagree, disagree, neutral, agree, strongly_agree].
    n_total: total respondents (for percentage scaling).
    """
    n_items = counts_matrix.shape[0]
    pct = counts_matrix / n_total * 100.0

    # Center bar on the neutral category: half of neutral pulled to the
    # negative side, half to the positive side.
    neg_offset = pct[:, 0] + pct[:, 1] + pct[:, 2] / 2.0

    # Negative side (right-to-left order so colors line up)
    left = -neg_offset
    for i, color in zip(range(3), LIKERT_PALETTE[:3]):
        widths = pct[:, i]
        ax.barh(
            np.arange(n_items),
            widths,
            left=left,
            color=color,
            edgecolor="white",
            linewidth=0.4,
            label=LIKERT_LABELS[i] if i < 3 else None,
        )
        left = left + widths

    # Positive side starts from neutral midpoint
    left = pct[:, 2] / 2.0
    for i, color in zip(range(3, 5), LIKERT_PALETTE[3:]):
        widths = pct[:, i]
        ax.barh(
            np.arange(n_items),
            widths,
            left=left,
            color=color,
            edgecolor="white",
            linewidth=0.4,
            label=LIKERT_LABELS[i],
        )
        left = left + widths

    ax.axvline(0, color="black", linewidth=0.6)
    ax.set_yticks(np.arange(n_items))
    ax.set_yticklabels(item_labels)
    ax.invert_yaxis()
    ax.set_xlim(-100, 100)
    ax.set_xlabel("% of respondents")
