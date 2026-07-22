# Gandalf Study - Curatorial Summary

This report summarizes the quantitative and qualitative artifacts produced by the analysis pipeline shipped with this replication package. Sample: N=17 valid respondents, all of whom provided informed consent.

## 1. Sample summary

- **Role**: Developer (12, 70.6%); Tech Lead/Architect (4, 23.5%); Other (1, 5.9%)
- **Experience**: 2-5 yrs (11, 64.7%); 6-10 yrs (6, 35.3%)
- **Prior automated review familiarity**: None (2, 11.8%); Low (4, 23.5%); Moderate (10, 58.8%); High (1, 5.9%)
- **Exposure to Gandalf**: 1-3 mo (2, 11.8%); 3-6 mo (4, 23.5%); >6 mo (11, 64.7%)

**System domain (Q2.3 normalized to controlled English vocabulary):** customer service (8), device provisioning (2), crm (2), billing (2), internal innovation (1), data engineering (1), sales (1)

## 2. Constructs

| Construct | k items | Mean | alpha | Highest-agreement item | Lowest-agreement item |
|---|---|---|---|---|---|
| Perceived Ease of Use (PEOU) | 4 | 4.18 | 0.586 | q3_1 (4.53) | q3_2 (3.88) |
| Perceived Usefulness (PU) | 5 | 3.92 | 0.921 | q4_1 (4.29) | q4_3 (3.53) |
| Trust (Trust) | 2 | 3.91 | 0.860 | q5_2 (4.00) | q5_1 (3.82) |
| Behavioral Intention (BI) | 3 | 4.37 | 0.963 | q6_3 (4.53) | q6_1 (4.24) |
| Architectural Impact (ArchImpact) | 4 | 3.53 | 0.876 | q7_3 (3.94) | q7_1 (3.00) |

Trust comprises the two declared-trust items only (q5_1, q5_2): inter-item r = 0.764, Spearman-Brown 0.866 (Cronbach's alpha, 0.860, reported for completeness; alpha is unstable for two-item scales). The validation-behavior item q5_3 ("I felt the need to manually validate the suggestions") is kept out of the construct and reported as a separate single-item measure: mean 3.82, median 4.0, SD 0.95, agreement 12/17 (70.6%). It feeds the Q5.1 x Q5.3 quadrant below.

## 3. Calibrated-trust pattern

2x2 quadrant cross-tabulating declared trust (Q5.1) with the need for manual validation (Q5.3); each axis is dichotomized into agreement (scores 4-5) vs. otherwise (1-3).

| Quadrant | n |
|---|---|
| calibrated trust (Q5.1 high + Q5.3 high) | 8 |
| blind trust (Q5.1 high + Q5.3 low) | 5 |
| defensive distrust (Q5.1 low + Q5.3 high) | 4 |
| disengagement (Q5.1 low + Q5.3 low) | 0 |

**Reading:** the dominant quadrant is *calibrated* (n=8 / 17), consistent with the qualitative pattern of using Gandalf as support under human review.

## 4. Subgroup splits by role and by exposure time

Small subgroups; reported as illustrative descriptive means only. No inferential testing.

**By role (Scrum Master excluded, n=1):**

| Construct | Developer (n=12) | Tech Lead/Architect (n=4) |
|---|---|---|
| Perceived Ease of Use | 4.21 | 4.38 |
| Perceived Usefulness | 3.85 | 4.40 |
| Trust | 3.75 | 4.50 |
| Behavioral Intention | 4.19 | 5.00 |
| Architectural Impact | 3.60 | 3.56 |

**By exposure time:**

| Construct | 1-3 mo (n=2) | 3-6 mo (n=4) | >6 mo (n=11) |
|---|---|---|---|
| Perceived Ease of Use | 4.62 | 4.50 | 3.98 |
| Perceived Usefulness | 4.30 | 3.55 | 3.98 |
| Trust | 3.75 | 4.12 | 3.86 |
| Behavioral Intention | 4.17 | 4.67 | 4.30 |
| Architectural Impact | 3.88 | 3.94 | 3.32 |

## 5. Notable correlation pairs (Spearman)

- q6_2 x q6_3: rho = +0.91
- q4_4 x q4_5: rho = +0.87
- q6_1 x q6_2: rho = +0.86
- q4_5 x q7_2: rho = +0.84
- q7_2 x q7_3: rho = +0.84

## 6. Q8 thematic codes

The counts below reflect the final code assignments after the inter-rater reliability procedure described in Section 7 of this report; per-cell provenance is in `irr/final_codes.csv`.

### Q8.1 - Perceived benefits

- **`unseen-issue-detection`** (11 respondents)
  - R12: "The machine never gets tired of reading code, so it doesn't let small errors and inconsistencies slip through, things that human analyses miss due to fatigue, especially on large PRs."
- **`code-standardization`** (4 respondents)
  - R13: "The main perceived benefits were identifying off-standard names, suggesting improvements to make them clearer and aligned with project conventions, and detecting repeated code snippets, encouraging reuse and cleaner organization."
- **`cycle-acceleration`** (3 respondents)
  - R8: "Fast review, improvement suggestions almost always well described, a debate facilitator among team members."

### Q8.2 - Perceived limitations

- **`context-blindness`** (10 respondents)
  - R15: "On small fixes -- since the customer service system, despite being over four years old, has never reached a stable moment because of constant improvements and new features -- there's a lot of intertwined code, and on small fixes the tool brings suggestions that don't stay confined to what was changed but extend to the file itself."
- **`business-rules-blindness`** (4 respondents)
  - R4: "It does not know business rules, project architecture, the task context behind the PR, the project-wide 'utils' functions, the differences between layers; error handling is problematic and contextless; misinterpretation of non-null values across layers; suggestions are often nonsensical; lefthook + golangci-lint is far more effective than a contextless AI that frequently makes nonsensical suggestions and may lead less-experienced developers into mistakes."
- **`architectural-blindness`** (3 respondents)
  - R4: "It does not know business rules, project architecture, the task context behind the PR, the project-wide 'utils' functions, the differences between layers; error handling is problematic and contextless; misinterpretation of non-null values across layers; suggestions are often nonsensical; lefthook + golangci-lint is far more effective than a contextless AI that frequently makes nonsensical suggestions and may lead less-experienced developers into mistakes."

### Q8.3 - Distrust scenarios

- **`complex-business-logic`** (7 respondents)
  - R8: "Code reviews that depend on a broader task context. For example, modifying parts of the code that communicate with an old project or with larger structures that aren't ready yet and it flags them as wrong."
- **`business-critical`** (2 respondents)
  - R13: "I wouldn't trust Gandalf mainly in critical situations, such as changes involving sensitive business rules, financial impact, security (authentication, authorization, encryption), or customer data."
- **`security-sensitive`** (2 respondents)
  - R13: "I wouldn't trust Gandalf mainly in critical situations, such as changes involving sensitive business rules, financial impact, security (authentication, authorization, encryption), or customer data."

### Q8.4 - Required improvements

- **`repo-wide-context`** (10 respondents)
  - R4: "Per-project specialization. Gandalf doesn't have enough context for code review; it needs to 'understand' what is being analyzed -- seeing the 'git diff' is not enough. It must 'know' what each layer of the project does, 'know' the 'utils' and 'oops' packages, have basic 'understanding' of business rules and access to the PR description and the Jira task to 'understand' what it is analyzing."
- **`language-domain-config`** (6 respondents)
  - R4: "Per-project specialization. Gandalf doesn't have enough context for code review; it needs to 'understand' what is being analyzed -- seeing the 'git diff' is not enough. It must 'know' what each layer of the project does, 'know' the 'utils' and 'oops' packages, have basic 'understanding' of business rules and access to the PR description and the Jira task to 'understand' what it is analyzing."
- **`human-feedback-loop`** (3 respondents)
  - R3: "Have a simpler-to-pronounce name or a different command to invoke it in pull requests ('/review', '/ask'). I'd remove the fluff about the character behind the name, since it makes the recommendations tedious to read; keep it objective and technical. I'd also like a weekly statistical and descriptive report on the team's PRs to understand the most cited problems and better guide the team."

### Q8.5 - Use in critical projects

- **`would-use-as-first-pass`** (12 respondents)
  - R3: "Yes, because it's good at validating small potential problems that can occur in typed languages where the developer trusts that 'it compiled' then it works in production -- where a null-pointer issue could crash the application."
- **`would-use-with-double-review`** (4 respondents)
  - R12: "Yes, but not without a human reviewer supervising the same PRs. In my view Gandalf serves to catch errors humans missed, mostly at the file or at most task level. Large and complex projects still need humans who understand the rules, concepts, and decisions."
- **`conditional-on-improvements`** (2 respondents)
  - R11: "Yes, because it's an auxiliary tool to ensure quality of the products and projects developed, even though Gandalf isn't yet in a mature/complete stage."

## 7. Inter-rater reliability of the Q8 coding

All 85 cells (17 respondents x 5 questions) were independently re-coded, blind to the original assignments and working from the code book alone, by two additional coders: an external researcher with no ties to the project or the company (coder A) and a co-author who did not participate in the original coding (coder B). Artifacts in `irr/`; the computation is reproduced by `python scripts/irr_q8.py`.

| Pair | Identical cells | Raw agreement | Pooled Cohen's kappa |
|---|---|---|---|
| original x coder A | 50/85 | 0.893 | 0.705 |
| original x coder B | 37/85 | 0.861 | 0.599 |
| coder A x coder B | 42/85 | 0.868 | 0.594 |

Krippendorff's alpha across the three coders (binary, code-by-cell): 0.635, reported as a robustness check because several codes are rare (assigned to only a few respondents), a regime in which kappa is unstable. Per-code and per-question agreement are in `irr/agreement_by_code.csv` and `irr/agreement_by_question.csv`.

Divergences were resolved by a two-of-three majority vote followed by discussion of the cells flagged by the coders; in three cells the discussion retained the original assignment on explicit textual grounds. The resolution changed the final assignment in 21 of the 85 cells. Cell-by-cell provenance is in `irr/final_codes.csv`; the pre-resolution original coding is frozen in `irr/original_codes_pre_resolution.csv`, and the final codes are applied in `scripts/code_q8.py` via the `FINAL_CODE_OVERRIDES` mapping.

## 8. Deployment descriptive aggregates

Descriptive operational data from the January to April 2026 deployment window, recomputed from the raw review logs by `scripts/deployment_metrics.py` and shipped as T7 (`tables/T7_deployment_metrics.{csv,tex}`). Headline aggregates: 603 PRs reviewed across 38 anonymized repositories; 783 review verdicts (147 approved, 360 approved with reservations, 276 not approved); 100 PRs with more than one review cycle, of which 41 improved the final verdict after the developer acted on the feedback. The two invocation-mode counts (418 automatic, 185 explicit developer commands) were extracted by the company from GitHub events and are reported as provided. The raw review logs are not redistributed, since they contain repository and user identifiers.

## 9. Artifact mapping

Indicative mapping between artifacts in this package and the destination in the manuscript.

| Artifact | Suggested destination | Rationale |
|---|---|---|
| F1 Likert stacked | Paper - Section 6 | Visual synthesis of the 19 Likert items. |
| F2 Trust x Validation | Paper - Section 6 | Calibrated-trust pattern; central qualitative finding. |
| F3 Spearman heatmap | Appendix / Supplementary | N=17 limits formal interpretation. |
| F4 Means by role | Appendix / Supplementary | Small subgroups; illustrative. |
| F5 Means by exposure | Appendix / Supplementary | Small N in two groups; illustrative. |
| F6 Means by experience | Appendix / Supplementary | N=11 vs. 6; illustrative. |
| F7 Q8 thematic | Paper - Section 6 | Qualitative synthesis underpinning Section 7. |
| T1 Sample demographics | Paper - Section 5/6 | Sample characterization. |
| T2 Project context | Paper - Section 5/6 | Contextualizes N=17. |
| T3 Likert descriptives | Paper / Appendix | Item-level detail. |
| T4 Cronbach alpha | Paper - Section 6 | Internal consistency per construct. |
| T5 Trust quadrants | Paper - Section 6 | Companion to F2. |
| T6 Q8 thematic | Paper / Appendix | Companion to F7 with English quotes. |
| T7 Deployment metrics | Paper - Section 6 | Descriptive operational aggregates of the deployment window. |

_End of REPORT._
