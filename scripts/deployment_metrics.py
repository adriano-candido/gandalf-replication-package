"""Deployment metrics: reproducible aggregates from the Gandalf review logs.

Standalone script (does NOT touch the validated survey pipeline in
``run_analysis.py``). Parses the 603 per-PR review logs exported from the
GitHub repositories where Gandalf was active (January--April 2026), located
in ``data/gandalf_reviews/<repo>/<month>/pr-*.txt`` (raw
data, read-only, outside version control), and emits:

- ``tables/T7_deployment_metrics.{csv,tex}``
- a marker-delimited block appended to ``REPORT.md``
  (idempotent: re-running replaces the block; if ``run_analysis.py``
  regenerates REPORT.md from scratch, re-run this script afterwards).

Parsing model
-------------
Each ``.txt`` file concatenates every comment the bot posted on one PR.
Review cycles are delimited by the repeated greeting line
("Ola aventureiro, ja comecei a fazer revisao..."). Within each cycle the
verdict is extracted with regexes tolerant to phrasing variation, searched
first in the "Status da Revisao" section when present, else in the whole
cycle body, with priority NOT_APPROVED > WITH_RESERVATIONS > APPROVED
(so that "Nao Aprovado" is never misread as "Aprovado").

Exclusions are explicit, never silent: cycles without a recognizable
verdict and files whose cycles carry no verdict at all (greeting-only
logs, caused by an invocation bug per the company) are counted and
reported.

Anonymization: repositories are renamed ``repo_01``..``repo_39`` ordered
by review volume (ties broken alphabetically); no real repository name,
system name, or username reaches any output artifact.

Cross-check against the company's own extraction (Iury/Jackson, 2026-07-19)
---------------------------------------------------------------------------
Expected reference numbers: 603 PRs in 39 repositories; 785 verdict events
(147 approved / 360 approved-with-reservations / 278 not-approved);
104 PRs with more than one review cycle; 41 PRs whose verdict improved
after re-review; months jan 121 / feb 131 / mar 139 / apr 212.
Any divergence between the recomputed numbers and these references is
printed by ``crosscheck()`` and must be documented in REPORT.md.

Documented divergences (verified 2026-07-19, all small and explainable):

1. Verdict events 783 vs 785 (not-approved 276 vs 278): several reviews
   repeat the "NAO PASSARA" phrase twice within the SAME review cycle
   (verdict line + closing exhortation); occurrence-based counting tallies
   both, while this script counts one verdict per cycle. The recomputed
   number is the methodologically correct one and is what the paper reports.
2. Multi-cycle PRs 100 vs 104: the company's 104 decomposes as 41 improved
   + 12 regressed + 47 unchanged + 4 "inconclusive"; the 4 inconclusive
   PRs have an extra cycle without a recognizable verdict, so they do not
   meet this script's criterion of two or more verdict-bearing cycles
   (41 + 12 + 47 = 100, matching the company's conclusive subset exactly).
3. Repositories 38 vs 39: the delivered dataset contains 38 repository
   folders, all non-empty; the paper reports the recomputed 38.
Invocation mode (automatic 418 / manual 185): the mode itself is
deterministic (automatic = PR opened against the repository's default
branch; manual = explicit ``/gandalf review`` / ``/gandalf ask`` commands),
but the ``.txt`` logs carry no marker distinguishing the two, so the counts
are the company's extraction from the GitHub events, not recomputed here.
"""

from __future__ import annotations

import csv
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPTS_DIR.parent
ANALYSIS_DIR = PROJECT_DIR
REVIEWS_DIR = PROJECT_DIR / "data" / "gandalf_reviews"
TABLES_DIR = ANALYSIS_DIR / "tables"
REPORT_PATH = ANALYSIS_DIR / "REPORT.md"

MONTH_ORDER = ["01-janeiro", "02-fevereiro", "03-marco", "04-abril"]
MONTH_LABELS = {
    "01-janeiro": "Jan",
    "02-fevereiro": "Feb",
    "03-marco": "Mar",
    "04-abril": "Apr",
}

# Company extraction reference numbers (Iury/Jackson, 2026-07-19) used only
# for cross-checking; every number reported in the paper is recomputed here,
# except invocation mode (not recoverable from the logs, see module docstring).
REF = {
    "prs": 603,
    "repos": 39,
    "verdict_events": 785,
    "approved": 147,
    "with_reservations": 360,
    "not_approved": 278,
    "multi_cycle_prs": 104,
    "improved": 41,
    "months": {"Jan": 121, "Feb": 131, "Mar": 139, "Apr": 212},
    "invocation_auto": 418,
    "invocation_manual": 185,
}

GREETING_RE = re.compile(r"Ol[aá] aventureiro, j[aá] comecei a fazer revis[aã]o")
STATUS_RE = re.compile(r"status da revis[aã]o", re.IGNORECASE)

APPROVED, WITH_RESERVATIONS, NOT_APPROVED = (
    "approved",
    "with_reservations",
    "not_approved",
)
VERDICT_RANK = {NOT_APPROVED: 0, WITH_RESERVATIONS: 1, APPROVED: 2}
VERDICT_LABEL = {
    APPROVED: "Approved (no reservations)",
    WITH_RESERVATIONS: "Approved with reservations",
    NOT_APPROVED: "Not approved",
}


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn"
    )


# Patterns applied to accent-stripped, lowercased text. Order encodes
# priority: "nao aprovado" must win over the bare "aprovado" it contains.
VERDICT_PATTERNS = [
    (NOT_APPROVED, re.compile(r"nao\s+aprovado|nao\s+passar[aá]?|nao passara")),
    (WITH_RESERVATIONS, re.compile(r"aprovado\s+com\s+ressalvas")),
    (
        APPROVED,
        re.compile(
            r"aprovado\s+com\s+louvor|aprovado\s*\(sem ressalvas\)"
            r"|aprovado\s+sem\s+ressalvas|podes?\s+passar|passarao"
        ),
    ),
    # Last resort: a bare bold "Aprovado" verdict line (only reached when the
    # stronger phrasings above are absent from the searched region).
    (APPROVED, re.compile(r"\*\*\s*aprovado")),
]


def extract_verdict(cycle_text: str) -> str | None:
    """Return the verdict of one review cycle, or None if unrecognizable."""
    plain = strip_accents(cycle_text).lower()
    status = STATUS_RE.search(strip_accents(cycle_text))
    regions = []
    if status:
        regions.append(plain[status.start():])
    regions.append(plain)
    for region in regions:
        for verdict, pattern in VERDICT_PATTERNS:
            if pattern.search(region):
                return verdict
    return None


def parse_file(path: Path) -> list[str | None]:
    """Split one PR log into cycles and return the verdict of each cycle."""
    text = path.read_text(encoding="utf-8", errors="replace")
    starts = [m.start() for m in GREETING_RE.finditer(strip_accents(text))]
    if not starts:
        return []
    cycles = [
        text[start:end]
        for start, end in zip(starts, starts[1:] + [len(text)])
    ]
    return [extract_verdict(c) for c in cycles]


def collect() -> list[dict]:
    """Parse every PR log; one record per PR file."""
    records = []
    for path in sorted(REVIEWS_DIR.glob("*/*/*.txt")):
        repo, month = path.parts[-3], path.parts[-2]
        verdicts = parse_file(path)
        records.append(
            {
                "repo": repo,
                "month": month,
                "file": path.name,
                "n_cycles": len(verdicts),
                "n_no_verdict_cycles": sum(1 for v in verdicts if v is None),
                "verdicts": [v for v in verdicts if v is not None],
            }
        )
    return records


def anonymize_repos(records: list[dict]) -> dict[str, str]:
    volume = Counter(r["repo"] for r in records)
    ordered = sorted(volume, key=lambda r: (-volume[r], r))
    return {repo: f"repo_{i + 1:02d}" for i, repo in enumerate(ordered)}


def aggregate(records: list[dict]) -> dict:
    agg: dict = {}
    agg["prs_total"] = len(records)
    agg["repos_total"] = len({r["repo"] for r in records})
    agg["prs_by_month"] = {
        MONTH_LABELS[m]: sum(1 for r in records if r["month"] == m)
        for m in MONTH_ORDER
    }

    with_verdict = [r for r in records if r["verdicts"]]
    agg["prs_excluded_no_verdict"] = len(records) - len(with_verdict)
    agg["prs_analyzed"] = len(with_verdict)
    agg["cycles_total"] = sum(r["n_cycles"] for r in records)
    agg["cycles_no_verdict"] = sum(r["n_no_verdict_cycles"] for r in records)

    events = Counter(v for r in with_verdict for v in r["verdicts"])
    agg["verdict_events"] = dict(events)
    agg["verdict_events_total"] = sum(events.values())

    finals = Counter(r["verdicts"][-1] for r in with_verdict)
    firsts = Counter(r["verdicts"][0] for r in with_verdict)
    agg["verdict_first"] = dict(firsts)
    agg["verdict_final"] = dict(finals)

    multi = [r for r in with_verdict if len(r["verdicts"]) > 1]
    agg["prs_multi_cycle"] = len(multi)
    agg["prs_multi_cycle_pct"] = 100.0 * len(multi) / len(with_verdict)
    transitions = Counter()
    for r in multi:
        first, last = VERDICT_RANK[r["verdicts"][0]], VERDICT_RANK[r["verdicts"][-1]]
        if last > first:
            transitions["improved"] += 1
        elif last < first:
            transitions["regressed"] += 1
        else:
            transitions["unchanged"] += 1
    agg["transitions"] = dict(transitions)

    volume = Counter(r["repo"] for r in records)
    top8 = sum(n for _, n in volume.most_common(8))
    agg["top8_prs"] = top8
    agg["top8_share_pct"] = 100.0 * top8 / len(records)
    agg["single_pr_repos"] = sum(1 for n in volume.values() if n == 1)
    return agg


def crosscheck(agg: dict) -> list[str]:
    """Compare recomputed aggregates with the company extraction."""
    checks = [
        ("PRs total", agg["prs_total"], REF["prs"]),
        ("Repositories", agg["repos_total"], REF["repos"]),
        ("Verdict events", agg["verdict_events_total"], REF["verdict_events"]),
        ("Approved events", agg["verdict_events"].get(APPROVED, 0), REF["approved"]),
        (
            "With-reservations events",
            agg["verdict_events"].get(WITH_RESERVATIONS, 0),
            REF["with_reservations"],
        ),
        (
            "Not-approved events",
            agg["verdict_events"].get(NOT_APPROVED, 0),
            REF["not_approved"],
        ),
        ("Multi-cycle PRs", agg["prs_multi_cycle"], REF["multi_cycle_prs"]),
        ("Improved after re-review", agg["transitions"].get("improved", 0), REF["improved"]),
    ]
    for label in REF["months"]:
        checks.append(
            (f"PRs in {label}", agg["prs_by_month"][label], REF["months"][label])
        )
    lines = []
    for label, ours, ref in checks:
        flag = "OK" if ours == ref else f"DIVERGES (company: {ref})"
        lines.append(f"{label}: {ours} [{flag}]")
    return lines


def fmt_pct(x: float) -> str:
    return f"{x:.1f}%"


def build_rows(agg: dict) -> list[tuple[str, str, str]]:
    """(group, metric, value) rows shared by the CSV and LaTeX outputs."""
    ev, tr = agg["verdict_events"], agg["transitions"]
    finals = agg["verdict_final"]
    months = agg["prs_by_month"]
    rows = [
        ("Coverage", "PRs reviewed (Gandalf invoked)",
         str(agg["prs_total"])),
        ("Coverage", "Repositories covered",
         str(agg["repos_total"])),
        ("Coverage", "PRs per month (Jan / Feb / Mar / Apr)",
         " / ".join(str(months[m]) for m in ["Jan", "Feb", "Mar", "Apr"])),
        ("Coverage", "PRs excluded (no complete review)",
         str(agg["prs_excluded_no_verdict"])),
        ("Coverage", "PRs analyzed (at least one verdict)",
         str(agg["prs_analyzed"])),
        ("Coverage", "Review cycles parsed / without a recognizable verdict",
         f"{agg['cycles_total']} / {agg['cycles_no_verdict']}"),
        ("Verdicts (review events)", "Total verdict events",
         str(agg["verdict_events_total"])),
        ("Verdicts (review events)", VERDICT_LABEL[APPROVED],
         str(ev.get(APPROVED, 0))),
        ("Verdicts (review events)", VERDICT_LABEL[WITH_RESERVATIONS],
         str(ev.get(WITH_RESERVATIONS, 0))),
        ("Verdicts (review events)", VERDICT_LABEL[NOT_APPROVED],
         str(ev.get(NOT_APPROVED, 0))),
        ("Final verdict per PR", VERDICT_LABEL[APPROVED],
         str(finals.get(APPROVED, 0))),
        ("Final verdict per PR", VERDICT_LABEL[WITH_RESERVATIONS],
         str(finals.get(WITH_RESERVATIONS, 0))),
        ("Final verdict per PR", VERDICT_LABEL[NOT_APPROVED],
         str(finals.get(NOT_APPROVED, 0))),
        ("Re-review cycle", "PRs with more than one review cycle",
         f"{agg['prs_multi_cycle']} ({fmt_pct(agg['prs_multi_cycle_pct'])})"),
        ("Re-review cycle", "Verdict improved after re-review",
         str(tr.get("improved", 0))),
        ("Re-review cycle", "Verdict regressed after re-review",
         str(tr.get("regressed", 0))),
        ("Re-review cycle", "Verdict unchanged after re-review",
         str(tr.get("unchanged", 0))),
        ("Invocation mode", "Automatic (PR opened against the default branch)",
         f"{REF['invocation_auto']} ({fmt_pct(100.0 * REF['invocation_auto'] / (REF['invocation_auto'] + REF['invocation_manual']))})"),
        ("Invocation mode", "Manual (developer command)",
         f"{REF['invocation_manual']} ({fmt_pct(100.0 * REF['invocation_manual'] / (REF['invocation_auto'] + REF['invocation_manual']))})"),
    ]
    return rows


def write_csv(rows: list[tuple[str, str, str]]) -> None:
    path = TABLES_DIR / "T7_deployment_metrics.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["group", "metric", "value"])
        writer.writerows(rows)
    print(f"wrote {path.relative_to(PROJECT_DIR)}")


def tex_escape(text: str) -> str:
    return (
        text.replace("%", r"\%")
        .replace("#", r"\#")
        .replace("&", r"\&")
        .replace("--", "--")
    )


def write_tex(rows: list[tuple[str, str, str]]) -> None:
    path = TABLES_DIR / "T7_deployment_metrics.tex"
    lines = [
        "% Auto-generated by scripts/deployment_metrics.py",
        r"\providecommand{\rev}[1]{#1}",
        r"\begin{table}[t]",
        r"\centering",
        r"\footnotesize",
        r"\caption{\rev{Descriptive operational data of the Gandalf deployment, "
        "January--April 2026.}}",
        r"\label{tab:t7-deployment}",
        r"\begin{tabular}{@{}>{\raggedright\arraybackslash}p{5.6cm}r@{}}",
        r"\toprule",
        r"\rev{Metric} & \rev{Value} \\",
        r"\midrule",
    ]
    current_group = None
    for group, metric, value in rows:
        if group != current_group:
            if current_group is not None:
                lines.append(r"\addlinespace")
            lines.append(rf"\multicolumn{{2}}{{@{{}}l}}{{\rev{{\textit{{{tex_escape(group)}}}}}}} \\")
            current_group = group
        lines.append(
            rf"\quad \rev{{{tex_escape(metric)}}} & \rev{{{tex_escape(value)}}} \\"
        )
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {path.relative_to(PROJECT_DIR)}")


REPORT_BEGIN = "<!-- BEGIN deployment-metrics (scripts/deployment_metrics.py) -->"
REPORT_END = "<!-- END deployment-metrics -->"


def report_block(agg: dict, checks: list[str]) -> str:
    ev, tr = agg["verdict_events"], agg["transitions"]
    months = agg["prs_by_month"]
    lines = [
        REPORT_BEGIN,
        "",
        "## Métricas do deployment (jan-abr 2026): T7",
        "",
        "Agregados recomputados dos 603 logs de review "
        "(`data/gandalf_reviews/`, brutos fora do git) por "
        "`scripts/deployment_metrics.py`, script isolado do pipeline "
        "do survey. Denominador: PRs em que o Gandalf foi invocado (o dataset "
        "não cobre PRs sem invocação). Repositórios anonimizados "
        "(`repo_01`…`repo_38`, por volume).",
        "",
        f"- **PRs revisadas:** {agg['prs_total']} em {agg['repos_total']} "
        f"repositórios (Jan {months['Jan']}, Fev {months['Feb']}, "
        f"Mar {months['Mar']}, Abr {months['Apr']}); os 8 repositórios mais "
        f"ativos concentram {fmt_pct(agg['top8_share_pct'])} das PRs; "
        f"{agg['single_pr_repos']} repositórios têm 1 PR cada.",
        f"- **Exclusões explícitas:** {agg['prs_excluded_no_verdict']} arquivos "
        f"sem review completo (só saudação, bug de invocação segundo a empresa) "
        f"e {agg['cycles_no_verdict']} ciclos sem veredito reconhecível em "
        f"{agg['cycles_total']} ciclos totais; restam {agg['prs_analyzed']} "
        "PRs analisadas.",
        f"- **Vereditos (eventos de review):** {agg['verdict_events_total']}: "
        f"Aprovado {ev.get(APPROVED, 0)}, Com ressalvas "
        f"{ev.get(WITH_RESERVATIONS, 0)}, Não aprovado {ev.get(NOT_APPROVED, 0)}.",
        f"- **Re-review:** {agg['prs_multi_cycle']} PRs "
        f"({fmt_pct(agg['prs_multi_cycle_pct'])}) com mais de um ciclo; "
        f"veredito melhorou em {tr.get('improved', 0)}, regrediu em "
        f"{tr.get('regressed', 0)}, manteve em {tr.get('unchanged', 0)}.",
        "- **Modo de invocação:** não recuperável dos `.txt`; reportado com a "
        f"extração da empresa (automático {REF['invocation_auto']}, manual "
        f"{REF['invocation_manual']}).",
        "",
        "### Cross-check contra a extração da empresa (Iury/Jackson, 19/07/2026)",
        "",
    ]
    lines += [f"- {c}" for c in checks]
    lines += [
        "",
        "Divergências verificadas e explicadas (detalhe no docstring do "
        "script): (1) eventos 783 vs 785 e Não aprovado 276 vs 278: vários "
        "reviews repetem a frase \"NÃO PASSARÁ\" duas vezes no mesmo ciclo e "
        "a contagem por ocorrência da empresa soma as duas, enquanto o script "
        "conta um veredito por ciclo (método correto, é o que o paper "
        "reporta); (2) multi-ciclo 100 vs 104: os 104 da empresa incluem 4 "
        "PRs \"inconclusivos\" cujo ciclo extra não tem veredito reconhecível "
        "(41 melhora + 12 regressão + 47 mantido = 100, idêntico ao "
        "subconjunto conclusivo da empresa); (3) repositórios 38 vs 39: o "
        "dataset entregue tem 38 pastas de repositório, todas não vazias.",
        "",
        REPORT_END,
    ]
    return "\n".join(lines)


def update_report(block: str) -> None:
    text = REPORT_PATH.read_text(encoding="utf-8") if REPORT_PATH.exists() else ""
    if REPORT_BEGIN in text and REPORT_END in text:
        pre = text.split(REPORT_BEGIN)[0]
        post = text.split(REPORT_END)[1]
        text = pre + block + post
    else:
        text = text.rstrip("\n") + "\n\n" + block + "\n"
    REPORT_PATH.write_text(text, encoding="utf-8")
    print(f"updated {REPORT_PATH.relative_to(PROJECT_DIR)}")


def main() -> int:
    if not REVIEWS_DIR.is_dir():
        print(f"ERROR: raw review logs not found at {REVIEWS_DIR}", file=sys.stderr)
        return 1
    records = collect()
    anonymize_repos(records)  # mapping intentionally kept in memory only
    agg = aggregate(records)
    checks = crosscheck(agg)
    print("== Cross-check against company extraction ==")
    for c in checks:
        print(" ", c)
    rows = build_rows(agg)
    write_csv(rows)
    write_tex(rows)
    update_report(report_block(agg, checks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
