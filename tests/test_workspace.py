import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from agent_eval.workspace import capture_workspace  # noqa: E402


class WorkspaceTests(unittest.TestCase):
    def test_capture_reports_dirty_paths_without_mutation(self):
        with tempfile.TemporaryDirectory() as raw:
            repo = Path(raw)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
            tracked = repo / "app.py"
            tracked.write_text("print('one')\n")
            subprocess.run(["git", "-C", str(repo), "add", "app.py"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "initial"], check=True)
            tracked.write_text("print('two')\n")
            before = tracked.read_bytes()
            snapshot = capture_workspace(repo)
            self.assertIn("app.py", snapshot["dirty_paths"])
            self.assertEqual(before, tracked.read_bytes())
            self.assertTrue(snapshot["head"])
            self.assertTrue(snapshot["snapshot_hash"])


if __name__ == "__main__":
    unittest.main()
