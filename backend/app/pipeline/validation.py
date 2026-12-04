"""Business rules."""


def check_subplot_area(total_area: float, subplot_areas: list[float], tol: float = 0.01) -> bool:
    """Sub-plot areas ka sum total area ke barabar hona chahiye."""
    return abs(sum(subplot_areas) - total_area) <= tol * total_area
