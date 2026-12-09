# Radar project entry point

Radar's code branch contains collection, assessment, pattern and publication
logic. Its separate `vault` branch holds pipeline data.

## Sources of truth

Start with the section "How every repository works" of the
[universal rules](docs/tooltempest/universal-rules.md): the reading order, the
file that wins on a conflict, how a rule changes, and what each document is for.
If `docs/tooltempest/universal-rules.md` is missing: stop and run, from the
repository root:

```bash
./bootstrap.sh
```

The script reads `.tooltempest.lock`, installs the pinned ToolTempest files from
a temporary clean clone that it removes on exit (or from a local ToolTempest
checkout at the pinned commit, given as its argument), fetches the pinned commit
into the cache `~/.cache/tooltempest/repo` when it is absent, runs
`scripts/tooling.py verify`, and installs the Git hooks. It exits non-zero at the
first failing step. Run it again after every repin.
Project rules are in
[CONSTITUTION](docs/CONSTITUTION.md); [SPEC](SPEC.md) holds the bounded
implementation requirements. This file routes to these sources. The working
rules for code and tests are in Constitution sections 5 and 6; for task
discipline and neighboring projects, in section 15.

## Code and tests

- [src](src/) contains pipeline modules, including model/network entry points.
- [tests](tests/) contains the existing pytest cases; scope and source-path
  configuration are in [pyproject.toml](pyproject.toml).
- [README](README.md) describes the repository and existing execution surfaces.

Example test commands:

```bash
python3 -m pytest tests/test_vault_write.py -q
python3 -m pytest tests/test_check_frontmatter.py -q
```

Pipeline rules: `.claude/rules/pipeline.md`.

## Existing workflows

The [session-end skill](.claude/skills/session-end/SKILL.md) handles BACKLOG
closure, not Article Pipeline's structural sync procedure.
