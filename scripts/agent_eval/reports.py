import csv
import hashlib
import html
import json
from datetime import datetime, timezone
from pathlib import Path

from .constants import SCHEMA_VERSION, SCORING_VERSION
from .scoring import calculate_complexity, calculate_dqi, calculate_pqi, calculate_qat, calculate_wcp
from .workspace import capture_workspace


REPORT_NAMES = ("summary.json", "score.json", "metrics.csv", "report.md", "report.html", "rewrite-diff.json")


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def _unknown_summary(workspace_snapshot, output_dir):
    paths = {name.removesuffix(Path(name).suffix).replace("-", "_"): str((output_dir / name).resolve()) for name in REPORT_NAMES}
    return {
        "schema_version": SCHEMA_VERSION,
        "scoring_version": SCORING_VERSION,
        "evaluation_status": "INCOMPLETE",
        "candidate_delivery_status": "UNKNOWN",
        "final_session_status": "UNKNOWN",
        "personal_outcome_status": "UNKNOWN",
        "metric_availability": {"complexity": "unavailable", "dqi": "unavailable", "pqi": "unavailable", "wcp": "unavailable", "usage": "unavailable", "candidate_conditional_qat": "unavailable", "personal_all_in_qat": "unavailable"},
        "agent_configuration": {"agent": None, "model": None, "model_family": None, "platform": None, "skills": []},
        "top_actions": ["提供当前任务的原始 requirement_text 或 session manifest", "保留首次交付快照、测试结果和非候选裁判证据", "补充可靠人工投入与 Token 记录"],
        "rewrite_readiness": "DRAFT_WITH_PLACEHOLDERS",
        "effectiveness_state": "HYPOTHESIS",
        "warnings": ["CURRENT_TASK_UNRESOLVED", "NO_FORMAL_DQI", "NO_FORMAL_QAT"],
        "recoverable_actions": ["使用 --session-manifest 传入当前任务证据清单"],
        "report_paths": paths,
        "evidence_bundle_id": hashlib.sha256(_canonical(workspace_snapshot).encode()).hexdigest(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def evaluate_manifest(workspace, manifest):
    snapshot = capture_workspace(workspace)
    if not manifest or not isinstance(manifest.get("task"), dict) or not manifest["task"].get("requirement_text"):
        return _unknown_summary(snapshot, Path(".")), {"workspace": snapshot, "manifest": manifest, "metrics": {}}

    warnings = []
    metrics = {}
    if manifest.get("complexity_features"):
        metrics["complexity"] = calculate_complexity(manifest["complexity_features"])

    candidate = manifest.get("candidate", {})
    snapshot_available = candidate.get("delivery_snapshot_available") is True
    if manifest.get("quality") and snapshot_available:
        metrics["dqi"] = calculate_dqi(manifest["quality"])
        warnings.extend(metrics["dqi"]["warnings"])
    else:
        metrics["dqi"] = {"status": "unavailable", "value": None, "warnings": ["CANDIDATE_DELIVERY_UNRECOVERABLE", "NO_FORMAL_DQI"]}
        warnings.extend(metrics["dqi"]["warnings"])

    metrics["wcp"] = calculate_wcp(
        manifest.get("corrections", []),
        manifest.get("total_frozen_applicable_acceptance_weight", 0),
    )

    prompt = manifest.get("prompt", {})
    if prompt.get("dimensions"):
        metrics["pqi"] = calculate_pqi(prompt)
    else:
        metrics["pqi"] = {"status": "unavailable", "user_actionable_value": None}

    dqi_value = metrics["dqi"].get("value")
    effort = manifest.get("human_effort", {})
    qat_input = dict(effort)
    qat_input.update({"dqi": dqi_value, "delivery_status": metrics["dqi"].get("delivery_status", candidate.get("delivery_status", "UNKNOWN"))})
    metrics["candidate_conditional_qat"] = calculate_qat(qat_input)
    metrics["personal_all_in_qat"] = dict(metrics["candidate_conditional_qat"])
    if metrics["personal_all_in_qat"]["status"] != "FORMAL_QAT":
        warnings.append("NO_FORMAL_QAT")

    usage = manifest.get("usage", {})
    input_tokens = usage.get("input_tokens")
    output_tokens = usage.get("output_tokens")
    usage_observed = isinstance(input_tokens, int) and isinstance(output_tokens, int)
    metrics["usage"] = {
        "status": "observed" if usage_observed else usage.get("source", "unavailable"),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cached_tokens": usage.get("cached_tokens"),
        "total_tokens": input_tokens + output_tokens if usage_observed else None,
        "cost": usage.get("cost"),
    }

    bundle_source = {"manifest": manifest, "workspace": snapshot}
    bundle_id = hashlib.sha256(_canonical(bundle_source).encode()).hexdigest()
    status = "COMPLETE" if metrics["dqi"].get("status") == "FORMAL_DQI" else "PARTIAL"
    summary = {
        "schema_version": SCHEMA_VERSION,
        "scoring_version": SCORING_VERSION,
        "evaluation_status": status,
        "candidate_delivery_status": candidate.get("delivery_status", "UNKNOWN"),
        "final_session_status": manifest.get("final_session_status", candidate.get("delivery_status", "UNKNOWN")),
        "personal_outcome_status": manifest.get("personal_outcome_status", "DELIVERED" if candidate.get("delivery_status") in {"PASS", "FAIL"} else "UNKNOWN"),
        "metric_availability": {
            "complexity": metrics.get("complexity", {}).get("availability", "unavailable"),
            "dqi": metrics["dqi"]["status"],
            "pqi": metrics["pqi"]["status"],
            "wcp": metrics["wcp"]["status"],
            "usage": metrics["usage"]["status"],
            "candidate_conditional_qat": metrics["candidate_conditional_qat"]["status"],
            "personal_all_in_qat": metrics["personal_all_in_qat"]["status"],
        },
        "agent_configuration": {
            "agent": candidate.get("agent"),
            "model": candidate.get("model"),
            "model_family": candidate.get("model_family"),
            "platform": candidate.get("platform"),
            "skills": candidate.get("skills", []),
        },
        "top_actions": _top_actions(metrics, warnings),
        "rewrite_readiness": prompt.get("rewrite_readiness", "DRAFT_WITH_PLACEHOLDERS"),
        "effectiveness_state": prompt.get("effectiveness_state", "HYPOTHESIS"),
        "warnings": list(dict.fromkeys(warnings)),
        "recoverable_actions": [],
        "report_paths": {},
        "evidence_bundle_id": bundle_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return summary, {"workspace": snapshot, "manifest": manifest, "metrics": metrics}


def _top_actions(metrics, warnings):
    actions = []
    if "NO_FORMAL_DQI" in warnings:
        actions.append("补齐 100% 适用质量证据与三个不同非候选裁判家族")
    if "NO_FORMAL_QAT" in warnings:
        actions.append("记录 observed 或 user_estimated 人工时间，覆盖度至少 0.8、置信度至少 0.7")
    if metrics.get("wcp", {}).get("raw", 0) > 0:
        actions.append("优先消除高严重度、去重后的用户纠错根因")
    if not actions:
        actions.append("将本次结果纳入同任务类型和复杂度分层的个人基线")
    return actions[:3]


def evaluate_and_write(workspace, output_dir, manifest=None):
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    summary, detail = evaluate_manifest(workspace, manifest)
    paths = {name.removesuffix(Path(name).suffix).replace("-", "_"): str((output_dir / name).resolve()) for name in REPORT_NAMES}
    summary["report_paths"] = paths

    rewrite = {
        "rewrite_readiness": summary["rewrite_readiness"],
        "effectiveness_state": summary["effectiveness_state"],
        "original": (manifest or {}).get("prompt", {}).get("initial_text"),
        "proposed": (manifest or {}).get("prompt", {}).get("proposed_text"),
        "changes": (manifest or {}).get("prompt", {}).get("rewrite_changes", []),
        "requires_user_confirmation": (manifest or {}).get("prompt", {}).get("requires_user_confirmation", []),
    }
    score = {"schema_version": SCHEMA_VERSION, "scoring_version": SCORING_VERSION, **detail}
    _write_json(output_dir / "summary.json", summary)
    _write_json(output_dir / "score.json", score)
    _write_json(output_dir / "rewrite-diff.json", rewrite)

    with (output_dir / "metrics.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "status", "value", "lower_bound", "upper_bound"])
        for name, metric in detail["metrics"].items():
            writer.writerow([name, metric.get("status", metric.get("availability")), metric.get("value", metric.get("formal_value", metric.get("raw", metric.get("total_tokens")))), metric.get("lower_bound"), metric.get("upper_bound")])

    markdown = _markdown_report(summary, detail)
    (output_dir / "report.md").write_text(markdown)
    (output_dir / "report.html").write_text(_html_report(summary, markdown))
    return summary


def _markdown_report(summary, detail):
    metrics = detail["metrics"]
    lines = [
        "# AI Agent 端到端开发评估",
        "",
        f"- 评估状态：{summary['evaluation_status']}",
        f"- 候选交付状态：{summary['candidate_delivery_status']}",
        f"- 最终会话状态：{summary['final_session_status']}",
        f"- Agent / 模型 / 平台：{summary['agent_configuration']['agent']} / {summary['agent_configuration']['model']} / {summary['agent_configuration']['platform']}",
        f"- Skills：{summary['agent_configuration']['skills']}",
        f"- 证据包：`{summary['evidence_bundle_id']}`",
        "",
        "## 核心指标",
        "",
    ]
    for name, metric in metrics.items():
        value = metric.get("value", metric.get("formal_value", metric.get("raw", metric.get("total_tokens", "unavailable"))))
        lines.append(f"- {name}: {metric.get('status', metric.get('availability'))} / {value}")
    lines.extend(["", "## 提高个人 AI 效能的下一步", ""])
    lines.extend(f"{index}. {action}" for index, action in enumerate(summary["top_actions"], 1))
    lines.extend(["", "## 解释边界", "", "复杂度只用于匹配与分层，不直接放大 DQI 或 QAT。未知证据保持 unknown；候选 Agent 不得自评。", ""])
    return "\n".join(lines)


def _html_report(summary, markdown):
    body = html.escape(markdown)
    title = html.escape(f"Agent Eval · {summary['evaluation_status']}")
    return f"<!doctype html><html lang=\"zh-CN\"><meta charset=\"utf-8\"><title>{title}</title><style>body{{max-width:960px;margin:40px auto;padding:0 24px;font:16px/1.65 system-ui;color:#18212f}}pre{{white-space:pre-wrap;background:#f5f7fa;padding:24px;border-radius:12px}}</style><h1>{title}</h1><pre>{body}</pre></html>\n"
