"""Check returned assignments against independent inputs for the baseline model."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import fsum, isclose, isfinite

TOLERANCE = 1e-6
SOLUTION_REQUIRED = {"OPTIMAL", "SUBOPTIMAL"}
SOLUTION_FORBIDDEN = {"INFEASIBLE", "INF_OR_UNBD", "UNBOUNDED", "CUTOFF"}
SOLUTION_OPTIONAL = {
    "TIME_LIMIT",
    "ITERATION_LIMIT",
    "NODE_LIMIT",
    "SOLUTION_LIMIT",
    "INTERRUPTED",
    "NUMERIC",
    "USER_OBJ_LIMIT",
    "WORK_LIMIT",
    "MEM_LIMIT",
}


@dataclass(frozen=True)
class Job:
    hours: float
    quotes: Mapping[str, float]


@dataclass(frozen=True)
class Verification:
    errors: tuple[str, ...]
    assigned_hours: dict[str, float]
    recomputed_cost: float | None


def _valid_amount(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isfinite(value)
        and value >= 0
    )


def _validate_inputs(jobs: Mapping[str, Job], capacity: Mapping[str, float]) -> None:
    for contractor_id, hours in capacity.items():
        if not _valid_amount(hours):
            raise ValueError(f"Invalid capacity for contractor {contractor_id}: {hours!r}")
    for job_id, job in jobs.items():
        if not _valid_amount(job.hours) or job.hours == 0:
            raise ValueError(f"Invalid duration for job {job_id}: {job.hours!r}")
        for contractor_id, cost in job.quotes.items():
            if contractor_id not in capacity:
                raise ValueError(
                    f"Quote for job {job_id} refers to unknown contractor {contractor_id}"
                )
            if not _valid_amount(cost):
                raise ValueError(f"Invalid quote for job {job_id} and contractor {contractor_id}")


def verify_solution(
    jobs: Mapping[str, Job],
    capacity: Mapping[str, float],
    *,
    status: str,
    has_solution: bool,
    assignments: Sequence[tuple[str, str]],
    reported_cost: float | None,
) -> Verification:
    """Check result consistency and price a complete, eligible assignment.

    Input errors raise ValueError. A verified incumbent is feasible within
    tolerance. A separate oracle is required to confirm an optimum or an
    infeasibility claim.
    """
    _validate_inputs(jobs, capacity)
    if not isinstance(has_solution, bool):
        return Verification(("has_solution must be a boolean",), {}, None)
    errors = []
    if status in SOLUTION_REQUIRED:
        if not has_solution:
            errors.append(f"{status} requires a solution")
    elif status in SOLUTION_FORBIDDEN:
        if has_solution:
            errors.append(f"{status} cannot report an incumbent assignment")
    elif status not in SOLUTION_OPTIONAL:
        errors.append(f"Unsupported solver status: {status!r}")

    if not has_solution:
        if assignments or reported_cost is not None:
            errors.append("A result without a solution must omit assignments and cost")
        return Verification(tuple(errors), {}, None)

    seen = set()
    labor = {contractor_id: [] for contractor_id in capacity}
    quote_costs = []
    for job_id, contractor_id in assignments:
        if job_id in seen:
            errors.append(f"Job {job_id} is assigned more than once")
            continue
        seen.add(job_id)
        if job_id not in jobs:
            errors.append(f"Unknown job {job_id}")
        elif contractor_id not in capacity:
            errors.append(f"Unknown contractor {contractor_id} for job {job_id}")
        elif contractor_id not in jobs[job_id].quotes:
            errors.append(f"Contractor {contractor_id} is ineligible for job {job_id}")
        else:
            labor[contractor_id].append(jobs[job_id].hours)
            quote_costs.append(jobs[job_id].quotes[contractor_id])

    for job_id in jobs:
        if job_id not in seen:
            errors.append(f"Required job {job_id} is unassigned")
    if errors:
        return Verification(tuple(errors), {}, None)

    assigned_hours = {contractor_id: fsum(hours) for contractor_id, hours in labor.items()}
    for contractor_id, used in assigned_hours.items():
        if used - capacity[contractor_id] > TOLERANCE:
            errors.append(
                f"Contractor {contractor_id} exceeds capacity "
                f"({used:g} h assigned, {capacity[contractor_id]:g} h available)"
            )

    cost = fsum(quote_costs)
    if not _valid_amount(reported_cost) or not isclose(
        reported_cost, cost, rel_tol=0, abs_tol=TOLERANCE
    ):
        errors.append(f"Reported cost {reported_cost!r} does not match recomputed cost {cost:g}")
    return Verification(tuple(errors), assigned_hours, cost)
