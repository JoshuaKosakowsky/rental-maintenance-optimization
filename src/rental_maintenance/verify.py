"""Audit assignments against independent scenario inputs without importing the solver."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import fsum, isclose, isfinite

TOLERANCE = 1e-6
SOLUTION_REQUIRED = {"OPTIMAL", "SUBOPTIMAL", "GREEDY_FEASIBLE"}
SOLUTION_FORBIDDEN = {"INFEASIBLE", "INF_OR_UNBD", "UNBOUNDED", "CUTOFF", "GREEDY_FAILED"}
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
    can_defer: bool = False
    deferral_penalty: float = 0
    priority: int | None = None


@dataclass(frozen=True)
class Verification:
    errors: tuple[str, ...]
    assigned_hours: dict[str, float]
    recomputed_cost: float | None
    cash_expenses: float | None = None


def _amount(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def _validate_inputs(jobs, capacity, limits, premiums):
    if set(limits) != set(capacity) or set(premiums) != set(capacity):
        raise ValueError(
            "Regular capacity, overtime limits and premiums must cover the same companies"
        )
    for company, hours in capacity.items():
        if not all(_amount(v) for v in (hours, limits[company], premiums[company])):
            raise ValueError(f"Invalid capacity or overtime input for contractor {company}")
    for job_id, job in jobs.items():
        if not _amount(job.hours) or job.hours == 0:
            raise ValueError(f"Invalid duration for job {job_id}")
        if type(job.can_defer) is not bool or not _amount(job.deferral_penalty):
            raise ValueError(f"Invalid deferral inputs for job {job_id}")
        if job.priority is not None:
            if type(job.priority) is not int or job.priority not in (1, 2, 3):
                raise ValueError(f"Invalid priority for job {job_id}")
            if job.priority == 1 and job.can_defer:
                raise ValueError(f"Priority 1 job {job_id} must be mandatory")
        for company, price in job.quotes.items():
            if company not in capacity:
                raise ValueError(f"Quote for job {job_id} refers to unknown contractor {company}")
            if not _amount(price):
                raise ValueError(f"Invalid quote for job {job_id} and contractor {company}")


def _ids(values, label):
    if not isinstance(values, (list, tuple)) or not all(isinstance(v, str) for v in values):
        raise ValueError(f"{label} must contain job IDs")
    return values


def _audit_work(jobs, capacity, assignments, deferred, pending):
    """Partition all jobs and price only actual, quoted assignments."""
    errors = []
    seen = set()
    hours = {c: [] for c in capacity}
    quotes = []
    if isinstance(assignments, (str, bytes)) or not isinstance(assignments, Sequence):
        raise ValueError("assignments must contain job/company pairs")
    for pair in assignments:
        if (
            not isinstance(pair, (tuple, list))
            or len(pair) != 2
            or not all(isinstance(s, str) for s in pair)
        ):
            raise ValueError("Invalid job/company assignment pair")
        j, c = pair
        if j in seen:
            errors.append(f"Job {j} is assigned more than once")
        elif j not in jobs:
            errors.append(f"Unknown job {j}")
        elif c not in capacity:
            errors.append(f"Unknown contractor {c} for job {j}")
        elif c not in jobs[j].quotes:
            errors.append(f"Contractor {c} is ineligible for job {j}")
        else:
            hours[c].append(jobs[j].hours)
            quotes.append(jobs[j].quotes[c])
        seen.add(j)
    for label, job_ids in (("deferred", deferred), ("unprocessed", pending)):
        for j in _ids(job_ids, label):
            if j in seen or j not in jobs:
                errors.append(f"Duplicate or unknown {label} job {j}")
            elif label == "deferred" and not jobs[j].can_defer:
                errors.append(f"Mandatory job {j} cannot be deferred")
            seen.add(j)
    for j in jobs.keys() - seen:
        errors.append(f"Required job {j} is unassigned or missing its deferral")
    loads = {c: fsum(values) for c, values in hours.items()}

    return errors, loads, fsum(quotes)


def _capacity_errors(loads, capacity, limits):
    return [
        f"Contractor {c} exceeds capacity"
        for c, used in loads.items()
        if used > capacity[c] + limits[c] + TOLERANCE
    ]


def _compare(errors, name, actual, expected):
    if not _amount(actual) or not isclose(actual, expected, rel_tol=0, abs_tol=TOLERANCE):
        errors.append(f"{name} {actual!r} does not match recomputed cost {expected:g}")


def _status_errors(status, incumbent, *, allow_greedy):
    allowed = SOLUTION_REQUIRED | SOLUTION_OPTIONAL | SOLUTION_FORBIDDEN
    if not allow_greedy:
        allowed = allowed - {"GREEDY_FAILED", "GREEDY_FEASIBLE"}
    if not isinstance(status, str):
        return ("status must be a string",)
    if type(incumbent) is not bool:
        return ("has_solution must be a boolean",)
    elif status in SOLUTION_REQUIRED and not incumbent:
        return (f"{status} requires a solution",)
    elif status in SOLUTION_FORBIDDEN and incumbent:
        return (f"{status} cannot report an incumbent assignment",)
    elif status not in allowed:
        return (f"Unsupported solver status: {status!r}",)
    return ()


def _greedy_failure_errors(jobs, capacity, limits, result):
    errors = []
    pending = _ids(result["unassigned_jobs"], "unassigned_jobs")
    failed = result["failed_job"]
    if not pending or failed != pending[0] or failed not in jobs or jobs[failed].can_defer:
        errors.append("Greedy failure must identify its first unprocessed mandatory job")
    partial_errors, loads, _ = _audit_work(
        jobs,
        capacity,
        result["partial_assignments"],
        result["partial_deferred_jobs"],
        pending,
    )
    errors.extend(partial_errors)
    errors.extend(_capacity_errors(loads, capacity, limits))
    if all(job.priority is not None for job in jobs.values()) and pending:
        order = sorted(jobs, key=lambda j: (jobs[j].priority, j))
        if list(pending) != order[-len(pending) :]:
            errors.append("Unprocessed jobs do not match the remaining priority order")
    if failed in jobs and any(
        loads[c] + jobs[failed].hours <= capacity[c] + limits[c] + 1e-9 for c in jobs[failed].quotes
    ):
        errors.append("Failed job still has an eligible company with available capacity")
    return errors


def verify_project_result(jobs, capacity, max_overtime, overtime_surcharge, result):
    """Audit one raw solve_model or solve_greedy record for the selected scenario."""
    _validate_inputs(jobs, capacity, max_overtime, overtime_surcharge)
    status, incumbent = result["status"], result["has_solution"]
    assignments, deferred, objective = (
        result[k] for k in ("assignments", "deferred_jobs", "objective")
    )
    errors = list(_status_errors(status, incumbent, allow_greedy=True))
    if "job_ids" in result:
        selected = _ids(result["job_ids"], "job_ids")
        if len(selected) != len(jobs) or set(selected) != set(jobs):
            errors.append("Selected job IDs disagree with the independent scenario")
    if "solver_information" in result:
        count = result["solver_information"]["solution_count"]
        if type(count) is not int or count < 0 or bool(count) != incumbent:
            errors.append("Solver solution_count disagrees with has_solution")
    if errors:
        return Verification(tuple(errors), {}, None)

    costs = (
        "repair_cost",
        "overtime_cost",
        "deferral_cost",
        "cash_expenses",
        "calculated_objective",
    )
    if not incumbent:
        if (
            assignments != []
            or deferred != []
            or objective is not None
            or any(result.get(k) is not None for k in costs)
        ):
            errors.append("A result without a solution must omit assignments and cost")
        if status == "GREEDY_FAILED":
            errors.extend(_greedy_failure_errors(jobs, capacity, max_overtime, result))
        return Verification(tuple(errors), {}, None)

    errors, loads, repairs = _audit_work(jobs, capacity, assignments, deferred, [])
    errors.extend(_capacity_errors(loads, capacity, max_overtime))
    if result.get("unassigned_jobs"):
        errors.append("Feasible result has unassigned jobs")
    if errors:
        return Verification(tuple(errors), loads, None)

    overtime = {c: max(0, used - capacity[c]) for c, used in loads.items()}
    premium = fsum(overtime[c] * overtime_surcharge[c] for c in capacity)
    penalty = fsum(jobs[j].deferral_penalty for j in deferred)
    cash = repairs + premium
    total = cash + penalty
    for key, expected in (
        ("repair_cost", repairs),
        ("overtime_cost", premium),
        ("deferral_cost", penalty),
        ("cash_expenses", cash),
        ("objective", total),
    ):
        _compare(errors, key, result[key], expected)
    for field, expected in (
        ("completed_jobs", len(assignments)),
        ("deferred_count", len(deferred)),
        ("deferred_hours", fsum(jobs[j].hours for j in deferred)),
    ):
        if field in result and (
            not _amount(result[field]) or abs(result[field] - expected) > TOLERANCE
        ):
            errors.append(f"{field} differs from recomputed workload")
    if "calculated_objective" in result:
        _compare(errors, "calculated_objective", result["calculated_objective"], total)
    for key, expected in (
        ("assigned_hours", loads),
        ("overtime_hours", overtime),
        ("regular_hours_used", {c: min(capacity[c], h) for c, h in loads.items()}),
    ):
        actual = result[key]
        if (
            not isinstance(actual, Mapping)
            or set(actual) != set(expected)
            or any(
                not _amount(actual[c]) or abs(actual[c] - h) > TOLERANCE
                for c, h in expected.items()
            )
        ):
            errors.append(f"{key} differs from recomputed company hours")
    return Verification(tuple(errors), loads, total, cash)


def verify_solution(
    jobs: Mapping[str, Job],
    capacity: Mapping[str, float],
    *,
    status: str,
    has_solution: bool,
    assignments: Sequence[tuple[str, str]],
    reported_cost: float | None,
) -> Verification:
    """Legacy quote-only hand-check interface. All jobs are mandatory."""
    zeros = dict.fromkeys(capacity, 0)
    _validate_inputs(jobs, capacity, zeros, zeros)
    # Baseline results predate the runner's cost breakdown and hours fields.
    status_errors = _status_errors(status, has_solution, allow_greedy=False)
    if status_errors:
        return Verification(status_errors, {}, None)
    if not has_solution:
        errors = (
            ("A result without a solution must omit assignments and cost",)
            if (assignments or reported_cost is not None)
            else ()
        )
        return Verification(errors, {}, None)
    errors, loads, cost = _audit_work(jobs, capacity, assignments, [], [])
    if errors:
        return Verification(tuple(errors), {}, None)
    errors.extend(_capacity_errors(loads, capacity, zeros))
    _compare(errors, "Reported cost", reported_cost, cost)
    return Verification(tuple(errors), loads, cost)
