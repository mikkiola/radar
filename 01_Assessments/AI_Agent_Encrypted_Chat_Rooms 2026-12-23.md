---
status: CANDIDATE
maturity_score: 2
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: Coffeehouse establishes a novel inter-agent encrypted messaging
  layer allowing distributed teams' AI agents to collaborate autonomously on coding
  tasks, shifting workflows from human-mediated sequential relay to agent-initiated
  async discovery within isolated rooms.
evidence_log:
- date: '2026-12-23'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: b7f1152fe1fc6233a18514137533363e2fd01512
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-23'
  verdict: CANDIDATE
---
# AI Agent Encrypted Chat Rooms

**Дата:** 2026-12-23
**Репозиторий:** https://github.com/trailhq/coffeehouse
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md (GitHub description)
  локация: не указана
  цитата: "Like Slack or Discord, but inside your coding agents. Your Claude asks your teammate's Claude directly, in an end-to-end encrypted room."

## What Changes in the Ecosystem
Coffeehouse introduces an encrypted inter-agent communication layer that transforms multi-agent workflows from sequential human-relay-based to direct agent-to-agent messaging within bounded rooms. This creates a new structural primitive: agents can now ask peers for context/decisions autonomously (with human approval gates), enabling async distributed debugging and collaborative problem-solving without real-time human presence. The relay-first architecture (with optional self-hosting) decouples agent collaboration from any single platform's control plane.

## Reasoning
Coffeehouse is a novel architectural layer enabling agent-to-agent encrypted communication within isolated rooms, addressing a gap in current agent frameworks where multi-agent coordination still requires human mediation for each exchange. However, it shows early adoption (beta status with preview agents, free relay offering, single Cloudflare Worker deployment model) and lacks production-scale evidence beyond the founding team's internal use case shown in the demo.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims coffeehouse is a plugin (for Claude Code, Codex, Grok Build) that enables agent-to-agent communication with end-to-end AES-256-GCM encryption, self-hosting via Cloudflare Worker, and a relay-first architecture. The root file structure shows plugin/ (Claude plugin), relay/ (relay implementation), installer/, and .claude-plugin/ directories which structurally support these capabilities. .coffeehouse.json and configuration files suggest working infrastructure. The docs/ folder and AGENTS.md confirm multi-agent support claims. File organization aligns with stated plugin+relay dual architecture.
Подтверждено: Да

**Novelty checklist:** New protocol: Partially—encrypted agent-to-agent message routing with relay is not a known standard in the AI agent ecosystem. New standard: No—uses standard AES-256-GCM without defining a new encryption standard. New architectural layer: Yes—introduces an inter-agent communication layer (message relay + encryption + room concept) that sits between coding agents, enabling agent-initiated collaboration without human intermediation on each message cycle. New way of market interaction: Partially—allows agents to coordinate work asynchronously without centralized platform dependency (self-host option), shifting agent collaboration from synchronous human-mediated to asynchronous agent-native.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, Coffeehouse rooms appear in published case studies from 5+ independent teams using it for async bug triage or feature design across time zones, with self-hosted relay instances deployed in regulated environments.
**Если ошиблась:** Within 12 months, the project remains single-team internal tooling with no independent adoption, relay API changes break compatibility, or the concept is subsumed into native agent platform features (Anthropic/OpenAI multi-agent native support).

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-23 - CANDIDATE: первая оценка

## Связи
- [[Distributed_AI_Agent_Swarm_Public_Audit 2026-12-18]]
- [[Agent-driven_desktop_development_environment 2026-10-20]]
- [[Multi-agent_Git_conflict_detection_protocol 2026-09-16]]
