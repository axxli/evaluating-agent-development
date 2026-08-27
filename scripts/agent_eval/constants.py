SCHEMA_VERSION = "1.0.0"
SCORING_VERSION = "1.0.0"

COMPLEXITY_WEIGHTS = {
    "requirements_rules": 20,
    "modules_architecture": 20,
    "external_state_concurrency": 20,
    "non_functional_constraints": 15,
    "legacy_change_risk": 15,
    "verification_delivery": 10,
}

DQI_DIMENSION_WEIGHTS = {
    "functional": 30,
    "scope": 10,
    "robustness": 15,
    "standards": 10,
    "maintainability": 15,
    "tests": 10,
    "security": 5,
    "delivery": 5,
}

CORRECTION_WEIGHTS = {"minor": 1, "moderate": 3, "major": 8, "critical": 20}
CRITICAL_GATES = ("security", "data_integrity", "safety", "irreversible_action")
