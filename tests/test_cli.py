import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "agent_eval.py"
FIXTURE = ROOT / "tests" / "fixtures" / "session-manifest.json"


class CliTests(unittest.TestCase):
    def test_doctor(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "doctor"], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("agent-eval", result.stdout)

    def test_evaluate_current_writes_summary(self):
        with tempfile.TemporaryDirectory() as raw:
            output = Path(raw) / "report"
            result = subprocess.run([
                sys.executable, str(SCRIPT), "evaluate-current",
                "--workspace", str(Path.cwd()),
                "--session-manifest", str(FIXTURE),
                "--output-dir", str(output),
            ], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads((output / "summary.json").read_text())
            self.assertEqual(payload["evaluation_status"], "COMPLETE")

    def test_validate_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as raw:
            invalid = Path(raw) / "invalid.json"
            invalid.write_text("not-json")
            result = subprocess.run([sys.executable, str(SCRIPT), "validate", str(invalid)], text=True, capture_output=True)
            self.assertNotEqual(result.returncode, 0)

    def test_correct_creates_new_manifest_and_preserves_original(self):
        with tempfile.TemporaryDirectory() as raw:
            source = Path(raw) / "manifest.json"
            corrected = Path(raw) / "manifest.corrected.json"
            original = json.loads(FIXTURE.read_text())
            source.write_text(json.dumps(original))
            result = subprocess.run([
                sys.executable, str(SCRIPT), "correct", str(source),
                "--human-active-minutes", "42",
                "--reason", "用户复核了主动工作时间",
                "--output", str(corrected),
            ], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(source.read_text()), original)
            updated = json.loads(corrected.read_text())
            self.assertEqual(updated["human_effort"]["human_active_minutes"], 42)
            self.assertEqual(updated["human_effort"]["human_effort_source"], "user_estimated")
            self.assertEqual(len(updated["manual_corrections"]), 1)
            self.assertEqual(updated["manual_corrections"][0]["previous_manifest_sha256"], __import__("hashlib").sha256(source.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
