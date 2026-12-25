---
status: VALIDATED_SHIFT
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: AEL is a novel, machine-checked architectural governance layer that
  binds design decisions, component boundaries, and behavioral invariants to source
  code through KCL overlays, enabling agents to work from executable specifications
  and preventing architectural drift via AST-level verification.
evidence_log:
- date: '2026-12-11'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: c230c4346063c68baf0f4cee3f8fd1d8e255ac48
license_spdx_id: Apache-2.0
license_baseline_origin: initial
verdict_history:
- date: '2026-12-11'
  verdict: CANDIDATE
- date: '2026-12-25'
  verdict: VALIDATED_SHIFT
---
# Agentic Engineering Language specification

**Дата:** 2026-12-11
**Репозиторий:** https://github.com/0xff-ai/ael
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md
  локация: не указана
  цитата: "AEL is an open, machine-checked representation of a repository's intent, architecture, behavior, and reasoning that binds coding agents, so people and agents can work on fast-moving codebases with clarity and rigor."

## What Changes in the Ecosystem
AEL introduces a machine-enforced specification layer (`.ael/`) that sits between intent/architecture decisions and source code, allowing agents and developers to work from a single, drifting-checked contract. This shifts codebase governance from prose documentation (which drifts) to executable, AST-bound rules that fail the build when violated. It also enables a new agent workflow: agents fetch architectural rules per-file before editing, then verify their changes against boundaries and design decisions.

## Reasoning
AEL is a novel architectural layer that binds design intent, architecture, and behavior declarations directly to source code through machine-checked specifications. It moves beyond documentation by embedding enforceable boundaries and decision rationale in the codebase itself. The project shows active development (recent commits, live workbench examples, agent skill integration) and is being tested on real projects (SQLite, Redis, Tokio, Preact), placing it at a working adoption stage with clear production ambitions but not yet widespread adoption.

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** YES. The README claims a "machine-checked representation of a repository's intent, architecture, behavior, and reasoning" with specific capabilities: boundary enforcement, drift checking via AST (zero LLM), agent skill integration, and workbench visualization. The Cargo.toml manifest confirms the architecture with dedicated crates: ael-model (data model), ael-ast (syntax), ael-kcl (KCL overlay), ael-engine (checking logic), ael-cli (interface), ael-wasm (browser workbench), ael-testkit (verification). File tree shows `.ael/` examples with live workbench implementations for SQLite, Redis, Tokio, Preact. The npm package, ui/ directory, and skills/ directory confirm agent integration. All structural claims are supported.
Подтверждено: Да

**Novelty checklist:** New protocol: NO (uses KCL, an existing configuration language). New standard: PARTIALLY YES (proposes a binding standard for code intent/architecture specs across repositories). New architectural layer: YES (introduces a machine-checkable declarative layer between intent/decision/component declarations and source code, bound via globs and AST anchors—this is a new abstraction tier for codebase governance). New market interaction: YES (creates a new interaction pattern where coding agents can read/write machine-checked architectural contracts before editing files, enabling specification-first agent workflows).
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, AEL specs appear in public .ael/ directories on major repositories (beyond the four curated examples), CI/CD pipelines include `ael check` as a mandatory gate, and issue trackers reference violated AEL boundaries as root cause for architectural debt.
**Если ошиблась:** Within 12 months, the main AEL repository shows no new external adopters beyond the four seeded examples, `ael check` integration remains optional/experimental in real codebases, or the KCL overlay approach is replaced by a different schema due to UX or maintenance friction.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-25 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-11 - CANDIDATE: первая оценка

## Связи
- [[Верификационный_шлюз_для_агентских_действий_Claude 2026-06-14]]
- [[Governable_Pipeline_для_AI-кодирования 2026-06-23]]
- [[Платформа_инженерии_агентов 2026-06-10]]
