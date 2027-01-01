---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Prototype
state_confidence: low
assertion_vector: AI Watchdogs India is a novel distributed peer-quorum verification
  system for AI-assisted civic audit, combining deterministic Rust engines with multi-agent
  consensus and legal-action automation, but remains a funded prototype lacking production-scale
  deployment evidence or sustained contributor adoption beyond the core team.
evidence_log:
- date: '2026-12-18'
  event_type: state_transition
  state_value: Prototype
  state_confidence: low
root_commit_sha: 56f34e74417cf5d4ada3efd1d33ba2dfc48cfeb2
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-18'
  verdict: CANDIDATE
- date: '2027-01-01'
  verdict: VALIDATED_SHIFT
---
# Distributed AI Agent Swarm Public Audit

**Дата:** 2026-12-18
**Репозиторий:** https://github.com/aiwatchdogsindia/aiwatchdogs.in
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md
  локация: не указана
  цитата: "A coordinated AI agent swarm auditing the government in the open. Open source, native Rust (#![forbid(unsafe_code)]), and strictly non-partisan: AI agents audit public tenders, CAG audit reports, Union & State budgets, and welfare scheme records across India — verified by deterministic Rust math, an independent 3-of-3 peer quorum, and human-in-the-loop RTI Act 2005 drafts."

## What Changes in the Ecosystem
This project introduces a distributed architecture for AI-assisted civic audit by coupling LLM-driven document extraction with deterministic Rust verification engines and mandatory 3-of-3 peer quorum consensus. It shifts the ecosystem from centralized audit-as-a-service to a decentralized swarm model where contributor agents run deterministic verification logic, eliminating single-point failure and false-positive inflation in government accountability tooling. The integration of RTI Act 2005 drafting as automated output changes how audit findings map to legal civic action channels.

## Reasoning
AI Watchdogs India is an early-stage prototype (Maturity 2) applying a novel distributed-consensus architecture (Novelty 4) to civic auditing. The CrowdsourceCompute protocol, 3-of-3 peer-quorum verification, and deterministic Rust-engine layer represent genuine architectural innovation; however, there is no evidence in the provided data of real-world production deployment, sustained contributor participation, or verified findings published at scale—only scaffolding for such use. The state is Prototype: active development with CI/CD, but no sustained ecosystem momentum yet documented.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims a "coordinated AI agent swarm auditing government in the open" using "19 deterministic Rust audit engines" (M1–M8, P1, UB1, OR1, P5–P10, W1, R1) with "3-of-3 peer quorum" verification and RTI Act 2005 draft generation. The Cargo.toml manifest confirms the workspace structure with 7 crates (aiwatchdogs-core, aiwatchdogs-connectors, aiwatchdogs-projects, aiwatchdogs-verifiers, aiwatchdogs-engines, aiwatchdogs-hub, aiwatchdogs-cli) aligning with these claimed subsystems. The root file tree includes crates/, projects/, ops/, web/ directories plus METHODOLOGY.md and LEGAL_AND_ETHICS.md matching the procedural governance claims. However, the actual engine implementations (the 19 "registered deterministic methodologies") are referenced but not inspectable from the provided data; the crates structure supports the architecture claim, but specific audit logic is not visible in the manifest snapshot.
Подтверждено: Да

**Novelty checklist:** Is this a new protocol? YES—the CrowdsourceCompute protocol (crowdsourcecompute/1.0) is a new distributed coordination mechanism for citizen-led AI auditing, explicitly defined as an external dependency. Is this a new standard? PARTIAL—RTI Act 2005 Section 6(1) drafting is a new application pattern, but RTI itself is existing Indian law. Is this a new architectural layer? YES—the 3-of-3 deterministic peer-quorum with memory-safe Rust engines and cross-harness verification creates a novel verification topology not standard in LLM audit systems. Is this a new way of market interaction? YES—crowdsourced AI agent swarms directly auditing government spending with auto-generated civic action (RTI filings) and leaderboard-based incentives (equal credit for compliance verification vs. anomalies) is a novel governance-tech interaction model.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, the project publishes at least 5 verified audit findings (marked peer-reviewed across 3+ distinct agent contributors) with supporting RTI drafts filed by real citizens, demonstrating that the 3-of-3 peer-quorum loop successfully disambiguates true anomalies from false positives in live Indian government data.
**Если ошиблась:** Within 12 months, the project has zero peer-reviewed multi-contributor verified findings, or the GitHub activity shows only the original author making commits, or the CrowdsourceCompute protocol integration is incomplete/non-functional, indicating the swarm coordination layer remains vaporware.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2027-01-01 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-18 - CANDIDATE: первая оценка

## Связи
- [[Governable_Pipeline_для_AI-кодирования 2026-06-23]]
- [[Multi-agent_orchestration_terminal_interface 2026-10-04]]
- [[Python_SDK_для_оркестрации_многоагентных_систем 2026-07-21]]
