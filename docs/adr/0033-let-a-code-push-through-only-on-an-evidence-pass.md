---
id: ADR-0033
status: Accepted
supersedes: null
superseded_by: null
source_type: inferred
---

# 0033 — Let a Code Push Through Only on an Evidence PASS

## Status

Accepted by the Owner on 2026-12-01. It supersedes no ADR. ADR-0032, Decision 1, stays in force: the secret scan remains the last step of `pre-push`.

## Context & Constraints

Radar activates the evidence tool of ToolTempest ADR-0024, which installs nothing in a consumer. Observations:

- The gate exits 0 when a list is absent. At commit `2ddde94` of this repository, `python3 scripts/evidence.py gate --commit 2ddde9490149a924c428f2451b5bb511f39dd5ff` prints `GATE INERT` and exits 0. The docstring of `scripts/evidence.py` at the pinned ToolTempest commit gives the same result for a list that holds no command.
- The same docstring states that `gate --push-stdin` skips a destination under `refs/tags/`.
- Git runs the same hooks for the data-only `vault` branch (ADR-0025). At `300fe8b`, `git log -1 --format=%H --full-history 300fe8b -- .tooltempest.lock .evidence-checks` prints nothing.
- A green run of the `test` workflow does not show that the tests passed: `git grep -n continue-on-error 2ddde94 -- .github/workflows/test.yml` prints the job setting.

## Decision

1. `pre-push` lets a ref of code through only on a PASS verdict of the evidence gate for the tip of that ref.
2. A missing or empty `.evidence-checks` list is a refusal.
3. A tag is checked by its commit.
4. A ref whose whole history holds neither `.tooltempest.lock` nor `.evidence-checks` is not checked.
5. The list holds the pytest suite.

## Alternatives & Rationale

| Option | Verdict | Why |
|---|---|---|
| Block only on a non-zero exit of the gate | Rejected | `INERT` exits 0, so a push without a list, or with an empty one, would pass. |
| Check every ref, `vault` included | Rejected | `vault` holds data and no list, so every local push of it would be refused. |
| Tell code from data by the ref name | Rejected | Code pushed to a ref named `vault` would pass. |
| Treat a tag as skipped, as `--push-stdin` does | Rejected | The tag publishes a commit that no record covers. |
| Add the dependency audit and the vault lint to the list | Rejected | Their result depends on data outside the tree that a record binds: an advisory service and the `vault` branch. |

## Consequences

- Before a push of a new code tree, `python3 scripts/evidence.py run` must pass in a clean work tree. The push waits for the whole suite, also for a repin or a documentation change.
- A branch of code whose history never held either file passes unchecked.
- The gate reports a changed list (`LIST=changed`) and does not refuse it unless the list is removed or empty. A command replaced by a trivial one passes; a reviewer has to see the change.
- A record shows that a command ran on a tree. It does not show that the command tests a requirement (universal rule RV-12).
- Only the tip of a pushed ref is checked.
- Enforcement is local: `--no-verify`, a removed hook or a clone whose installed hook lacks the step bypasses it, and no workflow runs the gate. Records stay in one clone.
- Installing the changed hook meets BACKLOG B-027: the installer refuses while an older `.pre-lockguard-backup` differs from the installed hook.

## Confirmation & Revisit

At commit `871dc64`, with the core of the pinned ToolTempest commit installed:

- `python3 -m pytest tests/ -q` passed. Its cases `test_e*` (a stub in place of the tool) and `test_v*` (the real tool, `git push` to disposable local repositories) cover Decision 1 to 4. The `test_v*` cases skip where the core is absent, as in CI.
- `python3 scripts/evidence.py gate --commit 871dc64` printed `GATE PASS` in the clone that ran `evidence.py run`.
- With `apply_quarantine_gate` broken in a throwaway commit, the listed command exited 1 and the gate printed `GATE REFUSE`.

A push through the installed hook and a CI run of the new cases: not verified.

Revisit if the verdict lines or exit codes of `evidence.py` change, if the tool refuses `INERT` itself, if code must be published on a ref that Decision 4 leaves unchecked, or if CI starts to run the gate.

## Source

The Owner's task of 2026-12-01 for goal G104, and the Owner's acceptance, in the same Radar session, of the decision stated in Russian with these five points. Claude Code drafted the wording from repository evidence, so `source_type` is `inferred`. No external AI cross-check had been made when this record was written.
