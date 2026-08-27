from .constants import COMPLEXITY_WEIGHTS, CORRECTION_WEIGHTS, CRITICAL_GATES
from .validation import EvaluationInputError, require_list, require_mapping, require_number


def calculate_complexity(levels):
    require_mapping(levels, "complexity")
    missing = [name for name in COMPLEXITY_WEIGHTS if name not in levels]
    if missing:
        raise EvaluationInputError(f"complexity: missing dimensions: {', '.join(missing)}")
    value = 0.0
    for name, weight in COMPLEXITY_WEIGHTS.items():
        level = require_number(levels[name], f"complexity.{name}", 0, 4)
        value += weight * level / 4
    value = round(value, 2)
    if value <= 20:
        bin_name = "0-20"
    elif value <= 40:
        bin_name = "20-40"
    elif value <= 60:
        bin_name = "40-60"
    elif value <= 80:
        bin_name = "60-80"
    else:
        bin_name = "80-100"
    return {
        "value": value,
        "bin": bin_name,
        "availability": "available",
        "used_as_score_multiplier": False,
        "weights": dict(COMPLEXITY_WEIGHTS),
    }


def calculate_dqi(quality):
    require_mapping(quality, "quality")
    applicable = require_number(quality.get("applicable_weight"), "quality.applicable_weight", 0, 100)
    scorable = require_number(quality.get("scorable_weight"), "quality.scorable_weight", 0, applicable)
    earned = require_number(quality.get("earned_points"), "quality.earned_points", 0, scorable)
    observed = None if scorable == 0 else round(100 * earned / scorable, 2)
    lower = round(earned, 2)
    upper = round(earned + applicable - scorable, 2)
    warnings = []

    gates = require_mapping(quality.get("critical_gates", {}), "quality.critical_gates")
    critical_failed = any(gates.get(name) is False for name in CRITICAL_GATES)
    critical_unknown = any(gates.get(name) is not True for name in CRITICAL_GATES)
    if critical_failed:
        warnings.append("CRITICAL_GATE_FAILED")

    candidate_family = quality.get("candidate_model_family")
    judge_families = {
        family for family in require_list(quality.get("judge_families", []), "quality.judge_families")
        if family and family != candidate_family
    }
    judges_ok = len(judge_families) >= 3
    if not judges_ok:
        warnings.append("PROVISIONAL_JUDGES")

    coverage = require_mapping(quality.get("dimension_coverage", {}), "quality.dimension_coverage")
    coverage_ok = bool(coverage) and all(
        require_number(value, f"quality.dimension_coverage.{name}", 0, 1) >= 0.8
        for name, value in coverage.items()
    )
    frozen = quality.get("frozen") is True
    critical_acceptance_known = quality.get("critical_acceptance_unknown") is False

    formal = (
        applicable == 100
        and scorable == 100
        and judges_ok
        and frozen
        and critical_acceptance_known
        and not critical_unknown
        and not critical_failed
    )
    if formal:
        status = "FORMAL_DQI"
        value = round(earned, 2)
    elif scorable >= 90 and scorable < applicable and coverage_ok and judges_ok and frozen and not critical_unknown:
        status = "BOUNDED_DQI"
        value = None
        warnings.append("NO_FORMAL_DQI")
    else:
        status = "PARTIAL_TELEMETRY"
        value = None
        warnings.append("NO_FORMAL_DQI")

    return {
        "status": status,
        "value": value,
        "observed_score": observed,
        "lower_bound": lower,
        "upper_bound": upper,
        "applicable_weight": applicable,
        "scorable_weight": scorable,
        "judge_family_count": len(judge_families),
        "delivery_status": "FAIL" if critical_failed else quality.get("delivery_status", "PASS"),
        "warnings": list(dict.fromkeys(warnings)),
    }


def calculate_wcp(corrections, total_frozen_applicable_acceptance_weight):
    require_list(corrections, "corrections")
    denominator = require_number(
        total_frozen_applicable_acceptance_weight,
        "total_frozen_applicable_acceptance_weight",
        0,
    )
    eligible = {}
    contested = False
    for index, item in enumerate(corrections):
        require_mapping(item, f"corrections[{index}]")
        if not (
            item.get("root_cause_id")
            and item.get("detected_after_delivery") is True
            and item.get("in_window") is True
            and item.get("maturity_status") == "mature"
            and item.get("attribution") == "candidate"
            and item.get("severity") in CORRECTION_WEIGHTS
            and not item.get("duplicate_of_root_cause_id")
        ):
            continue
        root_id = item["root_cause_id"]
        weight = CORRECTION_WEIGHTS[item["severity"]]
        eligible[root_id] = max(weight, eligible.get(root_id, 0))
        if item.get("attribution_confidence", 1) < 0.7:
            contested = True
    raw = sum(eligible.values())
    return {
        "raw": raw,
        "rate": round(raw / max(1.0, denominator), 6),
        "eligible_root_count": len(eligible),
        "status": "CONTESTED" if contested else "FORMAL",
        "maturity_status": "mature",
    }


def calculate_pqi(data):
    require_mapping(data, "pqi")
    dimensions = require_list(data.get("dimensions", []), "pqi.dimensions")
    included = []
    for index, dimension in enumerate(dimensions):
        require_mapping(dimension, f"pqi.dimensions[{index}]")
        weight = require_number(dimension.get("weight"), f"pqi.dimensions[{index}].weight", 0)
        level = require_number(dimension.get("level"), f"pqi.dimensions[{index}].level", 0, 1)
        if dimension.get("source_class") in {"agent_should_discover", "agent_ignored_provided"}:
            continue
        if not dimension.get("evidence_refs"):
            continue
        included.append((weight, level))
    total_weight = sum(weight for weight, _ in included)
    actionable = None if total_weight == 0 else round(
        100 * sum(weight * level for weight, level in included) / total_weight,
        2,
    )
    families = set(data.get("judge_families", []))
    confidence = require_number(data.get("input_capture_confidence", 0), "pqi.input_capture_confidence", 0, 1)
    contested = len(families) < 2 or confidence < 0.9
    return {
        "user_actionable_value": None if contested else actionable,
        "observed_user_actionable_value": actionable,
        "status": "CONTESTED_PQI" if contested else "FORMAL_PQI",
        "excluded_agent_responsibility": len(dimensions) - len(included),
    }


def calculate_qat(data):
    require_mapping(data, "qat")
    minutes = require_number(data.get("human_active_minutes"), "qat.human_active_minutes", 0)
    if minutes <= 0:
        return {"status": "NO_FORMAL_QAT", "formal_value": None, "proxy_value": None}
    dqi = data.get("dqi")
    delivery_status = data.get("delivery_status")
    if delivery_status == "PASS" and dqi is not None:
        units = require_number(dqi, "qat.dqi", 0, 100) / 100
    elif delivery_status in {"FAIL", "NOT_DELIVERED"}:
        units = 0.0
    else:
        return {"status": "NO_FORMAL_QAT", "formal_value": None, "proxy_value": None}
    value = round(units / (minutes / 60), 6)
    source = data.get("human_effort_source")
    coverage = require_number(data.get("human_effort_coverage", 0), "qat.human_effort_coverage", 0, 1)
    confidence = require_number(data.get("human_effort_confidence", 0), "qat.human_effort_confidence", 0, 1)
    if source in {"observed", "user_estimated"} and coverage >= 0.8 and confidence >= 0.7:
        return {"status": "FORMAL_QAT", "formal_value": value, "proxy_value": None}
    if source == "proxy":
        return {"status": "PROXY_QAT", "formal_value": None, "proxy_value": value}
    return {"status": "NO_FORMAL_QAT", "formal_value": None, "proxy_value": None}
