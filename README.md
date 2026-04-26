# Gandalf Replication Package

Replication package for the empirical study on developer perceptions of **Gandalf**, an LLM-based automated code-review agent that operates on GitHub pull requests. The study reports the perceptions of 17 software professionals (developers, tech leads/architects, and one Scrum Master) who interacted with the agent in a large industrial setting.

This package contains the analytical pipeline (scripts), the aggregated quantitative artifacts (tables, figures, and Cronbach's alpha), and the thematic codes assigned to the open-ended responses, all of which together reproduce every quantitative claim and every figure reported in the manuscript.

## Contents

```
gandalf-replication-package/
├── README.md                       This file
├── LICENSE                         MIT License (code) / CC-BY 4.0 (artifacts)
├── CITATION.cff                    Citation metadata
├── requirements.txt                Python dependencies
├── REPORT.md                       Curatorial summary in English
├── scripts/
│   ├── load_data.py                Loads and normalizes raw responses
│   ├── code_likert.py              Maps Likert text answers to 1..5
│   ├── code_q8.py                  Thematic codes for the Q8 open-ended questions
│   ├── plot_style.py               Matplotlib style configuration
│   └── run_analysis.py             Orchestrator: regenerates all tables and figures
├── tables/
│   ├── T1_sample_demographics.{csv,tex}
│   ├── T2_project_context.{csv,tex}
│   ├── T3_likert_descriptives.{csv,tex}
│   ├── T4_cronbach_alpha.{csv,tex}
│   ├── T5_trust_quadrants.{csv,tex}
│   ├── T6_q8_thematic_frequencies.{csv,tex}
│   └── q8_codes.csv                Per-respondent thematic codes + English translation
├── figures/
│   ├── F1_likert_stacked.{pdf,png}
│   ├── F2_trust_validation_quadrant.{pdf,png}
│   ├── F3_spearman_heatmap.{pdf,png}
│   ├── F4_means_by_role.{pdf,png}
│   ├── F5_means_by_exposure.{pdf,png}
│   ├── F6_means_by_experience.{pdf,png}
│   └── F7_q8_thematic_frequencies.{pdf,png}
└── codebook/
    ├── DATA_DICTIONARY.md          Schema, constructs, controlled vocabulary
    └── Q8_CODEBOOK.md              Definition of every thematic code used in Q8
```

## Reproducibility statement

Every quantitative claim made in the manuscript can be verified by inspecting the artifacts shipped in `tables/` and `figures/`. The CSV files in `tables/` contain the same numbers reported inline in the paper; the TEX files are the booktabs sources used for typesetting; the figures are provided in vector (PDF) and raster (PNG) form.

The analysis pipeline in `scripts/` is shipped as documentation of the analytical methodology. Running it end-to-end requires the raw individual responses, which are not redistributed in this package to preserve participant confidentiality (see "Data availability" below). The aggregated artifacts in `tables/` and `figures/` reproduce all reported numbers without requiring the raw file.

If the raw responses file is available locally (e.g. to the original authors), the entire pipeline can be regenerated with a single command:

```bash
python -m venv .venv
source .venv/bin/activate            # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_analysis.py
```

The expected raw file is `data/raw_responses.xlsx` with sheet `responses` and the column order documented in `scripts/load_data.py` (35 columns: `timestamp`, `consent`, `q1_1..q8_5`).

## Data availability

The original survey was administered online to professionals at a single industrial site. The raw individual responses are not publicly shared because:

1. The N=17 sample is concentrated in a single organization, which makes background-knowledge re-identification a non-trivial risk for the open-ended Q8 responses, even after dropping direct identifiers.
2. The free-text Q8 responses occasionally reference internal project names, system jargon and team-specific context that are not appropriate for public release without per-line review.
3. Participants consented to participation in the study; the consent form did not explicitly authorize public release of raw individual responses.

What this package shares instead:

- Aggregated quantitative artifacts (`tables/T1` through `tables/T6`) that reproduce every number reported in the manuscript.
- Thematic codes assigned to each respondent's Q8 answer, together with the English translation used in the paper, in `tables/q8_codes.csv`. The original-language source text is intentionally not exported.
- The figures used in the paper, in vector and raster form.
- The full analysis pipeline (scripts) as documentation of the methodology.

## How to cite

If you use this package in academic work, please cite the manuscript and this artifact (see `CITATION.cff` for machine-readable metadata).

## License

- **Code** (`scripts/` and configuration): [MIT License](LICENSE).
- **Aggregated artifacts** (`tables/`, `figures/`, `REPORT.md`, `codebook/`): [Creative Commons Attribution 4.0 International (CC-BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

## Contact

For questions about this replication package, please open an issue in the repository.
