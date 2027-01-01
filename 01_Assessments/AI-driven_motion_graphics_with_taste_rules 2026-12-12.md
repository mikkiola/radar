---
status: VALIDATED_SHIFT
maturity_score: 3
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: MOGA is a novel architectural layer that formalizes human aesthetic
  feedback into persistent lint rules that govern agent-generated motion graphics,
  reducing iteration friction in creative workflows at the cost of upfront taste specification.
evidence_log:
- date: '2026-12-12'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
- date: '2027-01-01'
  event_type: ci_broken
root_commit_sha: 8049a7937e1f414cb64c7276ede7678108045606
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-12'
  verdict: CANDIDATE
- date: '2026-12-26'
  verdict: VALIDATED_SHIFT
---
# AI-driven motion graphics with taste rules

**Дата:** 2026-12-12
**Репозиторий:** https://github.com/HumanHarness/MOGA
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "Code has lint. Now taste does too."

## What Changes in the Ecosystem
MOGA introduces taste codification—the ability to capture human aesthetic feedback as measurable lint rules that persistently govern agent-generated motion graphics. This shifts the creative feedback loop from repeating corrections on each asset to building a reusable taste system (TASTE.md) that scales across projects. It also restructures agent-human interaction by embedding frame-exact context (layer, scene, timestamp) into feedback, allowing agents to understand what failed with full compositional metadata rather than narrative description alone.

## Reasoning
MOGA is a production-ready platform (0.3.0 public launch, desktop apps, browser access, MCP integration) with clear adoption signals (CLI, studio UX, CI integration via "moga lint") but still showing early uptake patterns. The novelty lies in the "taste as lint" feedback layer—formalizing subjective taste into regression test rules—which is architecturally distinct from prior motion graphics tools and agent frameworks.

## Maturity x Novelty
**Maturity:** 3/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims MOGA is an agent-first system where compositions are JSON documents, rendering is a pure function, and operations can be called by agents. The manifest confirms this architecture: package.json shows bin entry for CLI ("moga": "cli/moga.ts"), TypeScript strict mode, MCP server capability (.mcp.json present), and both headless and studio interfaces. The file tree confirms the promised architecture with /cli, /ops, /studio, /hub, /mcp, /runtime, /core directories supporting the claimed "one registry, three surfaces" design. The README's taste system (measuring feedback, creating lint rules in TASTE.md) is substantiated by docs/taste.md reference and formal/bench-code.ts scripts for verification. Desktop app binaries for 0.3.0 across macOS/Windows/Linux are referenced with download links.
Подтверждено: Да

**Novelty checklist:** Is this a new protocol? No—it uses standard composition JSON and MCP protocol. Is this a new standard? No—it adopts M3 Expressive design tokens and existing standards. Is this a new architectural layer? Yes—the "taste as lint" system is a new middle layer between human feedback and agent execution, formalizing subjective feedback into measurable regression cases and rules that agents check. This is a novel abstraction for feedback capture and validation. Is this a new way of market interaction? Somewhat yes—the idea of turning ad-hoc critiques ("cards bounce too much") into persistent, composable rules that govern all future outputs in a workflow is a novel market interaction pattern for creative production, shifting from project-by-project iteration to systematic taste specification.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, we see MOGA adopted by 2+ production marketing/design studios that publicly cite the taste rule system (TASTE.md) as the core workflow improvement, with case studies on how taste lint reduced revision cycles.
**Если ошиблась:** Within 12 months, MOGA remains a niche tool with no documented adoption by professional studios, the taste system is rarely used beyond the demo examples, and the project shifts focus away from the taste-as-lint concept.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-26 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-12 - CANDIDATE: первая оценка

## Связи
