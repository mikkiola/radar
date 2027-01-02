---
status: VALIDATED_SHIFT
maturity_score: 2
novelty_score: 4
state_value: Growing
state_confidence: low
assertion_vector: Fire is a novel agent-compatible programming language adding formal
  Z3+Lean contract verification and evolutionary compiler optimization as first-class
  primitives, allowing multi-agent collaboration on compiler quality, but adoption
  remains prototype-stage with no production deployment evidence.
evidence_log:
- date: '2026-12-19'
  event_type: state_transition
  state_value: Growing
  state_confidence: low
root_commit_sha: 612364a98a0455c7add9d247eca4b1e6a009f5dc
license_spdx_id: MIT
license_baseline_origin: initial
verdict_history:
- date: '2026-12-19'
  verdict: CANDIDATE
- date: '2027-01-02'
  verdict: VALIDATED_SHIFT
---
# AI Agent Programming Language with Verification

**Дата:** 2026-12-19
**Репозиторий:** https://github.com/justrach/firelang
**Уверенность:** в карантине
**Модель:** claude-haiku-4-5-20251001
**Промпт версия:** v2.0
**Источник:**
  файл: README (from project description and GitHub README)
  локация: не указана
  цитата: "Fire is a programming language for AI agents, built to evolve with them."

## What Changes in the Ecosystem
Fire introduces formal verification as a first-class language construct, allowing AI agents and humans to co-evolve compiler optimizations based on explicit, measurable contracts. This shifts the compilation pipeline from a fixed deterministic process into an adaptive system where programs remain unchanged while compiler behavior improves through multi-generational search. The ecosystem gains a new mechanism for coupling program correctness guarantees (Z3+Lean verification) with performance optimization (agent-driven backend evolution).

## Reasoning
Fire is a novel architectural layer adding formal contract verification and agent-driven evolutionary compilation to language design, but maturity remains early-stage: the project shows working prototypes, published benchmarks, and clear design patterns, yet adoption signals are limited to the author's ecosystem and no evidence of production use beyond research/demonstration contexts. The state is Growing because the project has active development (recent version 0.0.3.6, working examples, benchmarks), explicit documentation of agent-based compilation workflows, and clear technical direction, though it lacks widespread adoption indicators.

## Maturity x Novelty
**Maturity:** 2/5
**Novelty:** 4/5

## Self-Check (CoVe)
**Cross-validation (README vs manifest/files):** Fire's README claims to be "a programming language for AI agents, built to evolve" with contract checking, native code compilation, and WebAssembly support. The file tree confirms multiple architecture components: a bootstrap compiler (bootstrap/), backend implementations (backend.py, arm64.py, darwin.py, macho.py, native.py, wasm.py), verification tooling (check.py, verify.py, proof.py), language infrastructure (syntax.py), and working examples (examples/, tests/). The dual verification mode using both Z3 and Lean 4 is explicitly documented. Build artifacts and benchmarks (bench/, dist/) show concrete compilation output. The documented compiler optimizations (3.34× speedup on integer square root) and agent-driven evolution framework (tools/climb.md referenced) are substantiated by actual result files in dist/in-this-town/. The file tree structurally supports the README's core claims of a functioning language with contract verification and compilation backends.
Подтверждено: Да

**Novelty checklist:** New protocol? YES—Fire introduces a verification protocol combining Z3 theorem proving with Lean 4 formal proof generation for contract checking, which is distinct from existing language verification approaches. New standard? NO—it does not define an ecosystem-wide standard (yet). New architectural layer? YES—Fire adds a contract-verification-as-language-primitive layer between source code and compilation, enabling formal guarantees about program behavior in ways typical programming languages do not. New market interaction? YES—the "evolutionary compilation" model where multiple agents can contribute compiler optimizations that compete on community-defined metrics (latency, power, instruction count) represents a new interaction pattern where non-engineers can shape compiler behavior through test cases rather than code.
Проходит: Да

## Falsifiable Hypothesis
**Если права:** Within 12 months, Fire-compiled programs are accepted into a production system (deployed service, embedded firmware, or published library used by multiple independent organizations), demonstrating that the dual Z3+Lean verification and evolutionary compilation actually reduces defects or development time in real-world scenarios beyond benchmarks.
**Если ошиблась:** Within 12 months, the project shows no commits, no new agent-driven compiler optimizations are contributed beyond the author's initial examples, and no independent team demonstrates using Fire for a real workload, indicating the evolutionary compilation concept remains theoretical or too niche to scale beyond research.

## Оценка Claude

## Правка человека
<!-- Не согласна с Claude? Добавь строку: - [дата] - [твоя оценка]: [почему] -->

## Мнение Ольги
<!-- Свободная рефлексия: контекст, ощущение, аналогии. Читается Claude при следующей переоценке. -->

## История оценок
- 2027-01-02 - VALIDATED_SHIFT: карантин пройден (14+ дней), репозиторий активен - promote_candidates
- 2026-12-19 - CANDIDATE: первая оценка

## Связи
