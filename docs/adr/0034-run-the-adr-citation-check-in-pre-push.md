---
id: ADR-0034
status: Accepted
supersedes: null
superseded_by: null
source_type: inferred
---

# 0034 — Run the ADR Citation Check From ToolTempest in the pre-push Hook

## Status

Accepted by the Owner on 2026-12-22, in the Radar session that repinned this repository to ToolTempest `0e96660`. It supersedes no ADR. ADR-0032, Decision 1, stays in force: the secret scan remains the last step of `pre-push`. ADR-0033 stays in force: the evidence gate keeps its place before the scan.

## Context & Constraints

- Universal rule DR-11 forbids citing an ADR by number in `docs/ARCHITECTURE.md`, `docs/ROADMAP.md` and `docs/CONSTITUTION.md`; `docs/BACKLOG.md` may cite. At `8da56a3`, `git grep -n -E 'ADR-[0-9]+' 8da56a3 -- docs/ARCHITECTURE.md docs/ROADMAP.md docs/CONSTITUTION.md` finds nothing, so no document breaks the rule now.
- Nothing in this repository enforces the rule. `docs/BACKLOG.md` says Radar has no local ADR-citation `pre-push` gate.
- ToolTempest ADR-0026 delivers the check as the core script `scripts/check-adr-citation.sh`, with its test, to every repository that pins `0e96660` or later. The script reads the three documents from the tip of each pushed ref, never from the work tree. It exits 0 with no citation or nothing to check, 1 with a citation, 2 when it cannot decide.
- At `0e96660`, the pin installs the script but nothing here calls it: the installed `scripts/hooks/pre-push` has no step for it.
- Git runs the same hooks for the data-only `vault` branch (ADR-0025). At `c4340f8`, `bash scripts/check-adr-citation.sh` on the input `refs/heads/vault <sha> refs/heads/vault 0…0` prints `OK` and exits 0, so a tip without the documents passes.

## Decision

1. `pre-push` runs `scripts/check-adr-citation.sh` over the captured ref updates, after the DocOps checker and before the evidence gate.
2. Zero bytes on stdin is N/A and needs no script. A non-empty input needs the script: a missing script, or any non-zero exit, blocks the push.
3. The script is looked up in the pushed worktree first, then in the main worktree, as the DocOps checker is.
4. Radar keeps no copy of the script or of its test. A change to the rule or to the pattern belongs in ToolTempest.

## Alternatives & Rationale

| Option | Verdict | Why |
|---|---|---|
| Leave the check out, because no document cites an ADR now | Rejected | The rule has no other guard here, and the next citation would reach `main` unseen. |
| Keep a local copy, as Brain and article-pipeline did before | Rejected | ToolTempest ADR-0026 exists to end the copies; a local copy would drift. |
| Call the script from the commit hook | Rejected | The rule concerns what is published. A local draft must not block a commit. |
| Run the check after the evidence gate | Rejected | The gate runs the whole suite, which is slow. The cheaper check goes first. |

## Consequences

- A push whose tip cites an ADR number in one of the three documents is blocked, with the file, line and text in the message.
- A push that updates nothing, or only deletes, stays N/A.
- A clone must run `bash bootstrap.sh` (or the installer) after this change: the installed hook is a copy, and an older copy has no such step.
- A repository without the installed script blocks every push that updates a ref. The message names the materialize command.
- Enforcement is local: `--no-verify`, a removed hook or a clone with the older hook bypasses it, and no workflow runs the script.
- Only the tip of a pushed ref is checked: a citation in an earlier commit of the push does not block.

## Confirmation & Revisit

With the core of ToolTempest `0e96660` installed:

- `python3 -m pytest tests/ -q` passes. The cases `test_a1` to `test_a8` use a stub in place of the script and pin the arguments, the input, the exit codes and the order; `test_a9` to `test_a11` run the installed script through `git push` to a disposable repository and show a citing tip blocked, a citation in `docs/BACKLOG.md` allowed and an earlier citation fixed in the tip allowed. They skip where the core is absent, as in CI.
- Without the new step in the hook, the cases `test_a1` to `test_a6` and `test_a8` to `test_a11` fail.

A push through the installed hook of this clone and a CI run of the new cases: not verified.

Revisit if ToolTempest changes the exit codes or the input of the script, if DR-11 changes, or if a workflow starts to run the check.

## Source

The Owner's decision of 2026-12-22 to repin Radar and, with the architect's reasoning that the pin installs the script and nothing else, to wire the check into `pre-push` in a separate commit. Claude Code drafted the wording from repository evidence, so `source_type` is `inferred`. No external AI cross-check had been made when this record was written.
