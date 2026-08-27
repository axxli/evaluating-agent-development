import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from agent_eval.reports import evaluate_and_write  # noqa: E402


class ReportTests(unittest.TestCase):
    def test_complete_manifest_writes_stable_report_contract(self):
        manifest = json.loads((ROOT / "tests" / "fixtures" / "session-manifest.json").read_text())
        with tempfile.TemporaryDirectory() as raw:
            out = Path(raw)
            summary = evaluate_and_write(Path.cwd(), out, manifest)
            expected = {"summary.json", "score.json", "metrics.csv", "report.md", "report.html", "rewrite-diff.json"}
            self.assertEqual(expected, {path.name for path in out.iterdir()})
            self.assertEqual(summary["evaluation_status"], "COMPLETE")
            self.assertEqual(summary["metric_availability"]["dqi"], "FORMAL_DQI")
            self.assertIn("personal_all_in_qat", summary["metric_availability"])
            self.assertEqual(summary["metric_availability"]["usage"], "observed")
            self.assertEqual(summary["agent_configuration"]["platform"], "codex-cli")
            score = json.loads((out / "score.json").read_text())
            self.assertEqual(score["metrics"]["usage"]["total_tokens"], 13000)
            self.assertTrue(summary["evidence_bundle_id"])

    def test_missing_task_manifest_fails_closed(self):
        with tempfile.TemporaryDirectory() as raw:
            summary = evaluate_and_write(Path.cwd(), Path(raw), None)
            self.assertEqual(summary["evaluation_status"], "INCOMPLETE")
            self.assertIn("CURRENT_TASK_UNRESOLVED", summary["warnings"])
            self.assertEqual(summary["metric_availability"]["dqi"], "unavailable")


if __name__ == "__main__":
    unittest.main()
