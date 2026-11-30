"""Deterministic selection under bounded benchmark error and drift.

All scores are losses, so smaller values are better.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Iterable, Mapping


Interval = tuple[float, float]


@dataclass(frozen=True)
class ComponentEvidence:
    value: float
    benchmark_error_bound: float
    drift_rate_bound: float
    age_hours: float
    weight: float = 1.0

    def __post_init__(self) -> None:
        values = (
            self.value,
            self.benchmark_error_bound,
            self.drift_rate_bound,
            self.age_hours,
            self.weight,
        )
        if not all(isfinite(value) for value in values):
            raise ValueError("evidence fields must be finite")
        if min(self.benchmark_error_bound, self.drift_rate_bound, self.age_hours, self.weight) < 0:
            raise ValueError("bounds, age, and weight must be nonnegative")


def evidence_interval(evidence: ComponentEvidence) -> Interval:
    radius = evidence.benchmark_error_bound + evidence.drift_rate_bound * evidence.age_hours
    return evidence.value - radius, evidence.value + radius


def aggregate_interval(components: Iterable[ComponentEvidence]) -> Interval:
    lower = 0.0
    upper = 0.0
    seen = False
    for component in components:
        seen = True
        component_lower, component_upper = evidence_interval(component)
        lower += component.weight * component_lower
        upper += component.weight * component_upper
    if not seen:
        raise ValueError("at least one component is required")
    return lower, upper


def candidate_set(intervals: Mapping[str, Interval]) -> set[str]:
    """Return candidates that can minimize loss for some admissible values."""
    _validate_intervals(intervals)
    best_upper = min(upper for _, upper in intervals.values())
    return {name for name, (lower, _) in intervals.items() if lower <= best_upper}


def unique_robust_winner(intervals: Mapping[str, Interval]) -> str | None:
    """Return a candidate only when it wins for every admissible value."""
    _validate_intervals(intervals)
    if len(intervals) < 2:
        return next(iter(intervals), None)
    for name, (_, upper) in intervals.items():
        if upper < min(lower for other, (lower, _) in intervals.items() if other != name):
            return name
    return None


def _validate_intervals(intervals: Mapping[str, Interval]) -> None:
    if not intervals:
        raise ValueError("at least one candidate is required")
    for lower, upper in intervals.values():
        if not (isfinite(lower) and isfinite(upper) and lower <= upper):
            raise ValueError("each interval must be finite and ordered")
