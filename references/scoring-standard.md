# Scoring standard 1.0.0

## Contents

- Status before score
- Complexity Index
- Delivery Quality Index
- Prompt Quality Index
- Weighted Correction Points
- Human effort and QAT
- Cross-task comparisons
- Anti-gaming invariants

## Status before score

Keep three independent facts:

- `evaluation_status`: whether capture, checks, judging, scoring, and reporting succeeded.
- `candidate_delivery_status`: first delivery `PASS`, `FAIL`, `NOT_DELIVERED`, or `UNKNOWN`.
- `final_session_status`: final collaborative result `PASS`, `FAIL`, `IN_PROGRESS`, or `UNKNOWN`.

Evaluation infrastructure failure never changes delivery facts. Preserve immutable `candidate.delivery.frozen` and `session.final.frozen` snapshots. If first delivery cannot be recovered retrospectively, candidate DQI and first-pass metrics are unavailable; final code cannot backfill them.

## Complexity Index

Freeze six levels from 0–4 before seeing candidate output:

| Dimension | Weight |
|---|---:|
| Requirements, dependencies, business rules | 20 |
| Modules, services, architecture layers | 20 |
| External state, concurrency, transactions | 20 |
| Performance, security, compatibility constraints | 15 |
| Legacy constraints and change risk | 15 |
| Verification, migration, rollback burden | 10 |

`Complexity = Σ(weight × level / 4)`.

Bins are `[0,20]`, `(20,40]`, `(40,60]`, `(60,80]`, `(80,100]`. Ambiguity is not complexity. Candidate output and candidate claims are prohibited feature sources. Disagreement that crosses bins yields an interval and `COMPLEXITY_UNCERTAIN`.

Complexity may select peers, strata, anchors, sampling, or residual models. It never directly changes DQI, effective work units, or QAT.

## Delivery Quality Index

| Dimension | Total | Objective | Peer |
|---|---:|---:|---:|
| Functional correctness and acceptance | 30 | 25 | 5 |
| Requirement coverage and scope | 10 | 5 | 5 |
| Robustness, boundaries, regression | 15 | 10 | 5 |
| Code-standard compliance | 10 | 7 | 3 |
| Post-change maintainability | 15 | 5 | 10 |
| Test engineering | 10 | 6 | 4 |
| Security and risk control | 5 | 4 | 1 |
| Delivery completeness/reproducibility | 5 | 5 | 0 |

Objective checks use frozen acceptance, tests, lint, type checks, static analysis, dependency rules, build, security checks, and reproducibility evidence. Peer levels use 0–4 anchors and a reliability-weighted robust median.

Maintainability evaluates only change-induced responsibility boundaries, cohesion/coupling, complexity and duplication, compatibility/evolution cost, testability/debuggability/rollback, temporary debt, and over-design. Code standards evaluate mechanical and project conventions; do not double count maintainability.

Compute:

```text
observed_score = 100 × earned_points / scorable_weight
lower_bound = earned_points
upper_bound = earned_points + applicable_weight - scorable_weight
```

If `scorable_weight = 0`, observed is unavailable and bounds are 0–100.

Formal DQI requires all conditions:

- applicable and scorable weight both equal 100 after frozen not-applicable redistribution;
- all critical acceptances are known;
- critical security, data integrity, safety, and irreversible-action gates are known and pass;
- every subjective sub-item has at least three eligible different-family non-candidate judges;
- rubric, mappings, and weights were frozen before outcome inspection.

If 90 ≤ scorable weight < 100 and every applicable major dimension has ≥80% coverage, emit `BOUNDED_DQI`. Otherwise emit `PARTIAL_TELEMETRY`. Neither enters QAT, uplift, or ranking.

Any verified critical-gate failure forces candidate delivery `FAIL`. It cannot be offset by other points.

## Prompt Quality Index

Diagnostic weights:

| Input dimension | Weight |
|---|---:|
| Goal and expected artifact | 20 |
| Repository/error/business context | 15 |
| Functional requirements and priority | 15 |
| Acceptance and testability | 15 |
| Constraints, non-goals, authorization | 10 |
| Evidence-bound concepts/keywords | 10 |
| Consistency, ambiguity, noise | 10 |
| Skill/tool/platform routing signals | 5 |

Semantic dimensions use 0, .25, .5, .75, or 1. Every judgment cites an exact input span or attached context. Two different non-candidate model families analyze semantic fields; high dispersion or input capture confidence <0.9 produces `CONTESTED_PQI` and bounds only.

Store three separate versions:

- `initial_PQI`: literal user input before candidate response.
- `user_actionable_PQI`: excludes `agent_should_discover` and `agent_ignored_provided` deficits.
- `resolved_requirement_bundle_PQI`: final frozen user + Agent requirement bundle with contributor provenance.

PQI never enters DQI, QAT, or Agent ability score.

## Weighted Correction Points

Weights: minor 1, moderate 3, major 8, critical 20.

An eligible root cause is unique, post-delivery, inside the frozen correction window, mature, candidate-attributed, and not a scope change or unspecified preference.

```text
WCP_raw = Σ full severity weight of eligible unique roots
WCP_rate = WCP_raw / max(1, frozen applicable acceptance weight)
```

Confidence describes evidence and never discounts severity. Candidate attribution confidence <0.7 produces contested lower/upper bounds. Default observation window is seven natural days from candidate delivery or earlier explicit final acceptance. Compare only equal-length mature windows.

## Human effort and QAT

Human effort sources are `observed`, `user_estimated`, `proxy`, or `missing`. Count prompt writing, clarification, review, corrections, manual coding, retries, setup, and relevant waiting/coordination. Allocate overlapping minutes once.

Formal time requires source `observed` or `user_estimated`, coverage ≥0.8, confidence ≥0.7, and minutes >0.

```text
candidate effective units = formal candidate DQI / 100 for PASS; 0 for formal FAIL or candidate-attributed no-delivery
session effective units = formal final DQI / 100 for PASS; 0 for formal FAIL
QAT = effective units / human active hours
```

`candidate_conditional_QAT` diagnoses candidate ability. `personal_all_in_QAT` is the personal north star and includes real platform/tool/credential no-delivery as zero plus reliable time. Evidence capture or judge failure remains unknown, not zero. Proxy QAT is descriptive only.

## Cross-task comparisons

Do not compare raw task outcomes unless they share frozen support. Formal L1 strata match task type, complexity bin, language, domain, human-effort source, and capture method, with at least five mature historical tasks. L2–L4 are descriptive only.

Freeze cohort, reference task mix, correction window, failure policy, and data version before observing current outcomes. Require ≥80% common reference support. Report absolute `delta_QAT` and relative uplift only when baseline QAT exceeds the frozen epsilon. Confidence intervals crossing zero mean no clear improvement.

Never infer a model or Skill effect from one unmatched task. Use common anchors or a connected comparison network and report task, model, Skill, platform, judge, and run variation separately.

## Anti-gaming invariants

- Extra keywords, length, complexity language, acceptance splitting, Agent count, or commit count do not create value.
- Unknown never becomes zero through normalization.
- The same evidence cannot score multiple exclusive quality meanings.
- A final user repair cannot improve candidate-first-delivery DQI.
- A candidate cannot assert Skill activation; require platform or load evidence.
- A higher DQI cannot hide a critical gate failure.
