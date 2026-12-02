"""Build the weekly rental maintenance optimization model."""

from dataclasses import dataclass
from math import isfinite

import gurobipy as gp
from gurobipy import GRB


@dataclass
class ModelInputs:
    """Parameters for the rental maintenance optimization problem."""

    hours: dict[str, float]
    quotes: dict[tuple[str, str], float]
    regular_hours: dict[str, float]
    max_overtime: dict[str, float]
    overtime_surcharge: dict[str, float]
    can_defer: dict[str, bool]
    deferral_penalty: dict[str, float]


def validate_inputs(inputs: ModelInputs):
    """Validate the optimization model parameters."""

    # Sets and indices
    jobs = set(inputs.hours)
    contractors = set(inputs.regular_hours)

    # Check that required sets are not empty
    if not jobs:
        raise ValueError("At least one repair job is required.")

    if not contractors:
        raise ValueError("At least one contractor is required.")

    # Check job parameters
    if set(inputs.can_defer) != jobs:
        raise ValueError("Deferral eligibility must be provided for every job.")

    if set(inputs.deferral_penalty) != jobs:
        raise ValueError("Deferral penalties must be provided for every job.")

    # Check contractor parameters
    if set(inputs.max_overtime) != contractors:
        raise ValueError("Overtime limits must be provided for every contractor.")

    if set(inputs.overtime_surcharge) != contractors:
        raise ValueError("Overtime surcharges must be provided for every contractor.")

    # Check repair hours
    for j in jobs:
        if not isfinite(inputs.hours[j]) or inputs.hours[j] <= 0:
            raise ValueError(f"Invalid repair hours for job {j}.")

    # Check contractor capacity and overtime
    for c in contractors:
        if not isfinite(inputs.regular_hours[c]) or inputs.regular_hours[c] < 0:
            raise ValueError(f"Invalid regular capacity for contractor {c}.")

        if not isfinite(inputs.max_overtime[c]) or inputs.max_overtime[c] < 0:
            raise ValueError(f"Invalid overtime limit for contractor {c}.")

        if not isfinite(inputs.overtime_surcharge[c]) or inputs.overtime_surcharge[c] < 0:
            raise ValueError(f"Invalid overtime surcharge for contractor {c}.")

    # Check eligible assignments and quoted costs
    for (j, c), cost in inputs.quotes.items():
        if j not in jobs:
            raise ValueError(f"Quote references unknown job {j}.")

        if c not in contractors:
            raise ValueError(f"Quote references unknown contractor {c}.")

        if not isfinite(cost) or cost < 0:
            raise ValueError(f"Invalid quote for job {j} and contractor {c}.")

    # Check deferral parameters
    for j in jobs:
        if not isinstance(inputs.can_defer[j], bool):
            raise ValueError(f"Invalid deferral eligibility for job {j}.")

        if not isfinite(inputs.deferral_penalty[j]) or inputs.deferral_penalty[j] < 0:
            raise ValueError(f"Invalid deferral penalty for job {j}.")


def build_model(inputs: ModelInputs):
    """Build the optimization model without solving it."""

    # Validate parameters
    validate_inputs(inputs)

    # Sets and indices
    jobs = list(inputs.hours)
    contractors = list(inputs.regular_hours)
    eligible_pairs = list(inputs.quotes)

    # Parameters
    hours = inputs.hours
    quotes = inputs.quotes
    regular_hours = inputs.regular_hours
    max_overtime = inputs.max_overtime
    overtime_surcharge = inputs.overtime_surcharge
    can_defer = inputs.can_defer
    deferral_penalty = inputs.deferral_penalty

    # Create model
    model = gp.Model("Rental_Maintenance")

    # Decision variables

    # x[j,c] = 1 if job j is assigned to contractor c
    x = model.addVars(
        eligible_pairs,
        vtype=GRB.BINARY,
        name="assignment",
    )

    # y[c] = overtime hours used by contractor c
    y = model.addVars(
        contractors,
        lb=0,
        ub=max_overtime,
        vtype=GRB.CONTINUOUS,
        name="overtime",
    )

    # z[j] = 1 if job j is deferred
    z = model.addVars(
        jobs,
        vtype=GRB.BINARY,
        name="deferral",
    )

    # Objective function: minimize total cost

    repair_cost = gp.quicksum(quotes[j, c] * x[j, c] for j, c in eligible_pairs)

    overtime_cost = gp.quicksum(overtime_surcharge[c] * y[c] for c in contractors)

    deferral_cost = gp.quicksum(deferral_penalty[j] * z[j] for j in jobs)

    model.setObjective(
        repair_cost + overtime_cost + deferral_cost,
        GRB.MINIMIZE,
    )

    # Constraints

    # Constraint 1: Each job must be assigned or deferred
    for j in jobs:
        model.addConstr(
            gp.quicksum(x[j, c] for c in contractors if (j, c) in quotes) + z[j] == 1,
            name=f"completion_{j}",
        )

    # Constraint 2: Mandatory repairs cannot be deferred
    for j in jobs:
        if not can_defer[j]:
            model.addConstr(
                z[j] == 0,
                name=f"mandatory_{j}",
            )

    # Constraint 3: Contractor labor capacity
    for c in contractors:
        model.addConstr(
            gp.quicksum(hours[j] * x[j, c] for j in jobs if (j, c) in quotes)
            <= regular_hours[c] + y[c],
            name=f"capacity_{c}",
        )

    return model, x, y, z


def solve_model(
    inputs: ModelInputs,
    mip_gap: float = 0.0001,
    seed: int = 0,
    threads: int = 1,
):
    """Solve the optimization model and return numerical results."""

    # Build model
    model, x, y, z = build_model(inputs)

    try:
        # Solver parameters
        model.Params.MIPGap = mip_gap
        model.Params.Seed = seed
        model.Params.Threads = threads

        # Optimize model
        model.optimize()

        # Check solver status
        status_codes = {
            GRB.OPTIMAL: "OPTIMAL",
            GRB.INFEASIBLE: "INFEASIBLE",
            GRB.INF_OR_UNBD: "INF_OR_UNBD",
            GRB.UNBOUNDED: "UNBOUNDED",
            GRB.TIME_LIMIT: "TIME_LIMIT",
            GRB.SUBOPTIMAL: "SUBOPTIMAL",
        }

        status = status_codes.get(
            model.Status,
            f"STATUS_{model.Status}",
        )

        # Record solver settings and performance
        solver_information = {
            "mip_gap_tolerance": model.Params.MIPGap,
            "seed": model.Params.Seed,
            "threads": model.Params.Threads,
            "runtime_seconds": model.Runtime,
            "solution_count": model.SolCount,
            "objective_bound": (model.ObjBound if isfinite(model.ObjBound) else None),
            "optimality_gap": (
                model.MIPGap if model.SolCount > 0 and isfinite(model.MIPGap) else None
            ),
        }

        # Check whether a solution exists
        if model.SolCount == 0:
            return {
                "status": status,
                "has_solution": False,
                "objective": None,
                "assignments": [],
                "deferred_jobs": [],
                "solver_information": solver_information,
            }

        # Repair assignments
        assignments = [(j, c) for j, c in inputs.quotes if x[j, c].X > 0.5]

        # Deferred repairs
        deferred_jobs = [j for j in inputs.hours if z[j].X > 0.5]

        # Assigned labor hours
        assigned_hours = {
            c: sum(inputs.hours[j] for j, contractor in assignments if contractor == c)
            for c in inputs.regular_hours
        }

        # Regular hours used
        regular_hours_used = {
            c: min(
                assigned_hours[c],
                inputs.regular_hours[c],
            )
            for c in inputs.regular_hours
        }

        # Overtime hours used
        overtime_hours = {
            c: max(
                0,
                assigned_hours[c] - inputs.regular_hours[c],
            )
            for c in inputs.regular_hours
        }

        # Calculate individual cost components
        repair_cost = sum(inputs.quotes[j, c] for j, c in assignments)

        overtime_cost = sum(
            overtime_hours[c] * inputs.overtime_surcharge[c] for c in inputs.regular_hours
        )

        deferral_cost = sum(inputs.deferral_penalty[j] for j in deferred_jobs)

        # Calculate total costs
        cash_expenses = repair_cost + overtime_cost

        calculated_objective = cash_expenses + deferral_cost

        # Return results
        return {
            "status": status,
            "has_solution": True,
            "objective": model.ObjVal,
            "calculated_objective": calculated_objective,
            "objective_difference": abs(model.ObjVal - calculated_objective),
            "repair_cost": repair_cost,
            "overtime_cost": overtime_cost,
            "deferral_cost": deferral_cost,
            "cash_expenses": cash_expenses,
            "assignments": assignments,
            "deferred_jobs": deferred_jobs,
            "completed_jobs": len(assignments),
            "deferred_count": len(deferred_jobs),
            "deferred_hours": sum(inputs.hours[j] for j in deferred_jobs),
            "assigned_hours": assigned_hours,
            "regular_hours_used": regular_hours_used,
            "overtime_hours": overtime_hours,
            "solver_information": solver_information,
        }

    finally:
        model.dispose()
