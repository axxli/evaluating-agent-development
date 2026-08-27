import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import SCHEMA_VERSION, SCORING_VERSION
from .reports import evaluate_and_write
from .validation import EvaluationInputError


def _read_json(path):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, json.JSONDecodeError) as exc:
        raise EvaluationInputError(f"cannot read JSON {path}: {exc}") from exc


def build_parser():
    parser = argparse.ArgumentParser(prog="agent-eval", description="Evidence-gated AI coding-agent evaluation")
    sub = parser.add_subparsers(dest="command", required=True)
    evaluate = sub.add_parser("evaluate-current", help="evaluate the current coding task and write reports")
    evaluate.add_argument("--workspace", default=".")
    evaluate.add_argument("--session-manifest")
    evaluate.add_argument("--output-dir", default=".agent-eval/latest")
    evaluate.add_argument("--human-active-minutes", type=float)
    evaluate.add_argument("--judge-policy", choices=("auto", "required", "disabled"), default="auto")
    evaluate.add_argument("--format", choices=("all", "json", "markdown", "html"), default="all")
    validate = sub.add_parser("validate", help="validate that a manifest is readable JSON")
    validate.add_argument("manifest")
    correct = sub.add_parser("correct", help="append a human correction to a new manifest version")
    correct.add_argument("manifest")
    correct.add_argument("--output", required=True)
    correct.add_argument("--reason", required=True)
    correct.add_argument("--human-active-minutes", type=float)
    correct.add_argument("--correction-json", help="JSON file containing one correction root-cause record")
    sub.add_parser("doctor", help="show runtime and scoring versions")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "doctor":
            print(json.dumps({"tool": "agent-eval", "schema_version": SCHEMA_VERSION, "scoring_version": SCORING_VERSION, "python": sys.version.split()[0]}))
            return 0
        if args.command == "validate":
            value = _read_json(args.manifest)
            if not isinstance(value, dict):
                raise EvaluationInputError("manifest root: expected an object")
            print(json.dumps({"valid": True, "path": str(Path(args.manifest).resolve())}))
            return 0
        if args.command == "correct":
            source = Path(args.manifest).resolve()
            output = Path(args.output).resolve()
            if source == output:
                raise EvaluationInputError("correct: --output must differ from the source manifest to preserve history")
            manifest = _read_json(source)
            if not isinstance(manifest, dict):
                raise EvaluationInputError("manifest root: expected an object")
            changed_fields = []
            if args.human_active_minutes is not None:
                if args.human_active_minutes <= 0:
                    raise EvaluationInputError("correct: --human-active-minutes must be > 0")
                manifest.setdefault("human_effort", {}).update({
                    "human_active_minutes": args.human_active_minutes,
                    "human_effort_source": "user_estimated",
                    "human_effort_coverage": 1,
                    "human_effort_confidence": 0.8,
                })
                changed_fields.append("human_effort")
            if args.correction_json:
                correction = _read_json(args.correction_json)
                if not isinstance(correction, dict) or not correction.get("root_cause_id"):
                    raise EvaluationInputError("correct: correction JSON must be an object with root_cause_id")
                manifest.setdefault("corrections", []).append(correction)
                changed_fields.append("corrections")
            if not changed_fields:
                raise EvaluationInputError("correct: provide --human-active-minutes or --correction-json")
            previous_hash = hashlib.sha256(source.read_bytes()).hexdigest()
            manifest.setdefault("manual_corrections", []).append({
                "corrected_at": datetime.now(timezone.utc).isoformat(),
                "reason": args.reason,
                "changed_fields": changed_fields,
                "previous_manifest_sha256": previous_hash,
            })
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
            print(json.dumps({"corrected": True, "output": str(output), "previous_manifest_sha256": previous_hash}, ensure_ascii=False))
            return 0
        manifest = _read_json(args.session_manifest) if args.session_manifest else None
        if manifest is not None and args.human_active_minutes is not None:
            manifest.setdefault("human_effort", {}).update({
                "human_active_minutes": args.human_active_minutes,
                "human_effort_source": "user_estimated",
                "human_effort_coverage": 1,
                "human_effort_confidence": 0.8,
            })
        summary = evaluate_and_write(Path(args.workspace), Path(args.output_dir), manifest)
        compact = {key: summary[key] for key in ("evaluation_status", "candidate_delivery_status", "final_session_status", "metric_availability", "top_actions", "rewrite_readiness", "effectiveness_state", "evidence_bundle_id")}
        compact["summary_path"] = summary["report_paths"]["summary"]
        print(json.dumps(compact, ensure_ascii=False, indent=2))
        return 0
    except (EvaluationInputError, ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc), "recoverable": True}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
