---
status: VALIDATED_SHIFT
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: Engram introduces a persistent, audit-trailed agent memory layer
  with deterministic write-gates and cryptographic claim verification, shifting multi-agent
  coordination from stateless query-chunking to compile-first synthesis with temporal
  validity and security-enforced egress. The OKF v0.2 format and git-native architecture
  represent genuine architectural novelty, though adoption remains early-stage.
evidence_log:
- date: '2026-12-15'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
- date: '2027-01-01'
  event_type: license_changed
  old: NOASSERTION
  new: Apache-2.0
root_commit_sha: 0be45ef1bd155fa14a576b5e5dac7886acbb8bef
license_spdx_id: Apache-2.0
license_baseline_origin: initial
verdict_history:
- date: '2026-12-15'
  verdict: CANDIDATE
- date: '2026-12-29'
  verdict: VALIDATED_SHIFT
---
# Agent-maintained Markdown knowledge graph framework

**Дата:** 2026-12-15
**Репозиторий:** https://github.com/kasimlohar/engram
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md
  локация: не указана
  цитата: "engram shifts agent memory from stateless query-time chunking to **compilation-first synthesis**. Raw evidence is preserved immutably in Git, compiled into atomic [OKF v0.2](templates/schema/engram.yaml) Markdown nodes with SHA-256 claim-span hashes, and guarded by deterministic Ingress, Write, and Egress gates—with zero third-party Python runtime dependencies"

## What Changes in the Ecosystem
Engram establishes deterministic, audit-trailed agent memory persistence in Git, replacing silent in-memory chunking with compile-time claim verification, conflict escalation, and code-enforced security gates. This shifts the ecosystem toward reproducible multi-agent coordination over shared, temporally-valid knowledge graphs with cryptographic proof of evidence linkage. The architectural separation of raw evidence immutability, staged compilation, and security-gated egress creates a new persistent-memory primitive for agent teams.

## Reasoning
Engram is a mature (0.5.0, CLI-complete, demo vault, CI/CD, 3.11+ production-grade) but still-growing framework (beta, relatively new repo) that introduces genuine novelty in three dimensions: OKF v0.2 as a knowledge-node standard with deterministic SHA-256 spans, a novel security-gate architecture (Ingress/Write/Egress) decoupling validation from query, and a compile-first synthesis model for agent memory. The project is structurally sound with working examples and zero external dependencies, but lacks broad adoption signals yet.

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** YES. The README claims: (1) agent-maintained Markdown in Git with deterministic validation - manifest shows pyproject.toml with version 0.5.0 and Python 3.11+ requirement, CLI commands exist (engram validate, engram write-gate, engram egress, engram attest) in src/ structure; (2) deterministic SHA-256 claim-span hashes preventing silent drift - examples/demo-vault/.claims/ directory structure confirmed in file tree; (3) security gates (Ingress, Write, Egress) - CLI reference shows validate, attest, egress subcommands; (4) hybrid search (qmd indexes + Neo4j projections) - mentioned as disposable caches in README, docker-compose.yml present for optional Neo4j; (5) OKF v0.2 Markdown format with line-span hashes - templates/schema/engram.yaml referenced; (6) zero third-party Python runtime dependencies - manifest shows dependencies = [], matching claim. The example vault with wiki/, _sources/, .claims/, _quarantine/, _attestations/ directories confirms the described architecture is implemented.
Подтверждено: Да

**Novelty checklist:** New protocol: NO (uses standard Git + Markdown + JSON), not a novel protocol. New standard: PARTIALLY YES - introduces OKF v0.2 Markdown format for atomic knowledge claims with deterministic SHA-256 span verification, which is a new standard for agent-maintained graphs. New architectural layer: YES - introduces a compilation-first synthesis layer between raw evidence (_sources/), staged drafts (research/), and canonical wiki/ with deterministic write-gates (Ingress/Write/Egress), separating security validation, conflict detection, and consensus from query-time operations. New market interaction: ARGUABLY YES - shifts agent memory from stateless query-chunking to persistent, verifiable, audit-trailed knowledge compilation with security gates and temporal validity tracking (_archive/, valid_from/valid_to), enabling reproducible multi-agent coordination over shared Git-tracked vaults.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, engram is adopted as the canonical memory-storage layer for at least one major multi-agent framework (e.g., LangGraph, CrewAI, or similar), with contributed integrations in its integrations/ directory and documented use in production agent deployments managing &gt;100-node knowledge graphs with concurrent agent writes.
**Если ошиблась:** Within 12 months, the project receives &lt;50 GitHub stars, no external contributed integrations beyond examples/, and no documented production deployments; alternatively, a competing system (e.g., improved vector-DB semantics or native-cloud agent memory) achieves significantly broader adoption, rendering engram's Git-based compilation approach a niche rather than a ecosystem shift.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-29 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-15 - CANDIDATE: первая оценка

## Связи
