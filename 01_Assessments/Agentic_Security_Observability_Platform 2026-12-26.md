---
status: CANDIDATE
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: Aperture is a feature-complete, PQC-only-mandated observability
  platform for multi-agent fleets with novel observe-then-enforce governance and signed
  rule distribution, gaining momentum in an emerging domain but lacking demonstrable
  enterprise production adoption beyond the author.
evidence_log:
- date: '2026-12-26'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: 8033833af7e2a74197b2cb49327d3a5fb9abc7a8
license_spdx_id: BSD-3-Clause
license_baseline_origin: initial
verdict_history:
- date: '2026-12-26'
  verdict: CANDIDATE
---
# Agentic Security Observability Platform

**Дата:** 2026-12-26
**Репозиторий:** https://github.com/therandomsecurityguy/aperture
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "Post-quantum only, end to end. ML-KEM-1024 sealing, ML-DSA-65/87 signatures, AES-256-GCM. No RSA/ECDH/X25519 anywhere in controlled code paths — a CI audit fails the build on classical asymmetric primitives."

## What Changes in the Ecosystem
Aperture introduces three structural shifts: (1) PQC-only cryptography as a mandated constraint in agentic observability, enforced at CI/release level, raising post-quantum readiness from optional to required; (2) observe-then-enforce governance for agents, moving control from binary allow/deny to reversible holds/approvals/redactions logged in the system-of-record; (3) signed rule catalog as a versioned, rollback-protected distribution channel for security policies, enabling coordinated rollout and false-positive review across fleets.

## Reasoning
Aperture is a working, feature-complete observability platform for AI agents (v0.11.x with 22 integrated surfaces, Postgres backend, React dashboard). Its novelty lies not in the basic monitoring pattern but in three novel architectural constraints: mandatory PQC-only crypto, observe-then-enforce governance (reversible, audit-logged decisions before enforcement), and signed rule catalog distribution. These represent new security primitives and control abstractions for agentic systems. Maturity is 3: clearly functional and shipped (CI/CD, releases, quickstart script), but relatively new project (therandomsecurityguy/aperture), targeting a nascent AI agent security domain where adoption metrics are not yet demonstrable beyond the author's ecosystem. State is Growing: automated releases every 5 commits, feature-complete milestone, broad integration surface coverage, and active maintenance signal momentum despite early market adoption.

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** YES. The README claims post-quantum cryptography (ML-KEM-1024, ML-DSA-65/87, AES-256-GCM) with no classical asymmetric primitives, observe-then-enforce policy model, 22 source surface integrations (Claude, Cursor, Copilot, MCP servers, etc.), on-device redaction, deterministic deduplication, and comprehensive audit logging. The file tree confirms this architecture: sensor/ (Go, 22 source surfaces with WAL-safe SQLite), server/ (TypeScript with Postgres, findings engine, policy engine, RBAC+OIDC), web/ (React dashboard), contract/ (shared PQC crypto vectors), and scripts with quickstart/verification. The README's claim of "feature-complete v0.11.x" with detection, enforcement, governance, coverage surfaces all shipped is structurally supported by the manifest showing all major components (sensor, server, web, client, contract) present with detailed implementation notes.
Подтверждено: Да

**Novelty checklist:** New protocol: NO (standard client-server observability). New standard: YES—PQC-only end-to-end cryptography applied specifically to agentic security observability, with CI-enforced absence of classical asymmetric primitives, is a novel security standard for this domain. New architectural layer: YES—observe-then-enforce governance layer for agents (project decisions in system-of-record, holds/approvals/revocations logged, enforcement opt-in and fail-closed) is a new control abstraction layer not standard in existing agent monitoring. New market interaction: YES—signed rule catalog distribution (validate/preview/rollout/rollback) with historical dry-run + review creates a new governance-as-distribution mechanism for security policies in multi-agent fleets.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, at least 3 publicly disclosed enterprise or compliance-bound organizations integrate Aperture sensors into production AI agent deployments, evidence visible via case studies, public deployments, or security advisory references mentioning Aperture for agentic governance.
**Если ошиблась:** Within 12 months, the project enters Maintenance or Declining state (releases drop below 1 per month, open issues/PRs stagnate, or the author publicly deprioritizes it), indicating the agentic observability market segment did not validate the architectural bets (PQC-only, observe-then-enforce) as essential.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. -->

## История оценок
- 2026-12-26 - CANDIDATE: первая оценка

## Связи
- [[MCP_сервер_для_контролируемого_браузера 2026-06-10]]
- [[Governance-格式база_знаний_для_агентов 2026-07-21]]
- [[Локальная_плоскость_контроля_агентских_DAG 2026-07-23]]
- [[Изолированная_рабочая_среда_для_агентов 2026-06-16]]
