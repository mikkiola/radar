---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Prototype
state_confidence: low
assertion_vector: FrankenRobotics is a mathematically-grounded robot design studio
  combining group-theoretic GPU kernel synthesis with AI agent iteration loops, early-stage
  but architecturally novel, targeting design-before-simulate workflows validated
  through FrankenSim referee and energy-based failure diagnosis.
evidence_log:
- date: '2026-12-19'
  event_type: state_transition
  state_value: Prototype
  state_confidence: low
root_commit_sha: 68b0bfa1eb4a7c04379edc93efd5ce948a82683b
license_spdx_id: NOASSERTION
license_baseline_origin: initial
verdict_history:
- date: '2026-12-19'
  verdict: CANDIDATE
- date: '2027-01-02'
  verdict: VALIDATED_SHIFT
---
# Physics-driven robot design optimization platform

**Дата:** 2026-12-19
**Репозиторий:** https://github.com/Dicklesworthstone/franken_robotics
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README
  локация: не указана
  цитата: "FrankenRobotics is a robot proving ground, a robot design studio for AI agents and a mission-query engine, planned as one mathematical instrument."

## What Changes in the Ecosystem
FrankenRobotics introduces group-theoretic foundations to robot morphology and GPU kernel synthesis, enabling designs to be validated mathematically before simulation and failures to be diagnosed through Noether-conserved quantities rather than raw telemetry. It creates an AI agent loop where design exploration becomes structured around symmetry and energy conservation rather than trial-and-error parameter sweeps. The ecosystem shift is from simulator-as-black-box to simulator-as-mathematical-instrument where the design space is tractable by finite-group representations.

## Reasoning
FrankenRobotics is an early-stage (M0, bootstrap) robot design and optimization platform with sophisticated mathematical foundations (Lie groups, finite group representations, Noether energy audit) but limited production deployment evidence. The novelty lies in the architectural layer of group-theoretic kernel synthesis and structured failure diagnosis, not in protocol or market interaction. The state is Prototype because documentation shows "building M0", a referee system in disabled state by default, and an incomplete design loop, though foundational infrastructure is in place.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** The README claims a "robot proving ground, design studio for AI agents" with CUDA/Metal GPU simulation, Rust core, MCP agent interface, and FrankenSim physics validation. The manifest confirms: (1) comprehensive Rust workspace with 30+ crates covering dynamics (frob-dyn), contact (frob-contact), sensors (frob-sense), control (frob-control), gait analysis (frob-gait), and optimization (frob-opt); (2) CUDA/Metal support through referenced compute dependencies; (3) MCP surface layer (surface/frob-mcp) for agent integration; (4) FrankenSim airlock (frob-fsim) for referee validation; (5) web kitchen demo with WebGPU inference; (6) Lie algebra kernels (frob-lie) derived from symmetry rather than hand-typed. The file tree shows kitchen demo, CLI tool (frob-cli), planning documents, and test infrastructure. The architecture matches the README's claim of a mathematically-grounded design system with group-theoretic foundations and GPU-accelerated batch simulation.
Подтверждено: Да

**Novelty checklist:** New protocol? No, uses existing URDF/MJCF import and standard control frameworks. New standard? No, creates internal .fbot format but not an ecosystem standard. New architectural layer? Yes - the Lie algebra kernel generation from symmetry groups (SO(2), SO(3), SE(3)) applied to robot morphology, the discrete Noether energy audit for failure diagnosis, and the design-check pipeline integrating group-theoretic contact modeling are novel structural layers not present in existing robot simulators. New market interaction? Marginally - the AI agent + design iteration workflow is somewhat novel but the core is simulation/optimization. The key novelty is the mathematical foundation: group theory for GPU kernel synthesis and the structured failure diagnosis pipeline.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, FrankenRobotics publishes a reproducible case study showing a robot design optimized through its agent loop achieves predicted performance on real hardware, with failure modes correctly predicted by the Noether energy audit before physical deployment.
**Если ошиблась:** Within 12 months, the project remains unable to export validated designs from simulation to real robots with reliable transfer, or the mathematical foundations (group-theoretic kernels, Noether audit) prove to offer no practical advantage over conventional simulator output for design iteration.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2027-01-02 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-19 - CANDIDATE: первая оценка

## Связи
- [[Agent-native_systems_programming_language 2026-09-03]]
- [[Spec-Driven_Development_MCP_Platform 2026-12-14]]
- [[Agent_Context_A-B_Testing_Framework 2026-11-02]]
