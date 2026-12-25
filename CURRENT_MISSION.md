# Current Mission

## GOAL
ID: G041, G005
Title: Detect technology shifts; result observability
Source: ../SYSTEM_GOALS.md
Goals commit: f1c91037291c0eb8514017e74a00d5c59de1644d
Reference: docs/PROJECT.md

## NOW
Operation without development (Owner decision, 2026-12-25). The scheduled
workflows keep running while they work: collection and analysis, vault commit,
promotion, publication, weekly patterns, monthly lifecycle. This Radar earns
nothing and was an MVP. The Owner may freeze it if its resources are needed
elsewhere. A new Radar for demand and supply search is intent only: it has no
goal document, and no work on it happens in this repository. No new mission or
goal is selected.

## CURRENT STEP
Keep the scheduled workflows running. The [B-025] workstream (usage/token
logging at the 7 Anthropic API call sites) is paused, not deleted, because it is
development. The daily run no longer re-checks old assessments:
`src/update_assessments.py` is not invoked by any workflow
(`grep -rn update_assessments .github/` prints nothing; see `docs/BACKLOG.md`
[B-024]).

## DONE WHEN
Not applicable: operation has no end state. The Owner switches the workstream
(MC-5).

## IN SCOPE
- Keeping the existing scheduled workflows running
- Fixing a failure that stops one of them from running
- The pre-push secret scan, authorized by the Owner on 2026-11-18

## OUT OF SCOPE
- All development, [B-025] included
- Redesigning the re-check of old assessments ([B-024]/[B-026])
- Adding a Scorecard lookup, changing the filters, changing the reply parser
- The new Radar (demand and supply search)
- Any other backlog item, contributor governance, or Product & Business
  Roadmap (O1-O14) work

## BLOCKERS
- None known.
- Ambiguity, recorded rather than resolved: `docs/ROADMAP.md`'s Current pointer
  still names [B-001]/[B-004] as the current P1 pool. It predates the
  2026-09-23 cost investigation; [B-001] is already closed and [B-004] is
  blocked. This card is the current target and the pointer MAY lag behind it.

## STATUS
ACTIVE

## SCOPE RULE
Discovered issues, ideas, opportunities, cleanup, refactors, and future work do not
become part of the current mission unless they are required by DONE WHEN or
explicitly added to IN SCOPE. Otherwise record them in the appropriate
backlog/state mechanism and continue the current mission.
