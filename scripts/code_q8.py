"""Phase 1 - Q8 thematic coding (assisted, hardcoded).

Each of the five Q8 open-ended questions is coded from a small initial
codebook (see ``Q8_CODEBOOK``). For every (respondent_id, question) cell
the codes and the English translation are decided once, by careful manual
reading of the 17 responses, and stored in ``RESPONDENT_CODES`` below.

There is **no runtime heuristic and no automated translation**. Every line
exported to ``tables/q8_codes.csv`` is auditable cell by cell.

Multilabel is allowed (up to 3 codes per cell); empty lists are valid and
mean the response did not fit any code in the question's codebook (e.g. a
respondent who declared no perceived limitation).
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLES_DIR = PROJECT_ROOT / "tables"

Q8_CODEBOOK: dict[str, list[str]] = {
    "q8_1": [
        "unseen-issue-detection",
        "code-standardization",
        "support-large-prs",
        "cycle-acceleration",
        "team-collaboration-support",
        "best-practice-reinforcement",
        "naming-quality",
    ],
    "q8_2": [
        "context-blindness",
        "false-positives",
        "no-cross-pr-learning",
        "unaware-of-utilities",
        "over-rigidity",
        "business-rules-blindness",
        "architectural-blindness",
    ],
    "q8_3": [
        "business-critical",
        "complex-business-logic",
        "legacy-tribal-knowledge",
        "security-sensitive",
        "architectural-decisions",
    ],
    "q8_4": [
        "repo-wide-context",
        "learning-from-history",
        "severity-tiers",
        "language-domain-config",
        "human-feedback-loop",
    ],
    "q8_5": [
        "would-use-with-double-review",
        "would-not-use",
        "would-use-as-first-pass",
        "conditional-on-improvements",
    ],
}

MAX_CODES_PER_CELL = 3

# (respondent_id, question) -> {"codes": [...], "translation_en": "..."}
RESPONDENT_CODES: dict[tuple[int, str], dict[str, object]] = {
    # ------------------------------------------------------------------ Q8.1
    (1, "q8_1"): {
        "codes": ["unseen-issue-detection"],
        "translation_en": (
            "Some points that may visually go unnoticed by humans are "
            "highlighted by Gandalf, helping reduce problems that could occur."
        ),
    },
    (2, "q8_1"): {
        "codes": ["unseen-issue-detection", "naming-quality", "code-standardization"],
        "translation_en": (
            "Many suggestions about simple things that sometimes go unnoticed "
            "during development, such as variable naming, code repetition, "
            "and error messages."
        ),
    },
    (3, "q8_1"): {
        "codes": ["unseen-issue-detection"],
        "translation_en": (
            "Detecting flaws in validation of pointer-typed fields."
        ),
    },
    (4, "q8_1"): {
        "codes": [],
        "translation_en": "(no answer provided)",
    },
    (5, "q8_1"): {
        "codes": ["cycle-acceleration", "team-collaboration-support"],
        "translation_en": (
            "Fast identification of critical points during review, "
            "facilitating the team's gitflow."
        ),
    },
    (6, "q8_1"): {
        "codes": [
            "team-collaboration-support",
            "code-standardization",
            "best-practice-reinforcement",
        ],
        "translation_en": (
            "Improvement in the team members' own code reviews, improvement "
            "in code quality regarding performance, reduction of DRY "
            "violations."
        ),
    },
    (7, "q8_1"): {
        "codes": ["unseen-issue-detection"],
        "translation_en": "It detects some errors that could go unnoticed.",
    },
    (8, "q8_1"): {
        "codes": ["cycle-acceleration", "team-collaboration-support"],
        "translation_en": (
            "Fast review, improvement suggestions almost always well "
            "described, a debate facilitator among team members."
        ),
    },
    (9, "q8_1"): {
        "codes": ["unseen-issue-detection", "support-large-prs"],
        "translation_en": (
            "Catching small errors that, in PRs with more than 20 files, "
            "would hardly be noticed."
        ),
    },
    (10, "q8_1"): {
        "codes": ["unseen-issue-detection", "best-practice-reinforcement"],
        "translation_en": (
            "Surfaces problems that sometimes go unnoticed, presents code "
            "improvements, and reinforces good practices already used by "
            "the programmer."
        ),
    },
    (11, "q8_1"): {
        "codes": ["team-collaboration-support"],
        "translation_en": (
            "Additional suggestions beyond those the team produces manually."
        ),
    },
    (12, "q8_1"): {
        "codes": ["unseen-issue-detection", "support-large-prs"],
        "translation_en": (
            "The machine never gets tired of reading code, so it doesn't let "
            "small errors and inconsistencies slip through, things that "
            "human analyses miss due to fatigue, especially on large PRs."
        ),
    },
    (13, "q8_1"): {
        "codes": ["naming-quality", "code-standardization"],
        "translation_en": (
            "The main perceived benefits were identifying off-standard "
            "names, suggesting improvements to make them clearer and "
            "aligned with project conventions, and detecting repeated code "
            "snippets, encouraging reuse and cleaner organization."
        ),
    },
    (14, "q8_1"): {
        "codes": ["unseen-issue-detection", "cycle-acceleration"],
        "translation_en": (
            "Agility in identifying explicit cases (forgotten logs, logic "
            "contradictions, etc.)."
        ),
    },
    (15, "q8_1"): {
        "codes": ["unseen-issue-detection", "code-standardization"],
        "translation_en": (
            "Points that went unnoticed by both the developer and the "
            "reviewer; helps keep the code clean and standardized."
        ),
    },
    (16, "q8_1"): {
        "codes": ["unseen-issue-detection"],
        "translation_en": (
            "Identification of errors that might not be caught by peer "
            "code reviewers."
        ),
    },
    (17, "q8_1"): {
        "codes": ["unseen-issue-detection", "cycle-acceleration"],
        "translation_en": (
            "Speed in identifying flaws that sometimes went unnoticed by "
            "human reviewers."
        ),
    },
    # ------------------------------------------------------------------ Q8.2
    (1, "q8_2"): {
        "codes": ["context-blindness", "business-rules-blindness"],
        "translation_en": (
            "Some decisions made based on context and business rules can "
            "be misunderstood by Gandalf."
        ),
    },
    (2, "q8_2"): {
        "codes": ["context-blindness"],
        "translation_en": (
            "It does not know the full application context, only the "
            "modified slice. In human review, the use case, context, and "
            "impact are evaluated more broadly."
        ),
    },
    (3, "q8_2"): {
        "codes": ["unaware-of-utilities"],
        "translation_en": (
            "It doesn't know which methods and functions already exist in "
            "the code so as to recommend their use; it could be more aware "
            "of the utils functions."
        ),
    },
    (4, "q8_2"): {
        "codes": [
            "business-rules-blindness",
            "architectural-blindness",
            "unaware-of-utilities",
        ],
        "translation_en": (
            "It does not know business rules, project architecture, the "
            "task context behind the PR, the project-wide 'utils' "
            "functions, the differences between layers; error handling is "
            "problematic and contextless; misinterpretation of non-null "
            "values across layers; suggestions are often nonsensical; "
            "lefthook + golangci-lint is far more effective than a "
            "contextless AI that frequently makes nonsensical suggestions "
            "and may lead less-experienced developers into mistakes."
        ),
    },
    (5, "q8_2"): {
        "codes": ["context-blindness", "false-positives"],
        "translation_en": (
            "The lack of context sometimes causes the tool to flag false "
            "positives, e.g., the use of keys in configuration files, "
            "which today is an internal pattern."
        ),
    },
    (6, "q8_2"): {
        "codes": [],
        "translation_en": "I find the review fairly complete.",
    },
    (7, "q8_2"): {
        "codes": ["no-cross-pr-learning"],
        "translation_en": (
            "It does not learn from its previous interactions (previous PRs)."
        ),
    },
    (8, "q8_2"): {
        "codes": ["over-rigidity", "context-blindness"],
        "translation_en": (
            "Sometimes unnecessary or overly strict remarks; occasional "
            "lack of context."
        ),
    },
    (9, "q8_2"): {
        "codes": ["no-cross-pr-learning"],
        "translation_en": (
            "It doesn't re-evaluate after you fix what it requested."
        ),
    },
    (10, "q8_2"): {
        "codes": ["false-positives", "context-blindness"],
        "translation_en": (
            "Sometimes it labels something as 'bad' that, in the feature's "
            "context, is actually necessary or not really bad as presented."
        ),
    },
    (11, "q8_2"): {
        "codes": [
            "context-blindness",
            "business-rules-blindness",
            "architectural-blindness",
        ],
        "translation_en": (
            "Lack of context across the whole application/repository; it "
            "doesn't understand project configuration logic and makes "
            "imprecise suggestions due to missing business-rules and "
            "architectural context."
        ),
    },
    (12, "q8_2"): {
        "codes": ["context-blindness", "architectural-blindness"],
        "translation_en": (
            "Lacking a global view of the app and access to implementation "
            "strategies and task documentation, Gandalf tends to make "
            "suggestions that don't make sense."
        ),
    },
    (13, "q8_2"): {
        "codes": ["context-blindness", "business-rules-blindness"],
        "translation_en": (
            "Some observed limitations were the lack of deeper "
            "understanding of the project context and business rules, "
            "which can lead to generic or barely applicable suggestions."
        ),
    },
    (14, "q8_2"): {
        "codes": ["context-blindness"],
        "translation_en": (
            "Context limited to the changed code rather than the whole "
            "code base."
        ),
    },
    (15, "q8_2"): {
        "codes": ["context-blindness", "over-rigidity"],
        "translation_en": (
            "On small fixes -- since the customer service system, despite "
            "being over four years old, has never reached a stable moment "
            "because of constant improvements and new features -- there's "
            "a lot of intertwined code, and on small fixes the tool brings "
            "suggestions that don't stay confined to what was changed but "
            "extend to the file itself."
        ),
    },
    (16, "q8_2"): {
        "codes": ["context-blindness", "false-positives"],
        "translation_en": (
            "Reduced project context, leading to some flagged 'problems' "
            "that aren't necessarily problems in the context of this "
            "specific project/application."
        ),
    },
    (17, "q8_2"): {
        "codes": ["context-blindness"],
        "translation_en": (
            "Context limitation, since it acts directly on the PR's git diff."
        ),
    },
    # ------------------------------------------------------------------ Q8.3
    (1, "q8_3"): {
        "codes": ["complex-business-logic", "business-critical"],
        "translation_en": (
            "Very specific situations involving choosing abstract paths "
            "depending on the context and criticality of the demand."
        ),
    },
    (2, "q8_3"): {
        "codes": ["security-sensitive", "complex-business-logic"],
        "translation_en": (
            "I believe security-focused reviews and situations where I "
            "know I have a more complete picture of the behavior and "
            "impact than it does -- since it only sees the modified lines."
        ),
    },
    (3, "q8_3"): {
        "codes": [],
        "translation_en": (
            "Validations of dev/homologation configuration files where "
            "data isn't that sensitive and it still doesn't approve the PR."
        ),
    },
    (4, "q8_3"): {
        "codes": ["business-critical", "architectural-decisions"],
        "translation_en": "I never trust Gandalf's review.",
    },
    (5, "q8_3"): {
        "codes": ["complex-business-logic"],
        "translation_en": (
            "Extensive and complex demands. For these, the rest of the "
            "pipeline is essential (validation > QA tests > controlled "
            "integration (stage))."
        ),
    },
    (6, "q8_3"): {
        "codes": [],
        "translation_en": "I don't think there is one, ha ha.",
    },
    (7, "q8_3"): {
        "codes": [],
        "translation_en": (
            "In situations that require multiple validations, it ends up "
            "forgetting what it said before and contradicts itself."
        ),
    },
    (8, "q8_3"): {
        "codes": ["legacy-tribal-knowledge", "complex-business-logic"],
        "translation_en": (
            "Code reviews that depend on a broader task context. For "
            "example, modifying parts of the code that communicate with "
            "an old project or with larger structures that aren't ready "
            "yet and it flags them as wrong."
        ),
    },
    (9, "q8_3"): {
        "codes": ["business-critical"],
        "translation_en": (
            "I like using its help more as a backstop; I do the review "
            "normally and check whether I forgot anything by looking at "
            "its response -- I don't yet trust leaving the whole review "
            "on its own in any context."
        ),
    },
    (10, "q8_3"): {
        "codes": [],
        "translation_en": (
            "I don't see a point where it's untrustworthy; it's just good "
            "to always review its suggestions to see if they fit the "
            "context."
        ),
    },
    (11, "q8_3"): {
        "codes": ["architectural-decisions", "complex-business-logic"],
        "translation_en": (
            "Large reviews, with significant architectural changes or "
            "changes to sensitive business rules."
        ),
    },
    (12, "q8_3"): {
        "codes": ["complex-business-logic", "business-critical"],
        "translation_en": (
            "Integration with external APIs lacking clear documentation, "
            "high-complexity projects/tasks, especially in core system "
            "functions."
        ),
    },
    (13, "q8_3"): {
        "codes": [
            "business-critical",
            "security-sensitive",
            "complex-business-logic",
        ],
        "translation_en": (
            "I wouldn't trust Gandalf mainly in critical situations, such "
            "as changes involving sensitive business rules, financial "
            "impact, security (authentication, authorization, encryption), "
            "or customer data."
        ),
    },
    (14, "q8_3"): {
        "codes": ["business-critical"],
        "translation_en": "All situations (features, bugfix, hotfix, etc.).",
    },
    (15, "q8_3"): {
        "codes": [],
        "translation_en": "I haven't yet faced such situations.",
    },
    (16, "q8_3"): {
        "codes": ["complex-business-logic"],
        "translation_en": (
            "When the context is broader than what's implemented in code."
        ),
    },
    (17, "q8_3"): {
        "codes": ["complex-business-logic", "legacy-tribal-knowledge"],
        "translation_en": (
            "On fixes where it considered only the code in the PR, not "
            "the overall context; some pointed suggestions related to "
            "very specific projects, such as scripts."
        ),
    },
    # ------------------------------------------------------------------ Q8.4
    (1, "q8_4"): {
        "codes": ["repo-wide-context"],
        "translation_en": (
            "Understanding the demand's context and identifying trade-offs "
            "to grasp why decisions were taken the way they were."
        ),
    },
    (2, "q8_4"): {
        "codes": ["repo-wide-context"],
        "translation_en": (
            "Giving it access to a whole function and the call "
            "relationships of a complete flow, if possible. Also, less "
            "text and more objectivity."
        ),
    },
    (3, "q8_4"): {
        "codes": ["human-feedback-loop", "learning-from-history"],
        "translation_en": (
            "Have a simpler-to-pronounce name or a different command to "
            "invoke it in pull requests ('/review', '/ask'). I'd remove "
            "the fluff about the character behind the name, since it "
            "makes the recommendations tedious to read; keep it objective "
            "and technical. I'd also like a weekly statistical and "
            "descriptive report on the team's PRs to understand the most "
            "cited problems and better guide the team."
        ),
    },
    (4, "q8_4"): {
        "codes": ["repo-wide-context", "language-domain-config"],
        "translation_en": (
            "Per-project specialization. Gandalf doesn't have enough "
            "context for code review; it needs to 'understand' what is "
            "being analyzed -- seeing the 'git diff' is not enough. It "
            "must 'know' what each layer of the project does, 'know' the "
            "'utils' and 'oops' packages, have basic 'understanding' of "
            "business rules and access to the PR description and the Jira "
            "task to 'understand' what it is analyzing."
        ),
    },
    (5, "q8_4"): {
        "codes": ["language-domain-config"],
        "translation_en": (
            "Make the indications more objective, reducing the "
            "character-style language, since in some cases it becomes "
            "ambiguous about the real intent."
        ),
    },
    (6, "q8_4"): {
        "codes": ["language-domain-config"],
        "translation_en": (
            "I think it 'hallucinates' a bit only on the character; the "
            "texts end up too long when it makes many allusions to the "
            "character's universe."
        ),
    },
    (7, "q8_4"): {
        "codes": ["learning-from-history"],
        "translation_en": (
            "Keep what it did on previous PRs. In situations requiring "
            "multiple validations, it ends up forgetting what it said "
            "before and contradicts itself."
        ),
    },
    (8, "q8_4"): {
        "codes": ["repo-wide-context"],
        "translation_en": (
            "Also capture the intent information of a modification or of "
            "a new project."
        ),
    },
    (9, "q8_4"): {
        "codes": ["human-feedback-loop", "learning-from-history"],
        "translation_en": (
            "Have an interactive flow where, after errors are fixed, it "
            "could re-validate the PR, since on long PRs it ends up "
            "limited in how many errors it can catch; once it validates "
            "the shown errors, doing another pass to validate the fix and "
            "check that nothing else slipped would be ideal."
        ),
    },
    (10, "q8_4"): {
        "codes": ["repo-wide-context"],
        "translation_en": (
            "Even if it only takes the PR context, having a better "
            "understanding of the block where the change was applied "
            "would be interesting."
        ),
    },
    (11, "q8_4"): {
        "codes": ["repo-wide-context", "language-domain-config"],
        "translation_en": (
            "Change its logic to have the whole application context, also "
            "providing it with specific business rules for the company "
            "and projects."
        ),
    },
    (12, "q8_4"): {
        "codes": ["repo-wide-context"],
        "translation_en": "Integration with external documentation.",
    },
    (13, "q8_4"): {
        "codes": ["repo-wide-context", "language-domain-config"],
        "translation_en": (
            "To make Gandalf more useful in industrial contexts, the main "
            "evolution should be in understanding the project's context "
            "and business rules, ensuring more precise suggestions "
            "aligned with the system's reality."
        ),
    },
    (14, "q8_4"): {
        "codes": ["repo-wide-context", "language-domain-config"],
        "translation_en": (
            "In doubtful cases, not be limited to the diff context "
            "generated by the PR but rather the entire code base. Also, "
            "have a stronger basis of conventions for the type of code "
            "being changed (backend, frontend, for example)."
        ),
    },
    (15, "q8_4"): {
        "codes": [],
        "translation_en": (
            "In my view, the way it is today meets what I need."
        ),
    },
    (16, "q8_4"): {
        "codes": ["language-domain-config", "repo-wide-context"],
        "translation_en": (
            "Create an individual instance for each context, trained with "
            "the information of that context."
        ),
    },
    (17, "q8_4"): {
        "codes": [
            "repo-wide-context",
            "learning-from-history",
            "human-feedback-loop",
        ],
        "translation_en": (
            "Wider analysis context and integration of long-term tracking, "
            "with per-developer logs, suggestions and feedback based on "
            "identified flaws in the process, as well as more effective "
            "and specialized technical-debt management."
        ),
    },
    # ------------------------------------------------------------------ Q8.5
    (1, "q8_5"): {
        "codes": ["would-use-with-double-review"],
        "translation_en": (
            "Yes, because it helps identify things that humans may "
            "sometimes miss, without replacing the user. It is a review "
            "facilitator, not a substitute."
        ),
    },
    (2, "q8_5"): {
        "codes": ["would-use-with-double-review"],
        "translation_en": (
            "Yes. As I said before, despite its limitations, many things "
            "that go unnoticed are caught by it, as well as keeping a "
            "linear flow with clean-code standards, which are very "
            "important."
        ),
    },
    (3, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes, because it's good at validating small potential "
            "problems that can occur in typed languages where the "
            "developer trusts that 'it compiled' then it works in "
            "production -- where a null-pointer issue could crash the "
            "application."
        ),
    },
    (4, "q8_5"): {
        "codes": ["would-not-use"],
        "translation_en": (
            "No; currently, Gandalf looks more like a poorly configured "
            "linter than a code review agent."
        ),
    },
    (5, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes, it enables agility in identifying critical errors "
            "before moving on in the delivery pipeline."
        ),
    },
    (6, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": "Yes, I believe there's no negative impact.",
    },
    (7, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": "It helps prevent small errors.",
    },
    (8, "q8_5"): {
        "codes": ["conditional-on-improvements"],
        "translation_en": (
            "Yes, for pointed reviews on smaller structures."
        ),
    },
    (9, "q8_5"): {
        "codes": ["would-use-with-double-review"],
        "translation_en": (
            "Yes, it has great improvement suggestions, and on points "
            "you do automatically out of habit, it makes you rethink "
            "whether it's the best idea, also preventing technical debt "
            "from going unnoticed."
        ),
    },
    (10, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes; initially it doesn't need to be a blocking review "
            "(failing it doesn't block the merge); initially it can be "
            "used to show improvements and possible errors the programmer "
            "let slip."
        ),
    },
    (11, "q8_5"): {
        "codes": ["would-use-with-double-review", "conditional-on-improvements"],
        "translation_en": (
            "Yes, because it's an auxiliary tool to ensure quality of the "
            "products and projects developed, even though Gandalf isn't "
            "yet in a mature/complete stage."
        ),
    },
    (12, "q8_5"): {
        "codes": ["would-use-with-double-review"],
        "translation_en": (
            "Yes, but not without a human reviewer supervising the same "
            "PRs. In my view Gandalf serves to catch errors humans missed, "
            "mostly at the file or at most task level. Large and complex "
            "projects still need humans who understand the rules, "
            "concepts, and decisions."
        ),
    },
    (13, "q8_5"): {
        "codes": ["would-use-with-double-review"],
        "translation_en": (
            "Sort of. Although Gandalf was designed to assist with code "
            "review, in critical projects extra care is needed. It's not "
            "advisable to rely 100% on Gandalf's review; human validation "
            "is essential to ensure quality, security, and adherence to "
            "business rules."
        ),
    },
    (14, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes, because it helps the project development cycle, both "
            "supporting reviewers and the PR author in identifying "
            "patterns/errors that go against the declarations/instructions "
            "provided to the review model."
        ),
    },
    (15, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes, I would use it; it manages to bring up points that "
            "would go unnoticed during review, especially on PRs with a "
            "larger number of files."
        ),
    },
    (16, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes, to avoid simple errors that may go unnoticed by other "
            "people."
        ),
    },
    (17, "q8_5"): {
        "codes": ["would-use-as-first-pass"],
        "translation_en": (
            "Yes, because it greatly helps detect problems that would "
            "not be as easily identified by human reviewers. It also "
            "assists reviewers, contributing positively to the review "
            "process."
        ),
    },
}

#: Post-resolution code assignments. All 85 cells were independently re-coded
#: blind to ``RESPONDENT_CODES`` by two additional coders (see
#: ``scripts/irr_q8.py``); divergences were resolved by 2-of-3
#: majority vote, with divergent cells discussed against the code book
#: definitions (cell-by-cell provenance in ``irr/final_codes.csv``).
#: Cells absent from this mapping keep their ``RESPONDENT_CODES`` entry.
FINAL_CODE_OVERRIDES: dict[tuple[int, str], list[str]] = {
    (1, "q8_2"): ["business-rules-blindness"],
    (10, "q8_2"): ["false-positives"],
    (16, "q8_2"): ["context-blindness"],
    (1, "q8_3"): ["business-critical"],
    (2, "q8_3"): ["security-sensitive"],
    (4, "q8_3"): [],
    (9, "q8_3"): [],
    (12, "q8_3"): ["complex-business-logic"],
    (14, "q8_3"): [],
    (17, "q8_3"): ["complex-business-logic"],
    (11, "q8_1"): [],
    (14, "q8_1"): ["unseen-issue-detection"],
    (3, "q8_4"): ["human-feedback-loop"],
    (6, "q8_4"): [],
    (9, "q8_4"): ["human-feedback-loop"],
    (16, "q8_4"): ["language-domain-config"],
    (1, "q8_5"): ["would-use-as-first-pass", "would-use-with-double-review"],
    (2, "q8_5"): ["would-use-as-first-pass"],
    (9, "q8_5"): ["would-use-as-first-pass"],
    (11, "q8_5"): ["conditional-on-improvements"],
    (17, "q8_5"): ["would-use-as-first-pass", "would-use-with-double-review"],
}


def _validate_codebook() -> None:
    for (rid, q), entry in RESPONDENT_CODES.items():
        codes = entry["codes"]
        if q not in Q8_CODEBOOK:
            raise ValueError(f"Unknown question {q} in RESPONDENT_CODES")
        if not isinstance(codes, list):
            raise ValueError(f"codes for ({rid},{q}) must be a list")
        if len(codes) > MAX_CODES_PER_CELL:
            raise ValueError(
                f"({rid},{q}): exceeds MAX_CODES_PER_CELL={MAX_CODES_PER_CELL}"
            )
        for c in codes:
            if c not in Q8_CODEBOOK[q]:
                raise ValueError(
                    f"({rid},{q}): code {c!r} not in codebook for {q}"
                )
    for (rid, q), codes in FINAL_CODE_OVERRIDES.items():
        if (rid, q) not in RESPONDENT_CODES:
            raise ValueError(f"Override for unknown cell ({rid},{q})")
        if len(codes) > MAX_CODES_PER_CELL:
            raise ValueError(
                f"({rid},{q}): override exceeds "
                f"MAX_CODES_PER_CELL={MAX_CODES_PER_CELL}"
            )
        for c in codes:
            if c not in Q8_CODEBOOK[q]:
                raise ValueError(
                    f"({rid},{q}): override code {c!r} not in codebook for {q}"
                )


#: Internal system names must not circulate in public artifacts; each name is
#: replaced in the raw PT free text by a placeholder from the same controlled
#: vocabulary used for ``system_domain`` in ``load_data.py``. The mapping
#: itself is sensitive (it contains the real names), so it lives in the
#: local-only module ``sensitive_names.py``, which is not distributed in the
#: replication package; without it, no replacement is applied (the raw PT
#: texts are not distributed either, so the public pipeline is unaffected).
try:
    from sensitive_names import SENSITIVE_NAME_REPLACEMENTS
except ImportError:
    SENSITIVE_NAME_REPLACEMENTS: dict[str, str] = {}


def _sanitize_free_text(text: str) -> str:
    out = text
    for name, placeholder in SENSITIVE_NAME_REPLACEMENTS.items():
        out = re.sub(name, placeholder, out, flags=re.IGNORECASE)
    return out


def build_q8_codes(df: pd.DataFrame) -> pd.DataFrame:
    """Combine the raw Q8 free-text answers with the hardcoded codes and
    English translations into a long-format dataframe.

    Output columns:
        respondent_id, question (q8_1..q8_5), original_text_pt,
        codes (list[str]), translation_en.

    Empty-code rows are kept (they document responses that did not match
    any code, e.g. respondents who declared no perceived limitation).
    Missing answers in the raw data are skipped.
    """
    _validate_codebook()
    rows = []
    for q in ["q8_1", "q8_2", "q8_3", "q8_4", "q8_5"]:
        for _, r in df.iterrows():
            rid = int(r["respondent_id"])
            raw = r[q]
            if pd.isna(raw):
                continue
            entry = RESPONDENT_CODES.get((rid, q))
            if entry is None:
                raise ValueError(
                    f"Missing RESPONDENT_CODES entry for ({rid}, {q})"
                )
            codes = FINAL_CODE_OVERRIDES.get((rid, q), entry["codes"])
            rows.append(
                {
                    "respondent_id": rid,
                    "question": q,
                    "original_text_pt": _sanitize_free_text(str(raw)),
                    "codes": list(codes),
                    "translation_en": entry["translation_en"],
                }
            )
    out = pd.DataFrame(rows, columns=[
        "respondent_id", "question", "original_text_pt", "codes", "translation_en",
    ])
    return out


def write_q8_codes_csv(df_q8: pd.DataFrame, path: Path | None = None) -> Path:
    """Write the long-format Q8 codes table to ``tables/q8_codes.csv``.

    The ``codes`` column is serialized as a semicolon-separated string for
    auditability in plain CSV. An empty cell means no code was assigned.
    """
    if path is None:
        path = TABLES_DIR / "q8_codes.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    out = df_q8.copy()
    out["codes"] = out["codes"].apply(lambda lst: ";".join(lst))
    out.to_csv(path, index=False)
    return path


if __name__ == "__main__":
    from load_data import load_responses

    df_q8 = build_q8_codes(load_responses())
    path = write_q8_codes_csv(df_q8)
    print(f"Wrote {len(df_q8)} Q8 rows to {path}")
    print(df_q8.head().to_string(index=False))
