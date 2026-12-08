"""Discrete, provenance-free DGW probability composition.

The function in this module only combines supplied per-fixture PMFs.  It does
not fetch fixtures or infer a blank schedule.  ``rho`` is a bounded dependence
parameter: zero is independent composition, while its sign controls whether
high outcomes tend to occur together or apart.  Marginals remain unchanged.
"""

from dataclasses import dataclass
import math
from typing import Mapping, Any


def _validate_pmf(name: str, pmf: Mapping[Any, Any]) -> dict[Any, float]:
    if not isinstance(pmf, Mapping) or not pmf:
        raise ValueError(f"{name} PMF must be a non-empty mapping")
    result: dict[Any, float] = {}
    total = 0.0
    for outcome, probability in pmf.items():
        value = float(probability)
        if not math.isfinite(value) or value < 0.0:
            raise ValueError(f"{name} PMF probabilities must be finite and non-negative")
        result[outcome] = value
        total += value
    if not math.isfinite(total) or total <= 0.0 or not math.isclose(total, 1.0, abs_tol=1e-9):
        raise ValueError(f"{name} PMF must sum to 1")
    return {outcome: probability / total for outcome, probability in result.items()}


def _centered_support(pmf: Mapping[Any, float]) -> dict[Any, float]:
    mean = sum(float(outcome) * probability for outcome, probability in pmf.items())
    centered = {outcome: float(outcome) - mean for outcome in pmf}
    scale = max((abs(value) for value in centered.values()), default=0.0)
    if scale == 0.0:
        return {outcome: 0.0 for outcome in pmf}
    return {outcome: value / scale for outcome, value in centered.items()}


@dataclass(frozen=True)
class DGWJointDistribution:
    """Joint and summed PMFs for two DGW fixtures."""

    joint_pmf: dict[tuple[Any, Any], float]
    total_pmf: dict[Any, float]
    correlation_params: dict[str, float]


def build_dgw_joint_distribution(
    first_pmf: Mapping[Any, Any],
    second_pmf: Mapping[Any, Any],
    *,
    correlation_params: Mapping[str, Any] | None = None,
    rho: float | None = None,
) -> DGWJointDistribution:
    """Build a normalized joint PMF and the PMF of the two-fixture total.

    The bounded centered-product coupling preserves both input marginals.  It
    is deliberately finite-support and deterministic, so downstream callers
    can audit every joint state instead of relying on simulation.
    """

    first = _validate_pmf("first", first_pmf)
    second = _validate_pmf("second", second_pmf)
    params = {str(key): float(value) for key, value in (correlation_params or {}).items()}
    if rho is not None:
        params["rho"] = float(rho)
    selected_rho = params.get("rho", params.get("outcome_rho", 0.0))
    if not math.isfinite(selected_rho) or not -1.0 <= selected_rho <= 1.0:
        raise ValueError("rho must be finite and between -1 and 1")

    first_centered = _centered_support(first)
    second_centered = _centered_support(second)
    joint: dict[tuple[Any, Any], float] = {}
    for first_outcome, first_probability in first.items():
        for second_outcome, second_probability in second.items():
            probability = first_probability * second_probability * (
                1.0 + selected_rho * first_centered[first_outcome] * second_centered[second_outcome]
            )
            if probability < -1e-12:
                raise ValueError("correlation parameters produce a negative joint PMF")
            joint[(first_outcome, second_outcome)] = max(0.0, probability)

    total = sum(joint.values())
    if not math.isclose(total, 1.0, abs_tol=1e-9):
        raise ValueError("joint PMF failed normalization")
    total_pmf: dict[Any, float] = {}
    for (first_outcome, second_outcome), probability in joint.items():
        total_outcome = first_outcome + second_outcome
        total_pmf[total_outcome] = total_pmf.get(total_outcome, 0.0) + probability
    return DGWJointDistribution(joint, total_pmf, params)


def dgw_joint_pmf(*args: Any, **kwargs: Any) -> DGWJointDistribution:
    """Compatibility alias for callers that name the returned distribution."""

    return build_dgw_joint_distribution(*args, **kwargs)


def convolve_dgw_pmfs(*args: Any, **kwargs: Any) -> DGWJointDistribution:
    """Compatibility alias for deterministic DGW convolution."""

    return build_dgw_joint_distribution(*args, **kwargs)
