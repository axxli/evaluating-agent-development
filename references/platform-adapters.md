# Platform adapters and capability degradation

## Contents

- Common contract
- Native targets
- Compatible targets
- Capability rules

## Common contract

Normalize every platform to events for session, user/assistant turns, tool calls/results, usage, Skill assignment/load/activation, workspace snapshots, candidate delivery, corrections, and final state. Preserve native IDs and raw references.

An adapter reports each field as `observed`, `derived`, `user_estimated`, `proxy`, `unobservable`, or `missing`, plus adapter/platform version. Never claim a capability merely because another version once supported it.

## Native targets

| Platform | Preferred evidence | Frequent degradation |
|---|---|---|
| Codex CLI/App | Current task transcript, tool events, Git/worktree, model/usage metadata, Skill metadata | Exact token/cost or Skill activation may be unavailable to a local script |
| Claude Code | Session transcript, hooks/events, tool results, usage, Skill load evidence, Git | Model-family-independent judges require external families |
| Gemini CLI | Conversation/tool logs, Git, usage when exposed, extension/Skill evidence | Cache/cost and activation semantics vary by version |
| GitHub Copilot CLI | CLI interaction logs, GitHub/Git evidence, tool output | Full session and token accounting may be limited |
| OpenCode | Session/event exports, provider/model, tool calls, Git, token fields when exposed | Provider plugins produce uneven schemas |

Discover capabilities at runtime with read-only version/help checks and environment-provided exports. Do not scrape private stores when an official export exists.

## Compatible targets

Cursor, Devin, Kimi, Pi, Antigravity, Hermes, Factory Droid, and other agents use the generic manifest adapter until a verified native mapping exists. A generic adapter can still evaluate deterministic workspace evidence and user-supplied session facts.

Required generic fields:

- platform and version;
- candidate model and model family if known;
- original requirement text and task boundary;
- first-delivery and final revisions when recoverable;
- test/check evidence;
- user corrections and human effort;
- usage telemetry with source classification;
- Skill assigned/available/loaded/activated states without inference.

## Capability rules

- No user turn export → PQI, clarification, and WCP unavailable.
- No usage → token and cost unavailable; do not estimate from output length unless explicitly labeled proxy.
- No Skill event → only assigned/available is reportable; never claim activation or trigger causality.
- No baseline → change-induced maintainability and formal DQI unavailable.
- No candidate-first snapshot → candidate DQI unavailable even when final code is excellent.
- No independent model families → deterministic checks continue, subjective points stay unknown.

Maintain platform/version fixture tests before upgrading a capability from derived/unobservable to observed. Comparisons must either use the same capture method or stratify by capture method.
