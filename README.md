# Evaluating Agent Development / AI Agent 开发效能评估

## English

### Purpose

`evaluating-agent-development` evaluates end-to-end AI coding-agent performance across models, Skills, tasks, and platforms. It focuses on delivery quality, user correction burden, token usage, human effort, maintainability, code standards, and personal AI development effectiveness.

The candidate Agent never supplies its own formal quality judgment. Missing evidence remains unknown instead of being converted into a score.

### Installation

Install the complete directory under the user-level Skill directory for the target runtime:

| Runtime | User Skill directory |
|---|---|
| Codex | `~/.codex/skills/evaluating-agent-development` |
| Claude Code | `~/.claude/skills/evaluating-agent-development` |
| Pi | `~/.pi/agent/skills/evaluating-agent-development` |

Install the optional `agent-eval` launcher on `PATH` when command-line access is required. Start a new runtime session after installation so the Skill catalog is refreshed.

### Quick start

Ask the runtime to use the Skill for the current coding task. In Codex, invoke `$evaluating-agent-development`; in Claude Code, invoke `/evaluating-agent-development`. Pi discovers the user-level Skill automatically or can load it explicitly:

```bash
pi --skill ~/.pi/agent/skills/evaluating-agent-development \
  "Evaluate the current coding task"
```

Run the deterministic report command with an evidence manifest:

```bash
agent-eval evaluate-current \
  --workspace <repository> \
  --session-manifest <manifest.json>
```

Append a reviewed human correction without overwriting the original manifest:

```bash
agent-eval correct <manifest.json> \
  --output <corrected.json> \
  --reason "Reviewed correction" \
  --human-active-minutes <minutes>
```

### Outputs

- `summary.json`: stable status, availability, actions, and report paths.
- `score.json`: detailed evidence and metric results.
- `metrics.csv`: analysis-friendly metrics.
- `report.md` and `report.html`: human-readable reports.
- `rewrite-diff.json`: prompt rewrite meaning and confirmation status.

### Platform support

The Skill has native workflow guidance for Codex CLI/App, Claude Code, Gemini CLI, GitHub Copilot CLI, and OpenCode. Cursor, Devin, Kimi, Pi, Antigravity, Hermes, Factory Droid, and other agents can use the normalized generic manifest.

Automatic telemetry availability varies by platform and version. Every adapter must label fields as observed, derived, user-estimated, proxy, unobservable, or missing.

### Evidence boundaries

Formal DQI requires complete applicable evidence, known critical checks, frozen rules, and at least three eligible non-candidate judge families for subjective items. Complexity is used for matching and stratification, never as a score multiplier. Formal QAT requires reliable observed or user-estimated human time. Unmatched single tasks cannot prove that one model or Skill is superior.

See `SKILL.md` for routing and the English files under `references/` for the full scoring, judging, prompt optimization, session, and platform rules.

## 简体中文

### 用途

`evaluating-agent-development` 用于评估 AI 编程代理从需求到最终交付的端到端表现，支持跨模型、Skill、任务和平台分析。核心指标包括交付质量、用户纠错负担、Token 消耗、人工投入、代码规范、可维护性和个人 AI 开发效能。

候选代理不能为自己的交付提供正式质量评分。证据缺失时保持“未知”，不会被转换为零分或虚构分数。

### 安装

将完整目录安装到对应运行时的用户级 Skill 目录：

| 运行时 | 用户级 Skill 目录 |
|---|---|
| Codex | `~/.codex/skills/evaluating-agent-development` |
| Claude Code | `~/.claude/skills/evaluating-agent-development` |
| Pi | `~/.pi/agent/skills/evaluating-agent-development` |

如需使用命令行入口，请确保可选的 `agent-eval` 启动器位于 `PATH` 中。安装后启动新会话，使运行时重新加载 Skill 列表。

### 快速开始

在 Codex 中调用 `$evaluating-agent-development`，在 Claude Code 中调用 `/evaluating-agent-development`。Pi 会自动发现用户级 Skill，也可以显式加载：

```bash
pi --skill ~/.pi/agent/skills/evaluating-agent-development \
  "评估当前代码开发任务"
```

使用证据清单生成确定性报告：

```bash
agent-eval evaluate-current \
  --workspace <代码仓库> \
  --session-manifest <会话清单.json>
```

追加人工复核结果并保留原始清单：

```bash
agent-eval correct <会话清单.json> \
  --output <修正后清单.json> \
  --reason "人工复核原因" \
  --human-active-minutes <分钟数>
```

### 输出

- `summary.json`：稳定的状态、指标可用性、行动建议和报告路径。
- `score.json`：完整证据和指标结果。
- `metrics.csv`：便于统计分析的指标数据。
- `report.md` 与 `report.html`：便于阅读和归档的报告。
- `rewrite-diff.json`：输入改写的语义变化与确认状态。

### 平台支持

Skill 为 Codex CLI/App、Claude Code、Gemini CLI、GitHub Copilot CLI 和 OpenCode 提供原生工作流说明。Cursor、Devin、Kimi、Pi、Antigravity、Hermes、Factory Droid 及其他代理可以使用统一的通用证据清单。

不同平台和版本可提供的遥测数据不同。所有字段都必须标明为直接观测、推导、用户估算、代理指标、不可观测或缺失。

### 证据边界

正式 DQI 要求全部适用证据完整、关键检查已知、评分规则已冻结，并且主观项目至少由三个合格且不同模型家族的非候选代理评审。复杂度只用于匹配和分层，不能直接放大分数。正式 QAT 必须使用可靠的直接观测或用户确认人工时间。两个不匹配的单次任务不能证明某个模型或 Skill 更优。

执行入口和文档路由请参阅 `SKILL.md`；完整评分、互评、输入优化、会话和平台规则位于英文 `references/` 文档中。
