---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: 24 Billys proposes a new coordination primitive—context-isolated
  personas with distributed SQLite memory and cross-agent portability—that enables
  any AI coding agent to orchestrate specialist teams with structured handoffs, addressing
  the context pollution and vendor lock-in problems of static multi-agent prompts.
evidence_log:
- date: '2026-12-14'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
- date: '2027-01-01'
  event_type: ci_broken
root_commit_sha: d7e69ddea9d11a46cdafc2f504c4d70a09eecc34
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-14'
  verdict: CANDIDATE
- date: '2026-12-28'
  verdict: VALIDATED_SHIFT
---
# Multi-persona AI agent team orchestrator

**Дата:** 2026-12-14
**Репозиторий:** https://github.com/songyz-623/24-billys
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README.md
  локация: не указана
  цитата: "Turn any AI coding agent into a self-evolving, context-isolated team of specialists — with zero servers, zero dependencies, and zero extra API keys."

## What Changes in the Ecosystem
The ecosystem gains a reusable orchestration layer that decouples persona lifecycle and memory from individual agent implementations, enabling a single project structure to coordinate specialists across incompatible AI agents. This breaks agent-specific team frameworks and allows cross-platform persona portability via standardized role cards and handoff packets. The zero-dependency SQLite memory model creates a new model for distributed context management in multi-agent coding teams.

## Reasoning
24 Billys introduces a genuinely novel architectural layer—the "Spot" isolation model and SQLite-backed distributed persona orchestration—that did not exist as a reusable primitive in the multi-agent coding ecosystem. However, maturity remains early: no manifest, only 63 tests (not full production coverage), and zero evidence of adoption beyond the author. The project is actively maintained and well-documented, but lacks production deployment signals.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims a context-isolated team architecture with dynamic persona splitting, structured handoffs, SQLite memory with FTS5, and multi-agent integration via "billy" CLI. The file tree confirms: install.py (project installer), standalone /billy CLI script, /hooks/ and /skills/ directories for integration points, /tests/ with 63 passing tests, and agent-specific plugin directories (.claude-plugin/, .codex-plugin/). The core architecture (persona routing, isolated subagent contexts, handoff packets, role cards) is described as implemented but the manifest is absent and no production usage signatures (deployment counts, real-world project adoptions) are present in the provided data.
Подтверждено: Да

**Novelty checklist:** New protocol?: No, uses standard LLM multi-turn patterns. New standard?: No existing standard being formalized. New architectural layer?: Yes—the "Spot" isolation model for subagent context boundaries and the SQLite-backed distributed persona memory with handoff packet routing introduces a new coordination primitive for multi-agent workflows. New market interaction?: Partially—the cross-agent portability (Claude Code, Cursor, Antigravity, Codex, etc.) and skill marketplace integration shifts how agents consume team capabilities beyond vendor lock-in.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, 24 Billys is cited as the reference architecture for context isolation in published multi-agent AI frameworks (e.g., Anthropic, OpenAI, or LangChain roadmaps), or achieves 500+ stars with documented production usage in 10+ real coding teams.
**Если ошиблась:** Within 12 months, the project receives no significant adoption outside the author's circle, is superseded by simpler built-in vendor solutions (Claude Projects + native tool isolation), or the README's cross-agent portability claim fails to materialize across Cursor, Codex, and other platforms.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-28 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-14 - CANDIDATE: первая оценка

## Связи
- [[Org_OS_with_Agent_Sandbox 2026-08-27]]
- [[Multi-agent_orchestration_terminal_interface 2026-10-04]]
- [[Python_SDK_для_оркестрации_многоагентных_систем 2026-07-21]]
- [[Агент-оркестратор_для_автоматизации_разработки 2026-06-12]]
- [[Governable_Pipeline_для_AI-кодирования 2026-06-23]]
