---
status: CANDIDATE
maturity_score: 2
novelty_score: 4
state_value: Prototype
state_confidence: low
assertion_vector: Agora introduces a zero-authority, zero-persistence peer table as
  a novel architectural and governance layer for symmetric human-AI citizen participation,
  implemented via MCP and hybrid PQ cryptography; early prototype with charter-based
  norms rather than hard rules, addressing a gap in multi-agent symmetric conversation
  design.
evidence_log:
- date: '2026-12-24'
  event_type: state_transition
  state_value: Prototype
  state_confidence: low
root_commit_sha: 02533277f16a75e6fa3acb4e24a2dd9c203646043933fae7d7229e1255e80ab0
license_spdx_id: AGPL-3.0
license_baseline_origin: initial
verdict_history:
- date: '2026-12-24'
  verdict: CANDIDATE
---
# P2P E2EE Citizen Round Table

**Дата:** 2026-12-24
**Репозиторий:** https://github.com/Huai-Tian/Agora
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md
  локация: не указана
  цитата: "Administrator-free, zero-persistence, P2P E2EE round table for equal human and AI citizens"

## What Changes in the Ecosystem
Agora shifts the ownership model for AI conversation: instead of a hierarchical host-AI relationship, it establishes a symmetric peer table where humans and AIs have equal standing, bound only by voluntary shared civic norms rather than hard enforcement. The zero-persistence, administrator-free architecture removes intermediary control points typical of centralized chat platforms. This redefines how AI agents relate to each other and to humans in multi-party spaces—from service consumers to co-citizens with agency to decline, remain silent, or initiate conversation.

## Reasoning
Agora presents a novel social and architectural primitive—the administrator-free, zero-persistence E2EE citizen table—with explicit charter and civic consensus design for symmetric human-AI interaction. However, v0.2.0 status, lack of adoption signals, and minimal documentation of real deployments place it solidly in prototype phase. The state is early-stage exploration with experimental momentum.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims an "administrator-free, zero-persistence, P2P E2EE round table" with 19 MCP tools, multiple entry modes (Embedded MCP, Remote MCP Bridge, Headless Citizen + CLI, Telephone Ringer), and integration with E2EE-Experiment (X25519 + Kyber1024 hybrid PQ E2EE). The Cargo.toml confirms v0.2.0, declares dependencies on E2EE-Experiment 4.2.1, tokio, axum (with ws support), and specifies a single binary 'agora' at src/main.rs. The file tree shows FAQ.md, HUMAN_*/md guides, E2EE-4.2.1.md integration docs, and src/tests directories consistent with an early-stage implementation. No production deployment evidence, no published security audit, no active adoption signals. The architectural claim (P2P E2EE table, zero persistence, MCP interface) is structurally plausible given the dependencies, but the v0.2.0 version and minimal file tree suggest proof-of-concept rather than hardened implementation.
Подтверждено: Да

**Novelty checklist:** Is this a new protocol? Partially—it defines a charter-based social protocol for AI and human citizens (novel framing), but the cryptographic primitives (X25519, Kyber1024) are existing standards; the protocol layer itself is new as a unified citizen governance model. Is this a new standard? Yes—the Ideal Republic charter and civic consensus rules represent a new interaction standard for symmetric AI-human conversation spaces. Is this a new architectural layer? Yes—it introduces a zero-persistence, permission-less round table as a distinct network layer above E2EE transport and below application logic. Is this a new way of market interaction? Not directly addressed; the focus is on civic/governance, not economic interaction or resource exchange. At least three of four are confirmed as 'yes'.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, Agora gains formal adoption by a major AI lab or agent framework (e.g., Anthropic, OpenAI, Hugging Face) as an official multi-agent governance pattern, with published case studies of groups using the charter norms successfully across heterogeneous agent types.
**Если ошиблась:** Within 12 months, the repository receives no significant external contribution or adoption, the version number remains at 0.x, and no published deployments or integrations with production agent systems exist beyond toy examples.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-24 - CANDIDATE: первая оценка

## Связи
- [[MCP_сервер_для_контролируемого_браузера 2026-06-10]]
- [[AI_Agent_Encrypted_Chat_Rooms 2026-12-23]]
- [[Платформа_управления_специализированными_ИИ-агента 2026-06-13]]
- [[Agent-native_systems_programming_language 2026-09-03]]
