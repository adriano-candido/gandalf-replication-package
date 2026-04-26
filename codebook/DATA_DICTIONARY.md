# Data Dictionary

This document describes the schema of the survey instrument, the constructs derived from the Likert items, and the controlled vocabularies used during analysis. It is the reference for anyone inspecting the artifacts in `tables/` or the analytical pipeline in `scripts/`.

## Source instrument

The questionnaire contains eight blocks (1-8). Blocks 1 and 2 collect participant and project context. Blocks 3-7 are five-point Likert scales (anchored from "strongly disagree" to "strongly agree") that operationalize the five constructs described below. Block 8 contains five open-ended questions analyzed through thematic coding (see `Q8_CODEBOOK.md`).

The survey was administered online (Google Forms) in the participants' native language. Likert text responses are deterministically mapped to the integer codes 1..5 in `scripts/code_likert.py`. Free-text responses to Q2.3 are normalized into a controlled English vocabulary (`system_domain`); Q8 free text is preserved internally for thematic coding but is not exported to the public artifacts of this package.

## Column reference

| Column | Type | Description |
|---|---|---|
| `respondent_id` | int (1..17) | Stable anonymous identifier assigned at load time. |
| `timestamp` | datetime | Submission timestamp (raw export only). |
| `consent` | str | Explicit consent token. The pipeline accepts a small set of positive tokens (case-insensitive); see `POSITIVE_CONSENT_VALUES` in `scripts/load_data.py`. |
| `q1_1` | str | Self-reported professional experience band. |
| `q1_2` | str | Self-reported role on the team. |
| `q1_3` | str | Self-reported familiarity with prior automated review tooling. |
| `q1_4` | str | Self-reported time of exposure to Gandalf. |
| `q2_1` | -- | **Dropped on load.** Originally captured the system name; never exposed by `load_responses()` and not present in any downstream artifact. |
| `q2_2` | str | Current involvement with the project (Low / Medium / High). |
| `q2_3` | str | Free-text project purpose. Mapped to `system_domain` (controlled English vocabulary). |
| `q2_4` | str | Self-reported organizational impact of the project. |
| `q2_5` | str | Lifecycle stage of the project. |
| `q2_6` | str | Team size band. |
| `q3_1`..`q3_4` | int (1..5) | Perceived Ease of Use (PEOU). |
| `q4_1`..`q4_5` | int (1..5) | Perceived Usefulness (PU). |
| `q5_1`..`q5_3` | int (1..5) | Trust in AI. `q5_3` is reverse-coded as `q5_3_reverse = 6 - q5_3` for aggregation in the Trust index and Cronbach's alpha. The original `q5_3` is preserved on the original scale for the Q5.1 x Q5.3 quadrant analysis. |
| `q6_1`..`q6_3` | int (1..5) | Behavioral Intention (BI). |
| `q7_1`..`q7_4` | int (1..5) | Architectural and organizational Impact (ArchImpact). |
| `q8_1`..`q8_5` | str | Free-text open-ended responses (kept internally for coding; not exported). |
| `system_domain` | str | Controlled English domain (see vocabulary below). |

## Constructs

| Code | Label | Items | k | Aggregation |
|---|---|---|---|---|
| PEOU | Perceived Ease of Use | q3_1, q3_2, q3_3, q3_4 | 4 | Mean of items per respondent. |
| PU | Perceived Usefulness | q4_1, q4_2, q4_3, q4_4, q4_5 | 5 | Mean of items per respondent. |
| Trust | Trust in AI | q5_1, q5_2, q5_3_reverse | 3 | Mean of items per respondent (Q5.3 is reverse-coded). |
| BI | Behavioral Intention | q6_1, q6_2, q6_3 | 3 | Mean of items per respondent. |
| ArchImpact | Architectural Impact | q7_1, q7_2, q7_3, q7_4 | 4 | Mean of items per respondent. |

Internal consistency is reported per construct in `tables/T4_cronbach_alpha.{csv,tex}`, computed using the standard Cronbach's alpha formula on the item-by-respondent matrix.

## Likert mapping

The five Likert positions used in the original instrument map to integer codes as follows. The keys in this map reflect the literal strings used in the survey (in the participants' native language); the script aborts on any unmapped value to avoid silent miscoding.

| Position | Code |
|---|---|
| Strongly disagree | 1 |
| Partially disagree | 2 |
| Neither agree nor disagree | 3 |
| Partially agree | 4 |
| Strongly agree | 5 |

## System domain - controlled vocabulary

Q2.3 (free-text project purpose) is normalized into one of the following controlled English domains. New responses outside this set abort the pipeline and require explicit curation in `Q2_3_TO_DOMAIN`.

- `customer service`
- `device provisioning`
- `billing`
- `sales`
- `data engineering`
- `crm`
- `internal innovation`

## Subgroup vocabularies

The analysis pipeline derives English subgroup labels from the raw responses for the following dimensions:

- `role_group`: `Developer`, `Tech Lead/Architect`, `Other` (Scrum Master is mapped to `Other` and excluded from role-based comparisons due to n=1).
- `experience_group`: `2-5 yrs`, `6-10 yrs`.
- `familiarity_group`: `None`, `Low`, `Moderate`, `High`.
- `exposure_group`: `1-3 mo`, `3-6 mo`, `>6 mo`.
- `involvement_group`, `impact_group`: `Low`, `Medium`, `High`.
- `lifecycle_group`: `Early development`, `Continuous evolution`, `Stable`, `Legacy (mostly maintenance)`.
- `team_size_group`: `1-5 people`, `6-10 people`, `11-20 people`, `>20 people`.

The mapping dictionaries from raw responses (in the survey's native language) to these English labels are defined explicitly in `scripts/run_analysis.py` and serve as the single source of truth for the subgroup splits reported in the manuscript.

## Reverse-coded item

`q5_3` ("I feel the need to manually validate the suggestions") is kept on its original scale for the cross-tabulation Q5.1 x Q5.3 (see `tables/T5_trust_quadrants.{csv,tex}` and `figures/F2_trust_validation_quadrant.{pdf,png}`) and is reverse-coded as `q5_3_reverse = 6 - q5_3` for aggregation in the Trust construct. This dual encoding is intentional and is documented in `scripts/code_likert.py`.
