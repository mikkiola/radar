---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Prototype
state_confidence: low
assertion_vector: Andon proposes a novel multi-agent orchestration layer where specialized
  AI roles (Chief Engineer, Chief of Staff, Worker, Reviewer) coordinate through kanban
  and decision gates to automate software development while maintaining owner oversight
  via tiered merge authority and selective escalation, addressing the gap between
  autonomous agents and necessary human governance.
evidence_log:
- date: '2026-12-02'
  event_type: state_transition
  state_value: Prototype
  state_confidence: low
root_commit_sha: a52c3768cc86720108875a8e3da4e9ce6260e30b
license_spdx_id: Apache-2.0
license_baseline_origin: initial
verdict_history:
- date: '2026-12-02'
  verdict: CANDIDATE
- date: '2026-12-16'
  verdict: VALIDATED_SHIFT
---
# AI-Driven Kanban Factory System

**Дата:** 2026-12-02
**Репозиторий:** https://github.com/mitaku/andon
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md
  локация: не указана
  цитата: "Andon — a one-person software factory. AI coding agents take issues from a kanban through implementation, review and merge. The owner is called only for the decisions that only they can make."

## What Changes in the Ecosystem
Andon introduces a novel orchestration layer that changes how individual developers coordinate with multiple AI agents during software development. It shifts the ecosystem away from direct agent-to-human interaction toward a role-based factory model where agents have specialized responsibilities and decisions are delegated based on risk tier. The system reframes human involvement from continuous code review to exception handling—the owner is called only for decisions machines cannot make, fundamentally altering the developer-AI relationship in the coding workflow.

## Reasoning
Andon presents a genuinely novel architectural pattern for AI-agent coordination in software development (new protocol + new architectural layer), combining role specialization, risk-based gating, and selective human oversight. However, it is explicitly labeled as a personal project in early stages (v0.0.x), with the author noting instability, no support, and no compatibility guarantees. The code structure supports the claims, but adoption signals and production hardening are absent, placing it at prototype maturity with experimental momentum.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims that Andon implements a complete workflow management system with five agent roles (owner, Chief Engineer, Chief of Staff, Worker, independent reviewer), a kanban-driven issue management system, a "gate" decision system, and a dispatcher for automated merges. The manifest confirms Go modules and Docker dependencies (from .dockerignore detection), and the file tree shows cmd/, internal/, model/, process/, schema/, and image/ directories which are consistent with implementing a command-line tool and Docker-based cell infrastructure. The README's core claim of "issues from kanban through implementation, review and merge" is structurally supported by the presence of kanban command references, internal processing logic, and schema definitions. The architectural claim of a "selective dark factory" with role delegation and conditional merge automation aligns with the presence of gate logic and dispatcher components implied by directory structure.
Подтверждено: Да

**Novelty checklist:** Is this a new protocol? Partially yes—it defines a novel coordination protocol between AI agents and a human owner for software development (the andon light signaling, tier-based merge gates, delegation rules). Is this a new standard? No—it uses existing tools (Claude, Codex, git, Docker) without proposing a new interoperability standard. Is this a new architectural layer? Yes—it introduces a novel orchestration layer that sits between coding agents and version control, managing roles, decision gates, and human-in-the-loop validation in a way that did not exist before as an integrated system. Is this a new way of market interaction? Yes—it fundamentally changes how a solo developer interacts with AI agents by delegating most decisions but retaining final control over irreversible operations and strategic choices, reducing owner cognitive load while maintaining governance.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, Andon demonstrates working end-to-end automation of at least one real project through the full pipeline (issue→worker→review→gate→merge) with documented evidence of merges completed without owner intervention except for tier C decisions, confirming the orchestration architecture functions as designed.
**Если ошиблась:** Within 12 months, the project is archived or reaches v0.1.x without evidence of real-world usage beyond the author's private work, or critical architectural components (gate logic, dispatcher, role delegation) prove unimplementable with current LLM capabilities, disproving the viability of the selective dark factory model.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-16 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-02 - CANDIDATE: первая оценка

## Связи
- [[Агент-оркестратор_для_автоматизации_разработки 2026-06-12]]
- [[Фабрика_исследовательских_мультиагентных_систем 2026-06-18]]
- [[Верификационный_шлюз_для_агентских_действий_Claude 2026-06-14]]
- [[Governable_Pipeline_для_AI-кодирования 2026-06-23]]
- [[Org_OS_with_Agent_Sandbox 2026-08-27]]
