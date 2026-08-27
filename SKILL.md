---
name: evaluating-agent-development
description: Quantitatively evaluates end-to-end AI coding-agent performance across models, Skills, tasks, and platforms using evidence-gated quality, user corrections, tokens, maintainability, complexity stratification, and independent cross-agent review. Use when evaluating the current coding session, comparing agent/model/Skill effectiveness, auditing development quality or prompt inputs, generating an agent-eval report, or improving personal AI development efficiency.
---

# Evaluating Agent Development

## Purpose

Optimize the user's own AI-assisted development workflow. Rankings are diagnostic; they are never the goal.

Evaluate one frozen user outcome from requirement through final delivery. Preserve separate candidate-first-delivery and final-session facts.

## Non-negotiable rules

1. The candidate Agent MUST NOT judge its own delivery or prompt quality.
2. Formal subjective quality requires at least three eligible judges from different model families, none from the candidate family. Fewer judges means `PROVISIONAL_JUDGES` and `NO_FORMAL_DQI`.
3. Missing or unobservable evidence stays `unknown`. Never convert it to zero, failure, pass, or an invented point score.
4. Complexity is frozen before inspecting candidate output. Use it for matching and stratification only; never multiply DQI, work units, QAT, or ranking scores by complexity.
5. Do not publish a mixed quality/cost total score. Lead with personal all-in QAT availability, human burden, quality gates, and next actions.
6. DQI is formal only with 100% applicable evidence, known critical acceptances, passing critical gates, frozen rules, and eligible judges. 90–<100% is bounded only.
7. Any verified critical security, data-integrity, safety, or irreversible-action failure forces delivery `FAIL` regardless of point total.
8. Count post-delivery candidate-attributed corrections by unique root cause at full severity. Scope changes and unspecified preferences do not count as candidate corrections.
9. Formal QAT accepts only `observed` or `user_estimated` human time with coverage ≥ 0.8 and confidence ≥ 0.7. Proxy QAT never enters uplift or ranking.
10. Prompt length, keyword count, acceptance-item count, or explicit Skill naming never earns points by itself.
11. Before suggesting input improvements, separate `user_actionable`, `agent_should_discover`, `agent_ignored_provided`, and `necessary_clarification`. Do not blame the user for the two Agent-responsibility classes.
12. Preserve bidirectional meaning. New or changed requirements, defaults, priorities, acceptance criteria, technical choices, compatibility, permissions, security rules, or non-goals require user confirmation.
13. A semantically safe rewrite is only `SEMANTIC_READY_TO_TRY`; it remains `HYPOTHESIS` until controlled evidence proves effectiveness.
14. Human corrections append new evidence and rebuild reports. Never silently rewrite frozen history.
15. A vague quality word such as “secure”, “fast”, or “maintainable” may be structured but MUST NOT be concretized into named mechanisms, numeric targets, mandatory test types, or new deliverables without evidence or confirmation. Put such ideas outside the executable prompt as hypotheses.
16. `DRAFT_WITH_PLACEHOLDERS` must contain visible placeholders rather than guessed values. `REQUIRES_USER_CONFIRMATION` must keep proposed normative clauses separate from the executable rewrite until confirmed.

## Command routing

Resolve this Skill's directory as `<skill-root>`.

Primary current-session command:

```bash
agent-eval evaluate-current --workspace <current-repo> --session-manifest <manifest.json>
```

Portable fallback:

```bash
python3 <skill-root>/scripts/agent_eval.py evaluate-current \
  --workspace <current-repo> \
  --session-manifest <manifest.json>
```

If a host cannot export the current conversation, create a session manifest from visible conversation evidence and cite turn identifiers. If the task boundary or original requirement cannot be recovered, run without a manifest; return `CURRENT_TASK_UNRESOLVED` and recovery actions, not a score.

Use `agent-eval doctor` for runtime diagnosis and `agent-eval validate <manifest>` before scoring externally supplied evidence. Append a reviewed human correction without overwriting history:

```bash
agent-eval correct <manifest.json> --output <corrected.json> \
  --reason "<evidence-backed reason>" --human-active-minutes <minutes>
```

Use `--correction-json <root-cause.json>` to append a reviewed correction root cause. Then rerun `evaluate-current` with the corrected manifest.

## Current-session workflow

Copy and maintain this checklist:

```text
Evaluation progress:
- [ ] 1. Freeze task boundary and candidate identity
- [ ] 2. Capture original input, first delivery, final session, workspace, usage, and corrections
- [ ] 3. Freeze pre-outcome complexity features
- [ ] 4. Run deterministic checks
- [ ] 5. Dispatch anonymized eligible non-candidate judges
- [ ] 6. Resolve disagreements without candidate self-judgment
- [ ] 7. Build and validate the session manifest
- [ ] 8. Run evaluate-current and inspect summary.json
- [ ] 9. Apply human corrections as appended evidence, then rebuild
- [ ] 10. Report personal-efficiency actions and evidence limits
```

For the exact collection and degradation flow, read [references/current-session-workflow.md](references/current-session-workflow.md) completely.

## Selecting references

- For any score, gate, correction, QAT, or cross-task comparison, read [references/scoring-standard.md](references/scoring-standard.md) completely.
- Before dispatching judges or accepting their output, read [references/judge-protocol.md](references/judge-protocol.md) completely.
- For prompt, keyword, rewrite, or Skill-trigger analysis, read [references/input-optimization.md](references/input-optimization.md) completely.
- For Codex CLI, Claude Code, Gemini CLI, GitHub Copilot CLI, OpenCode, Cursor, Devin, Kimi, Pi, Antigravity, Hermes, Factory Droid, or a generic CLI, read [references/platform-adapters.md](references/platform-adapters.md) completely.

Do not read unrelated references merely because they exist.

## Report interpretation

The command writes:

- `summary.json`: stable current-session contract and recovery actions.
- `score.json`: evidence, frozen workspace facts, and detailed metrics.
- `metrics.csv`: analysis-friendly metric rows.
- `report.md`: auditable narrative.
- `report.html`: local human-readable report.
- `rewrite-diff.json`: prompt rewrite semantics and confirmation state.

Review `summary.json` first. State clearly whether each metric is formal, bounded, provisional, contested, descriptive, proxy, or unavailable.

## User-facing conclusion order

1. What can be concluded now, with status and scope.
2. The largest avoidable human-effort or correction burden.
3. Quality risks, especially standards and maintainability.
4. One to three evidence-backed changes to the user's workflow or input.
5. What experiment would verify that those changes improve personal QAT without harming DQI or WCP.

Never imply that a longer prompt or a higher model rank automatically improves the user's effectiveness.
