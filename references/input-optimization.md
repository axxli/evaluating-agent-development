# Input and prompt optimization

## Contents

- Root objective
- Responsibility classification
- Evidence-bound concept analysis
- Meaning-preserving rewrite
- Effect validation

## Root objective

Improve the user's personal all-in QAT while maintaining quality and correction non-inferiority. A prettier, longer, or more technical prompt is not success.

## Responsibility classification

Classify every alleged input gap before deducting PQI or recommending more user text:

- `user_actionable`: the user knew it, it could not be safely discovered, and supplying it would materially reduce risk.
- `necessary_clarification`: a real user choice is required.
- `agent_should_discover`: repository, docs, tools, errors, or safe inspection can reveal it.
- `agent_ignored_provided`: it was already supplied or attached.
- `scope_change`: it appeared only after the frozen task.

Every classification cites input spans and discoverability evidence. The last three do not become “you should write this next time” advice. Avoidable clarification is an Agent/process cost.

## Evidence-bound concept analysis

Treat keywords as semantic concept clusters, not literal tokens. A useful concept must bind to at least one frozen requirement span, repository entity, error, acceptance criterion, permission boundary, or Skill trigger clause.

Mark concepts as `present_relevant`, `missing_recommended`, `missing_optional`, `redundant`, `ambiguous`, `conflicting`, `unsupported`, or `routing_signal`. Synonyms count once. Unsupported terms and keyword stuffing never earn PQI.

For each recommendation report expected benefit, semantic risk, added input tokens, responsibility class, evidence refs, and how the effect will be tested. Recommend no change when net expected value is not positive.

## Meaning-preserving rewrite

Construct the smallest rewrite that preserves both directions of entailment:

- every normative statement in the rewrite must be supported by the original requirement or confirmed context;
- every normative original statement must remain represented in the rewrite.

Create a field-level diff. Any added or changed requirement, default, priority, acceptance criterion, technical choice, compatibility target, permission, security rule, or non-goal goes into `requires_user_confirmation`; do not place it in a ready-to-use prompt.

Do not expand vague quality goals into a standard checklist by default. For example, “secure login” does not itself authorize MFA, lockout, JWT, a specific password hash, CSRF controls, audit logs, mandatory security test suites, or compliance requirements. Those may be evidence-bound repository discoveries or separately labeled hypotheses, but they cannot appear as implementation requirements before confirmation. Likewise, “fast” does not supply a latency target or authorize caching, and “maintainable” does not create new documentation or observability deliverables.

Process instructions such as “inspect the existing repository conventions first” are allowed when they do not alter product behavior. The executable rewrite should contain only supported normative clauses. Place every unconfirmed candidate clause in a separate review list with source, expected benefit, risk, and a yes/no question.

Use these independent statuses:

- `rewrite_readiness`: `NO_CHANGE_RECOMMENDED`, `DRAFT_WITH_PLACEHOLDERS`, `REQUIRES_USER_CONFIRMATION`, `SEMANTIC_READY_TO_TRY`.
- `effectiveness_state`: `NOT_APPLICABLE`, `HYPOTHESIS`, `INCONCLUSIVE`, `INEFFECTIVE`, `EFFECTIVE_FOR_SCOPE`.

`SEMANTIC_READY_TO_TRY` never implies effectiveness. Without a controlled comparison, use `HYPOTHESIS`.

`DRAFT_WITH_PLACEHOLDERS` uses explicit tokens such as `[TO_CONFIRM: performance target]`; never fill them with guessed mechanisms or thresholds. `REQUIRES_USER_CONFIRMATION` means the safe executable portion and the proposed additions are separate—do not provide one merged prompt that an Agent could execute prematurely.

## Effect validation

Pre-register a matched cohort or paired tasks with the same task type, complexity stratum, language, domain, model, Skill, platform, correction window, and capture method. Compare DQI, first-pass acceptance, WCP, human minutes, tokens/cost, and variance.

Promote a rewrite to `EFFECTIVE_FOR_SCOPE` only when quality is non-inferior, WCP is non-inferior, and the chosen personal-efficiency metric improves with an appropriate confidence interval. Count prompt-writing time in human minutes.

If prompts grow while DQI, WCP, necessary clarification, and human time do not improve, retire the strategy. Optimize stable concept templates and discovery behavior, not keyword volume.
