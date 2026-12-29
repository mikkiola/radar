---
paths:
  - "src/**"
  - "tests/**"
---

# Pipeline implementation and tests

Read the root [SPEC](../../SPEC.md) and the relevant accepted decisions before
changing classification, lifecycle, vault writes or publication semantics.
Use the existing tests' synthetic paths and network/model doubles; inspect the
chosen fixture before execution rather than assuming every test is isolated.
Never use the live vault branch/worktree as a temporary test directory.
A fixture proves the tested code path, not model judgment or a live channel post.
Do not invoke production scripts or fetch external sources to validate prose.

## Model calls

`src/99_System/model_config.json` names the models. Thinking settings depend on
the model: a Haiku call turns thinking off, by the `thinking` parameter or by
forcing a tool call, and a Sonnet call leaves `thinking`
unset and sets `output_config` effort, with room in `max_tokens` for thinking.
Read a reply by block type, never by position. Do not publish a post from a
reply that did not end with `end_turn`.
