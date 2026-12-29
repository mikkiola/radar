---
id: ADR-0036
status: Accepted
supersedes: null
superseded_by: null
source_type: inferred
---

# 0036 — The Constitution Names No Model

## Status

Accepted by the Owner on 2026-12-29, in the project thread that moved the Sonnet calls to Sonnet 5.6. It supersedes no ADR.

## Context & Constraints

- The Constitution named a model twice: it required every programmatic Sonnet call to disable thinking, and it restricted a Claude Code session to Sonnet.
- Claude Sonnet 5.6 rejects a request that disables thinking, so the first rule blocked the move that the Owner asked for.

## Decision

1. The Constitution names no model. The Owner chooses the model of a Claude Code session. The session still runs under the Pro subscription login.
2. Request settings that depend on the model live in the pipeline rules under `.claude/rules/`. `src/99_System/model_config.json` stays the one source of model IDs.
3. The model-independent limits on model calls stay in the Constitution.

## Alternatives & Rationale

| Alternative | Verdict | Reason |
|---|---|---|
| Rewrite the Constitution line for the new model | Rejected | The next model change would need a Constitution edit again |
| Delete the request rules | Rejected | The code still needs them |

## Consequences

- No rule of this repository now forbids a Claude Code session on a more expensive model. That spends the subscription limit faster.
- A model change no longer needs a Constitution edit.

## Confirmation & Revisit

- The Constitution contains no model name.

Revisit if a model choice must again bind every session.

## Source

The Owner's words of 2026-12-29 in the project thread, verbatim (Russian): «вообще из конституции убрать модели» and «да убирай из конституции этого не надо». Claude Code drafted the wording.
