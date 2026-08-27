# Current-session evaluation workflow

## Contents

- Resolve task boundary
- Capture evidence
- Judge and score
- Degrade safely
- Apply human corrections

## Resolve task boundary

Choose the most recent user outcome that requested code creation or change. Include its requirement turns, candidate work, first user-visible delivery, later corrections, and final state. Exclude unrelated earlier tasks and Agent-created plan subdivisions.

Prefer, in order:

1. Host-exported current conversation and tool events.
2. Platform session logs with stable turn IDs.
3. An explicit session manifest created during the task.
4. Retrospective visible conversation plus Git history/diff.

If only a Git diff is available and no requirement text or task manifest exists, mark `CURRENT_TASK_UNRESOLVED`. Do not infer requirements from final code.

## Capture evidence

Create a manifest using `assets/session-manifest.example.json`. Cite rather than duplicate sensitive raw content when possible.

Capture:

- original input and all requirement-affecting turns;
- candidate Agent/model family, platform, assigned/loaded/activated Skills;
- first-delivery revision/hash and final-session revision/hash separately;
- baseline repository and current workspace snapshot;
- frozen acceptance, quality rubric, complexity features, and correction window;
- deterministic commands, exit codes, outputs, and evidence paths;
- usage tokens, cache tokens, tool calls, latency, retries, and cost when observable;
- user clarification, review, correction, manual coding, and waiting intervals;
- post-delivery correction root causes and maturity;
- independent judge records and arbitration.

Strip secrets, credentials, private keys, access tokens, and unnecessary personal data. Hash or reference large artifacts.

## Judge and score

1. Freeze the manifest inputs before inspecting candidate outcome where required.
2. Run project-native tests, lint, type checks, builds, security checks, and acceptance checks when authorized.
3. Read `references/judge-protocol.md` and dispatch independent blind judges.
4. Validate judge eligibility and evidence coverage.
5. Run:

```bash
agent-eval validate <manifest.json>
agent-eval evaluate-current --workspace <repo> --session-manifest <manifest.json>
```

6. Inspect `summary.json`, then `score.json`. Never promote a partial metric in prose.

The included CLI deterministically computes only evidence already present in the manifest. It does not secretly call an LLM or pretend that a missing judge exists. The Skill host is responsible for independent judge orchestration.

## Degrade safely

| Missing capability/evidence | Required result |
|---|---|
| Requirement/task boundary | `CURRENT_TASK_UNRESOLVED`; no task scores |
| First delivery snapshot | Candidate DQI and first-pass unavailable |
| User turns | PQI, clarification, and WCP unavailable |
| Usage telemetry | Tokens/cost unavailable |
| Skill activation event | Report assigned/available only |
| Reliable baseline repository | Maintainability and formal DQI unavailable |
| Three eligible judge families | `PROVISIONAL_JUDGES`, `NO_FORMAL_DQI` |
| Reliable human time | proxy QAT or unavailable; no uplift |
| Frozen L1 personal baseline | descriptive current QAT only; no formal uplift |

`judge-policy=auto` completes deterministic reporting when judges are unavailable. `required` should stop at judge selection with a recoverable error. `disabled` explicitly leaves subjective fields unknown.

## Apply human corrections

Human review can correct classification, evidence mapping, time, acceptance applicability, judge eligibility, or task boundary. Apply changes as new events or a new manifest version:

- preserve previous manifest hash and report bundle;
- state who corrected what, why, and which evidence supports it;
- reopen affected DQI/WCP/PQI fields;
- regenerate all reports from one canonical manifest;
- never overwrite candidate-first-delivery history with final repairs.

Use `agent-eval correct` to create a new manifest version for reviewed human time or a correction root-cause JSON. The command refuses in-place overwrite, stores the previous manifest SHA-256 and reason, and leaves the original untouched. Rerun `validate` plus `evaluate-current`; keep both evidence bundle IDs in the audit trail.
