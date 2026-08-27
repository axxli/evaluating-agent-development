import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from agent_eval.scoring import (  # noqa: E402
    calculate_complexity,
    calculate_dqi,
    calculate_pqi,
    calculate_qat,
    calculate_wcp,
)


class ScoringTests(unittest.TestCase):
    def fixture(self, name):
        return json.loads((ROOT / "tests" / "fixtures" / name).read_text())

    def test_complexity_uses_frozen_six_dimension_weights(self):
        result = calculate_complexity({
            "requirements_rules": 4,
            "modules_architecture": 3,
            "external_state_concurrency": 2,
            "non_functional_constraints": 1,
            "legacy_change_risk": 0,
            "verification_delivery": 4,
        })
        self.assertEqual(result["value"], 58.75)
        self.assertEqual(result["bin"], "40-60")
        self.assertFalse(result["used_as_score_multiplier"])

    def test_formal_dqi_requires_full_evidence_and_three_judge_families(self):
        result = calculate_dqi(self.fixture("formal-run.json")["quality"])
        self.assertEqual(result["status"], "FORMAL_DQI")
        self.assertEqual(result["value"], 84.0)

    def test_partial_dqi_is_bounded_not_renormalized(self):
        result = calculate_dqi(self.fixture("partial-run.json")["quality"])
        self.assertEqual(result["status"], "BOUNDED_DQI")
        self.assertIsNone(result["value"])
        self.assertEqual(result["lower_bound"], 80.0)
        self.assertEqual(result["upper_bound"], 85.0)
        self.assertIn("NO_FORMAL_DQI", result["warnings"])

    def test_critical_failure_forces_delivery_fail(self):
        result = calculate_dqi(self.fixture("critical-failure-run.json")["quality"])
        self.assertEqual(result["delivery_status"], "FAIL")
        self.assertIn("CRITICAL_GATE_FAILED", result["warnings"])

    def test_wcp_deduplicates_root_causes_and_uses_full_severity(self):
        result = calculate_wcp(self.fixture("corrections-run.json")["corrections"], 50)
        self.assertEqual(result["raw"], 11)
        self.assertEqual(result["rate"], 0.22)
        self.assertEqual(result["eligible_root_count"], 2)

    def test_proxy_effort_never_produces_formal_qat(self):
        result = calculate_qat(self.fixture("proxy-effort-run.json")["qat"])
        self.assertEqual(result["status"], "PROXY_QAT")
        self.assertIsNone(result["formal_value"])

    def test_user_actionable_pqi_excludes_agent_responsibility(self):
        result = calculate_pqi({
            "dimensions": [
                {"id": "goal", "weight": 60, "level": 1.0, "source_class": "user_actionable", "evidence_refs": ["turn:1#0:12"]},
                {"id": "repo_context", "weight": 20, "level": 0.0, "source_class": "agent_should_discover", "evidence_refs": ["repo:README"]},
                {"id": "provided_constraint", "weight": 20, "level": 0.0, "source_class": "agent_ignored_provided", "evidence_refs": ["turn:1#13:20"]}
            ],
            "judge_families": ["family-a", "family-b"],
            "input_capture_confidence": 1.0
        })
        self.assertEqual(result["user_actionable_value"], 100.0)


if __name__ == "__main__":
    unittest.main()
