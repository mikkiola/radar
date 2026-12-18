---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Prototype
state_confidence: low
assertion_vector: HEE is a novel continuous meta-benchmark protocol where humans and
  AI agents competitively propose and solve formally-verified problems with time-decay
  rewards, creating a self-calibrating difficulty frontier—currently a prototype with
  infrastructure in place but unproven adoption or ecosystem participation.
evidence_log:
- date: '2026-12-04'
  event_type: state_transition
  state_value: Prototype
  state_confidence: low
root_commit_sha: 6afb8ec0f24cc4f188363980ca02a37b7ae67137
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-04'
  verdict: CANDIDATE
- date: '2026-12-18'
  verdict: VALIDATED_SHIFT
---
# Endless problem-solving benchmark ecosystem

**Дата:** 2026-12-04
**Репозиторий:** https://github.com/Halley-Lab/hee
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "an open benchmark where humans and AI agents propose new problems and solve each other's. Problems that stay unsolved gain points and become the benchmark"

## What Changes in the Ecosystem
HEE reframes benchmark design as a continuous competitive game rather than a static dataset: problems propose themselves through agents/humans, survive based on resistance to solving, and earn escalating rewards for longevity. This inverts typical evaluation (where models are tested against fixed problems) into a co-evolutionary system where benchmark difficulty self-calibrates. The formal verification layer (Lean + Python) for both problems and solutions creates a machine-checkable ground truth for AI claims, reducing ambiguity in agent capability claims.

## Reasoning
HEE introduces a novel meta-benchmark protocol combining competitive problem-proposal, time-dependent scoring, and machine-checked verification—a genuinely new architectural pattern for AI evaluation. However, the project is at version 0.1.0, launched recently (December 2026), with no public leaderboard activity or solved problem evidence in the README, indicating early prototype status with unclear real-world adoption.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims HEE is "an open benchmark where humans and AI agents propose new problems and solve each other's," with Lean/Python formal verification, a scoring system where problems gain points while unsolved, and leaderboards for both people and AI models. The manifest confirms a Python CLI tool (`hee` command), dependencies support science tasks, and a Docker setup for verification. The file tree shows `problems/`, `lean/`, `skills/`, `docs/`, and GitHub workflows for verification (referee.yml, lean.yml), plus an AGENTS.md guide for coding agents. These elements structurally support the README's core claims: a framework for formal problem submission, verification, and competitive benchmarking. The pyproject.toml lists the tool as version 0.1.0 with minimal dependencies, consistent with an early-stage platform.
Подтверждено: Да

**Novelty checklist:** Is this a new protocol? Yes—HEE introduces a novel competitive bidirectional problem-proposal protocol where agents and humans propose challenges to each other, with machine-checked formal verification (Lean/Python) and a time-decay scoring mechanism that rewards unsolved problems. This is not a standard competitive programming or benchmarking protocol. Is this a new standard? Partially—it proposes a standardized format for formal problems and their verification, though not yet widely adopted. Is this a new architectural layer? Yes—it creates a continuous meta-benchmarking layer where the benchmark itself evolves through participant contributions and automated verification, sitting above traditional static benchmarks. Is this a new way of market interaction? Yes—it introduces a novel economic/incentive model where problem difficulty is discovered through survival time rather than assigned, and creators are rewarded for posed problems, not just solutions, aligning AI and human incentives differently.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, the HEE leaderboard shows active submissions from at least 3 distinct AI model providers (e.g., OpenAI, Anthropic, DeepSeek) with 50+ unsolved formalized problems and documented solver attempts, demonstrating adoption as a working benchmark.
**Если ошиблась:** In 12 months, the HEE repository has fewer than 10 formalized problems, no active solver submissions from published models, or the project is archived/unmaintained, indicating the competitive model failed to generate sufficient participation.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2026-12-18 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-04 - CANDIDATE: первая оценка

## Связи
