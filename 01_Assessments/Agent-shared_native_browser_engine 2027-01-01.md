---
status: CANDIDATE
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: A from-scratch browser written in Blood lets AI agents attach to
  the user's live tab under per-tab consent, with hidden agent tabs and isolated cookies.
  The core value is agent-human shared browsing rather than isolated headless automation.
evidence_log:
- date: '2027-01-01'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: 9b6c2c631e6ee8c36ea897589b30b30f4937bc2e
license_spdx_id: GPL-3.0
license_baseline_origin: initial
verdict_history:
- date: '2027-01-01'
  verdict: CANDIDATE
---
# Agent-shared native browser engine

**Дата:** 2027-01-01
**Репозиторий:** https://github.com/G-man3207/Hemoglobin
**Уверенность:** в карантине
**Модель:** claude-haiku-5-5
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "A web browser built from scratch in Blood, native to both humans and AI agents. No Chromium, WebKit or Gecko. Linux first."

## What Changes in the Ecosystem
A from-scratch browser engine is offered as a shared workspace between a human user and an AI agent through MCP, with per-tab consent, hidden agent tabs, and a separate cookie jar. This shifts agent browsing from spawning isolated headless browsers toward attaching agents to the user's live session with scoped permission.

## Reasoning
The README describes a browser built from scratch with an MCP-based agent-sharing model, and the file tree contains matching subsystem directories, so the concept is structurally supported. Maturity is moderate because the README itself says "It is young" and the security is unaudited, while novelty is high-moderate because a from-scratch engine with consent-scoped agent tab sharing is a notable variation on existing MCP browser tooling.

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** Partially confirmed. The root contains main.blood, package.blood, workspace.blood, stack.c, and directories such as engine/, net/, ui/, window/, browser/, agent/, driver/, processes/, sound/, and bench/, which are consistent with a from-scratch browser engine, a network layer, a window layer, and an agent component. The file tree supports the existence of these subsystems but does not show that they work or that the MCP integration is functional. No manifest was provided, so the 42 MB size, the glibc-only linkage, and the benchmark numbers cannot be verified from the provided material. The agent-sharing claim (hemo mcp, tab sharing) has a plausible directory basis in agent/ and driver/, but it is not verified by code.
Подтверждено: Да

**Novelty checklist:** New protocol: no, it uses MCP, an existing protocol. New standard: no. New architectural layer: partially yes, in the sense that a browser is built as a shared, agent-accessible runtime where the agent attaches to the user's live tab with consent scoping, which is a structural variation rather than a new layer in the ecosystem. New way of market interaction: no.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, independent users publish MCP-based integrations or third-party agent frameworks that attach to a running Hemoglobin window, and the project reaches a tagged 1.0 release with a published security audit.
**Если ошиблась:** Within 12 months the repository shows no new releases, the install script or the Windows and macOS builds break, and the agent-sharing feature is removed or stays marked experimental with no external adopters.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. -->

## История оценок
- 2027-01-01 - CANDIDATE: первая оценка

## Связи
- [[Агентный_bridge_для_локального_управления_Claude_s 2026-06-15]]
- [[Унифицированный_локальный_шлюз_для_MCP_серверов 2026-06-29]]
- [[Адаптивный_агент_с_протоколом_MCP 2026-06-10]]
- [[Локальный_аудит_безопасности_MCP-серверов 2026-06-15]]
- [[Self-hosted_платформа_персональных_ИИ-агентов 2026-06-13]]
