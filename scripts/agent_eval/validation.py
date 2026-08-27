class EvaluationInputError(ValueError):
    """Raised when an evidence manifest is structurally invalid."""


def require_number(value, path, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise EvaluationInputError(f"{path}: expected a number")
    if minimum is not None and value < minimum:
        raise EvaluationInputError(f"{path}: must be >= {minimum}")
    if maximum is not None and value > maximum:
        raise EvaluationInputError(f"{path}: must be <= {maximum}")
    return float(value)


def require_mapping(value, path):
    if not isinstance(value, dict):
        raise EvaluationInputError(f"{path}: expected an object")
    return value


def require_list(value, path):
    if not isinstance(value, list):
        raise EvaluationInputError(f"{path}: expected an array")
    return value
