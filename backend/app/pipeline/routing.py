"""Record auto-accept hoga ya human review mein jayega."""


def route_record(field_confidences: dict[str, float], threshold: float, rules_passed: bool = True) -> str:
    if not rules_passed:
        return "review"
    if any(conf < threshold for conf in field_confidences.values()):
        return "review"
    return "auto_accept"
