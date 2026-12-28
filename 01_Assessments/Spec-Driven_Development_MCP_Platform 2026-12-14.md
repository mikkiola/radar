---
status: VALIDATED_SHIFT
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: SpecHatch introduces a novel MCP-native coordination protocol—atomic
  spec IDs, lifecycle-managed decision registries, and test-linked drift detection—that
  prevents AI agents from silently reverting deliberate architectural choices, shifting
  agent team governance from code-first to spec-decision-first. The optional Incubator
  enables cross-team lease coordination and regression attribution, addressing a gap
  in multi-agent team orchestration.
evidence_log:
- date: '2026-12-14'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: 193e280f7e8243fb865740da719793341fd3a564
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-14'
  verdict: CANDIDATE
- date: '2026-12-28'
  verdict: VALIDATED_SHIFT
---
# Spec-Driven Development MCP Platform

**Дата:** 2026-12-14
**Репозиторий:** https://github.com/ctasca/spechatch
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README (project description, header section)
  локация: не указана
  цитата: "Stop AI coding agents from drifting off-spec. Git-first Spec-Driven Development CLI, 19-tool MCP server, multi-agent rules/skills sync, and optional FastAPI Incubator for teams."

## What Changes in the Ecosystem
SpecHatch transforms the AI-agent-coding ecosystem by introducing atomic spec governance as a first-class MCP primitive: agents no longer free-roam through ambiguous code but operate within a decision-registry-aware, test-linked spec lifecycle enforced at pre-commit and MCP query time. The Incubator option extends this to cross-team, cross-branch coordination via advisory leases and regression attribution, shifting agent team orchestration from implicit coordination to explicit, versioned spec memory.

## Reasoning
SpecHatch combines three novel structural elements—atomic spec ID + lifecycle-managed decision registry + MCP-native query layer—into a new coordinating protocol for AI agents, achieving high novelty (4/5) through its architectural innovation on spec drift prevention. Maturity is 3/5: the CLI is working (0.77.1 version, 330 tests, 114 verified specs), there is production-feasible FastAPI+DB backend, CI/CD established, but adoption signals remain thin (single repo evidence, no clear enterprise case studies in README), and the optional Incubator component suggests the core single-repo experience is still the main target. State is "Growing" due to recent version progression, active CI, and beta-to-production trajectory visible in the development cadence and documentation investment.

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** YES. The README claims: (1) "Git-first Spec-Driven Development CLI" with Markdown specs — confirmed by root file structure including docs/ and specs/ directories, pyproject.toml defining CLI entrypoint `spechatch = "spechatch.cli:main"`. (2) "19-tool MCP server" — confirmed by pyproject.toml optional dependency `mcp = ["mcp>=2.3.0"]` and README mentions "MCP: 19 tools" badge. (3) "Architectural Decision Registry" with lifecycle management (active/superseded/deprecated) — specs/ directory and .spechatch/ config pattern mentioned in README match root file tree. (4) "FastAPI Incubator server" for teams — pyproject.toml `incubator` extra with "fastapi>=0.165.0", "sqlmodel>=0.0.50", "psycopg", "uvicorn". (5) "Multi-agent rules/skills sync" across Cursor, Claude Code, Copilot, Antigravity — evidenced by .cursor/ and .agents/ directories in root. (6) CI/tests (330 passed, 114 verified specs) — confirmed by GitHub Actions workflow badge and test framework in dev dependencies. All major claims structurally verified.
Подтверждено: Да

**Novelty checklist:** New protocol? YES—atomic monotonic spec ID allocation and decision registry lifecycle (active/superseded/deprecated) + test-linked regression tracking form a new coordination protocol between specs and code enforcement not standard in existing SDD tools. New standard? PARTIAL—the Markdown+YAML frontmatter + Decision Registry structure is novel as a formalized standard for SDD, though not a universally adopted standard. New architectural layer? YES—MCP-native spec server with deterministic ROADMAP sync, clarify/inspect/verify commands, and injected active-decisions-only context creates a new middleware layer between AI agents and Git-first specs (distinct from existing spec tools and agent frameworks separately). New market interaction? YES—atomic cross-branch ID leasing via optional Incubator server + pre-commit drift gates + multi-IDE agent skill/rule sync represents a new way of coordinating AI agent teams around spec drift prevention and decision memory.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, spechatch reaches ≥500 GitHub stars, ≥3 documented enterprise adopters publish case studies on decision-registry impact (fewer rogue refactors by fresh agent sessions), and MCP server appears in ≥2 AI IDE official integrations (Cursor, Claude Code).
**Если ошиблась:** Within 12 months, the project stalls at <100 stars, no enterprise case studies surface, the Incubator remains largely unused (commits taper to <3/month), and MCP adoption stays limited to single-author use.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-28 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-14 - CANDIDATE: первая оценка

## Связи
