---
id: ADR-0035
status: Accepted
supersedes: null
superseded_by: null
source_type: inferred
---

# 0035 — Stop the Scheduled Re-Assessment of Old Assessments

## Status

Accepted by the Owner on 2026-12-25, in the project thread that reviewed the token-spend finding of [B-024]. It supersedes no ADR.

## Context & Constraints

- The old Radar earns no revenue and runs without development. The Owner recorded this on 2026-12-25 in `CURRENT_MISSION.md`.
- `src/update_assessments.py` made one model call per assessment file that was at least 30 days old, on every daily run. Nothing removed a file from selection once it qualified ([B-024]).
- The Owner read the `daily-run` logs of 2026-12-24 and 2026-12-25: 141 to 145 of 148 replies per run failed to parse, and 3 and 7 re-checks were written. The session that made this decision did not re-read those logs.
- The prompt of the re-check holds the assessment body, its age and the owner opinion. `grep -n "requests\.\|ghapi\|GH_READ" src/update_assessments.py` prints only the model call, so the step fetches no fresh project data before it re-assesses.
- A different check already exists: `src/recheck_lifecycle.py` reads repository facts from GitHub and runs monthly (`.github/workflows/monthly-lifecycle.yml`).

## Decision

1. The daily run does not run `src/update_assessments.py`. No workflow runs it.
2. The script, its tests and the stored assessments stay. A manual run stays possible.
3. The step is disabled, not redesigned. The redesign items [B-024] and [B-026] stay open and are not selected.
4. Collection and analysis, promotion, publication, the weekly patterns run and the monthly lifecycle recheck keep running.

## Alternatives & Rationale

| Option | Verdict | Why |
|---|---|---|
| Fix the reply parser and keep the daily run | Rejected | A parsed reply still carries no fresh evidence. The Owner scoped development out of the old Radar. |
| Redesign the re-check to fetch fresh data | Rejected | It is development ([B-024] needs its own `/spec`). The Owner did not select it. |
| Replace it with `recheck_lifecycle.py` in the daily run | Rejected | It does not replace a semantic re-assessment, and wiring it is a change the Owner did not ask for. |
| Freeze the whole Radar | Rejected | The collection, publication and lifecycle work still produces output at low cost; the Owner may freeze it later. |

## Consequences

- The model spend of the re-check stops from the next daily run on `main`.
- The owner-opinion block (`## Мнение Ольги`) in an assessment file is read only by `src/update_assessments.py`. `grep -rn "read_owner_opinion" src/` prints its definition and one call in that script. At the commit that recorded this decision it also printed an uncalled definition in `src/analyze.py`, which a later commit removed. Opinions written there are processed by nothing now.
- An old `VALIDATED_SHIFT` assessment keeps its status longer, and `src/patterns.py` and `src/telegram_post.py` read that status. Only `recheck_lifecycle.py` can change it now.
- The race of [B-009] between this script and `recheck_lifecycle.py` cannot occur in a scheduled run. It remains open for a manual run.
- A reply-parsing loss that coexists with a green run status is a finding about the result, not the run. It is material for a future analysis of such cases.

## Confirmation & Revisit

- `grep -rn update_assessments .github/` prints nothing on the commit that records this decision.
- `python3 -m pytest tests/ -q` passes with the script and its tests in place.
- A live `daily-run` after the change: not verified.

Revisit if the Owner selects a re-assessment design that fetches fresh evidence, or if the Owner freezes the Radar.

## Source

The Owner's decision of 2026-12-25 in the project thread, after the architect's review of the `daily-run` logs. Claude Code drafted the wording from repository evidence, so `source_type` is `inferred`. No external AI cross-check had been made when this record was written.
