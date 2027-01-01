---
status: VALIDATED_SHIFT
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: Mirabase introduces a novel externalized context layer that unifies
  versioned files, extracted knowledge, and cited memory outside agents, enabling
  seamless context sharing and task-level compilation. It demonstrates working infrastructure
  with multi-language SDKs and MCP integration, showing early adoption but not yet
  large-scale production validation.
evidence_log:
- date: '2026-12-13'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
- date: '2027-01-01'
  event_type: ci_broken
root_commit_sha: 8c624a7bd352e8ee9d053a926afc8e8ce9fe5708
license_spdx_id: Apache-2.0
license_baseline_origin: initial
verdict_history:
- date: '2026-12-13'
  verdict: CANDIDATE
- date: '2026-12-27'
  verdict: VALIDATED_SHIFT
---
# Agentic memory and context management layer

**Дата:** 2026-12-13
**Репозиторий:** https://github.com/mirabase/mirabase
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "Mirabase is the open-source agentic Dropbox: one engine that gives AI agents a file system, a knowledge base and long-term memory."

## What Changes in the Ecosystem
Mirabase shifts agent context management from agent-internal or scattered external stores to a unified, versioned, externalized memory and knowledge layer. This allows multiple agents to share and hand off state seamlessly, and enables precise context compilation at task level rather than whole-conversation inclusion. Files become first-class tracked objects with provenance, changing how agents discover and reference relevant information.

## Reasoning
Mirabase introduces a novel architectural layer—the unified context compiler and externalized agent memory—that sits between agents and their information sources. It moves beyond point solutions (file storage, knowledge base, memory) to a coherent system with versioning, extraction, and cited memory. The project shows working production infrastructure (Docker, cloud deployment, multiple SDKs, MCP integration) and early adoption signals (OpenSSF scorecard, Hacker News discussion, MCP registry listings, npm/PyPI packages), but lacks large-scale public production case studies. This places it at Maturity 3 (working with some adoption) and Novelty 4 (new architectural layer).

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** Yes. README claims "one engine that gives AI agents a file system, a knowledge base and long-term memory" with versioned files, extracted knowledge, and cited memory. The manifest shows a monorepo with @mirabase/engine (core), @mirabase/sdk (TypeScript), Python SDK, Go CLI, MCP server integration, Docker support, and multiple integration points. The file tree includes packages/ (engine and core logic), sdk/, sdk-python/, clients/ (mirabase-cli in Go), apps/ (likely frontends), integrations/, and docs/. This architecture directly supports the README's claims of unified file/memory management accessible via REST, MCP, and multiple language SDKs.
Подтверждено: Да

**Novelty checklist:** New protocol: MCP integration acts as a standard interface for agents, though MCP itself is not new. New standard: potentially extends MCP with agentic memory semantics. New architectural layer: YES - the "context compiler" that unifies files, knowledge, and memory into a single external data layer for agents is a new structural layer between agents and their context sources. New market interaction: not clearly a new market model, more of a service layer. VERDICT: Yes, the context compiler and unified agent memory architecture represent a new architectural layer.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, Mirabase gains adoption by 3+ public AI agent frameworks or products (e.g., featured in Claude Code, Cursor, or Codex default templates) or reaches 10k+ combined SDK downloads/active instances, with public case studies showing multi-agent workflows.
**Если ошиблась:** Within 12 months, Mirabase fails to integrate into major agent platforms, download velocity stalls below 1k/month, GitHub activity sharply declines, and the project is repositioned or archived due to lack of market traction.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-27 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-13 - CANDIDATE: первая оценка

## Связи
