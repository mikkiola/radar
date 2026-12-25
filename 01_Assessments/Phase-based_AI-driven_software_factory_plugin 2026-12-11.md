---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: Factonio is an emerging phase-locked software factory for AI-assisted
  development that layers mechanical verification and cross-vendor isolation onto
  Hermes Agent, introducing structural novelty to agent-driven code generation workflows
  but lacking widespread production adoption evidence.
evidence_log:
- date: '2026-12-11'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: e52df63b54319f2fef88ab53e770ccfe32e8b628
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-11'
  verdict: CANDIDATE
- date: '2026-12-25'
  verdict: VALIDATED_SHIFT
---
# Phase-based AI-driven software factory plugin

**Дата:** 2026-12-11
**Репозиторий:** https://github.com/omnim-ai/factonio
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "Pure-Hermes, phase-based software factory plugin for any GitHub, GitLab or local Git repository. Define, optional UI Design, parallel git-Worktree Build, and mutually isolated Code Check + Behavior Check Verify — using only Hermes Agent, `git`, and your forge's CLI"

## What Changes in the Ecosystem
Factonio introduces a structured orchestration layer for AI-driven code generation, adding mechanical (zero-LLM) verification gates before AI decisions and isolated verification phases with cross-vendor model isolation (Build vs. Verify use different vendors). This changes how AI agents interact with git workflows: instead of direct LLM→code, it enforces spec/acceptance contracts, isolated checks, and exact-HEAD merge gates, shifting the ecosystem toward higher-assurance AI development practices.

## Reasoning
Factonio is a nascent but well-architected plugin that introduces meaningful novelty—specifically, the Information Barrier and mechanical gating patterns in AI-assisted software delivery—but shows early adoption signals and incomplete real-world production evidence. The project has CI infrastructure and a detailed specification, but no visible public user base or production deployments yet, placing it at early maturity with strong growth trajectory.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims a "phase-based software factory" using Hermes Agent with four distinct phases (Define, Design, Build, Verify) operating on git worktrees with mechanical verification and information barriers. The manifest shows pyproject.toml (Python backend), package.json (JavaScript/TypeScript desktop UI), presence of src/, skills/, tests/, desktop/, tools/ directories, and plugin.yaml indicating plugin architecture. The file tree structure aligns with README's claims: desktop/plugin.js for the UI, stack support scripts, and build/verification tooling. CI workflows (hermes-upstream.yml, ci.yml) confirm active integration. The architectural pattern "Workflow" is detected, consistent with the pipeline description. The declared stack support matrix for Python, JS/TS, Go, Rust with specific tools (ruff, pytest, oxlint, vitest, etc.) is reflected in tsconfig.json, .oxlintrc.json, and devDependencies listing these exact tools.
Подтверждено: Да

**Novelty checklist:** New protocol? No - uses existing git, GitHub/GitLab CLI, Hermes Agent, and standard CI/CD concepts. New standard? No - applies existing standards (SARIF, JUnit, LCOV, OTEL). New architectural layer? Yes - the "Information Barrier" concept separating Code Check and Behavior Check in parallel, combined with mechanical verification gating before LLM verification, and the headless worker profile abstraction in Hermes is a new orchestration layer for AI-assisted software delivery. New way of market interaction? Partially - the plugin model for Hermes ecosystem and the phase-locked system (locked head_sha gate) represent a structured market of AI-driven tasks, though not entirely novel to the agent ecosystem.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, Factonio gains adoption by 3+ public open-source projects or companies, with reported completed feature PRs merged through the full factory pipeline, evidenced by published case studies, GitHub stars &gt;500, or activity in dependent plugin lists.
**Если ошиблась:** Within 12 months, the project is archived or unmaintained (no commits for 6+ months), or the Hermes Agent ecosystem it depends on becomes deprecated/abandoned, rendering the plugin non-functional.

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
- [[Агент-оркестратор_для_автоматизации_разработки 2026-06-12]]
