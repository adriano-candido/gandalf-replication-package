# Q8 Thematic Codebook

This document defines every code used in the thematic analysis of the five open-ended questions (Q8.1 through Q8.5). The codebook was built a priori from a careful manual reading of the 17 responses and refined iteratively during coding. Coding is multilabel: a single response may receive up to three codes, and an empty list is a valid outcome (e.g. when a respondent declares no perceived limitation).

The codes are also encoded in `scripts/code_q8.py` as the `Q8_CODEBOOK` dictionary; the per-respondent assignments and English translations are encoded as `RESPONDENT_CODES`. Each row in `tables/q8_codes.csv` corresponds to one (respondent, question) cell with the assigned codes and the English translation used in the manuscript.

## Q8.1 - Perceived benefits

> "What are the main benefits you perceive in using Gandalf?"

| Code | Definition |
|---|---|
| `unseen-issue-detection` | The agent flags issues that human reviewers had missed (e.g. naming inconsistencies, null-pointer risks, repeated code). |
| `code-standardization` | The agent enforces or surfaces project-level conventions and reduces variance in style and structure. |
| `support-large-prs` | The agent provides cognitive support specifically when reviewing large diffs that strain human attention. |
| `cycle-acceleration` | The agent shortens the perceived time-to-merge or the time spent in review. |
| `team-collaboration-support` | The agent supports collaboration dynamics (debate facilitation, alignment, mentorship). |
| `best-practice-reinforcement` | The agent reinforces general engineering best practices (DRY, SOLID, performance, security) on the diff. |
| `naming-quality` | The agent flags naming quality issues (variables, functions, identifiers). |

## Q8.2 - Perceived limitations

> "What limitations do you perceive in Gandalf's review?"

| Code | Definition |
|---|---|
| `context-blindness` | The agent operates only on the diff and lacks visibility into the rest of the repository or the surrounding system. |
| `false-positives` | The agent flags issues that are not actual problems in the project's context. |
| `no-cross-pr-learning` | The agent does not learn from previous PRs or from feedback patterns over time (stateless). |
| `unaware-of-utilities` | The agent does not recognize project-wide utility packages, helpers or shared abstractions. |
| `over-rigidity` | The agent applies generic rules too rigidly without considering project tolerances or technical debt. |
| `business-rules-blindness` | The agent does not know the business rules or domain logic of the system. |
| `architectural-blindness` | The agent does not recognize architectural decisions, layer boundaries or design patterns. |

## Q8.3 - Distrust scenarios

> "In what scenarios would you distrust Gandalf's review?"

| Code | Definition |
|---|---|
| `business-critical` | Reviews of changes that touch business-critical paths or revenue-impacting flows. |
| `complex-business-logic` | Changes that require understanding non-trivial business rules, state machines or domain semantics. |
| `legacy-tribal-knowledge` | Reviews of legacy code where correctness depends on tribal knowledge not encoded in the diff. |
| `security-sensitive` | Changes affecting authentication, authorization, cryptography, sensitive data or other security-critical concerns. |
| `architectural-decisions` | Reviews where the change re-negotiates an architectural decision rather than implementing one. |

## Q8.4 - Required improvements

> "What improvements does Gandalf need to be more useful in your context?"

| Code | Definition |
|---|---|
| `repo-wide-context` | Extend the agent's context beyond the diff to include neighboring files, the PR description, related task descriptions and architectural documentation. |
| `learning-from-history` | Persistent memory across PRs: recognize organizational patterns, calibrate from accept/reject feedback, detect drift over time. |
| `severity-tiers` | Distinguish between informational, recommended and blocking suggestions; let the team filter by severity. |
| `language-domain-config` | Allow configuration tailored to specific languages, frameworks or organizational domains. |
| `human-feedback-loop` | Incorporate explicit feedback from reviewers into the agent's behavior over time. |

## Q8.5 - Use in critical projects

> "Would you use Gandalf in critical projects? Under what conditions?"

| Code | Definition |
|---|---|
| `would-use-with-double-review` | Yes, conditional on a human reviewer also supervising the same PR. |
| `would-not-use` | No, the respondent would not adopt the agent in critical projects. |
| `would-use-as-first-pass` | Yes, as a first-pass automatic review before the human reviewer (gatekept by humans afterwards). |
| `conditional-on-improvements` | Yes, but only after specific improvements (most often the items in Q8.4) are addressed. |

## Coding procedure

- The codebook above was defined a priori and refined iteratively while reading the 17 responses.
- Coding is multilabel; each `(respondent_id, question)` cell admits up to 3 codes.
- An empty code list is a valid outcome and is not treated as a missing value.
- Coding was carried out by a single coder; no formal inter-rater agreement coefficient was computed. To compensate, every assigned code is reported in `tables/q8_codes.csv` and `tables/T6_q8_thematic_frequencies.{csv,tex}`, allowing any third party to inspect and re-apply the scheme.
- Quotations used in the manuscript are translated from the original survey language into English; the English translations shipped here are the ones used in the manuscript text, defined a priori during coding.
