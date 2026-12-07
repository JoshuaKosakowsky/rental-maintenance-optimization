"""Implement a greedy benchmark for rental maintenance assignments."""

from rental_maintenance.model import ModelInputs, validate_inputs


def solve_greedy(
    inputs: ModelInputs,
    priorities: dict[str, int],
):
    """Assign repairs using a fixed-order greedy algorithm."""

    # 1. Validate input parameters
    validate_inputs(inputs)

    if set(priorities) != set(inputs.hours):
        raise ValueError("Priority must be provided for every job.")

    for j in priorities:
        if priorities[j] not in (1, 2, 3):
            raise ValueError(f"Invalid priority for job {j}.")

        if priorities[j] == 1 and inputs.can_defer[j]:
            raise ValueError(f"Priority 1 job {j} must be mandatory.")

    # 2. Sets and indices
    jobs = sorted(
        inputs.hours,
        key=lambda j: (priorities[j], j),
    )

    contractors = sorted(inputs.regular_hours)

    # 3. Parameters
    hours = inputs.hours
    quotes = inputs.quotes
    regular_hours = inputs.regular_hours
    max_overtime = inputs.max_overtime
    overtime_surcharge = inputs.overtime_surcharge
    can_defer = inputs.can_defer
    deferral_penalty = inputs.deferral_penalty

    # 4. Initialize assignments and contractor workloads
    assignments = []
    deferred_jobs = []

    assigned_hours = {c: 0.0 for c in contractors}

    # 5. Process jobs in priority order
    for job_index, j in enumerate(jobs):
        eligible_contractors = []

        # Evaluate each contractor
        for c in contractors:
            # Contractor must have an eligible quote
            if (j, c) not in quotes:
                continue

            # Calculate total available capacity
            total_capacity = regular_hours[c] + max_overtime[c]

            # Calculate workload after assigning the job
            new_workload = assigned_hours[c] + hours[j]

            # Check remaining capacity
            if new_workload > total_capacity + 1e-9:
                continue

            # Calculate overtime before assignment
            current_overtime = max(
                0,
                assigned_hours[c] - regular_hours[c],
            )

            # Calculate overtime after assignment
            new_overtime = max(
                0,
                new_workload - regular_hours[c],
            )

            # Calculate additional overtime
            incremental_overtime = new_overtime - current_overtime

            # Calculate incremental assignment cost
            incremental_cost = quotes[j, c] + incremental_overtime * overtime_surcharge[c]

            eligible_contractors.append((incremental_cost, c))

        # 6. Handle jobs without eligible capacity
        if not eligible_contractors:
            if can_defer[j]:
                deferred_jobs.append(j)
                continue

            # Greedy algorithm cannot complete a mandatory job
            return {
                "status": "GREEDY_FAILED",
                "has_solution": False,
                "objective": None,
                "assignments": [],
                "deferred_jobs": [],
                "failed_job": j,
                "unassigned_jobs": jobs[job_index:],
                "partial_assignments": assignments,
                "partial_deferred_jobs": deferred_jobs,
            }

        # 7. Select the lowest-cost contractor
        best_cost, best_contractor = min(eligible_contractors)

        # Defer optional repairs if deferral is cheaper
        if can_defer[j] and deferral_penalty[j] < best_cost:
            deferred_jobs.append(j)
            continue

        # Assign repair to selected contractor
        assignments.append((j, best_contractor))

        # Update contractor workload
        assigned_hours[best_contractor] += hours[j]

    # 8. Calculate contractor labor utilization
    regular_hours_used = {
        c: min(
            assigned_hours[c],
            regular_hours[c],
        )
        for c in contractors
    }

    overtime_hours = {
        c: max(
            0,
            assigned_hours[c] - regular_hours[c],
        )
        for c in contractors
    }

    # 9. Calculate individual cost components
    repair_cost = sum(quotes[j, c] for j, c in assignments)

    overtime_cost = sum(overtime_hours[c] * overtime_surcharge[c] for c in contractors)

    deferral_cost = sum(deferral_penalty[j] for j in deferred_jobs)

    # Calculate total costs
    cash_expenses = repair_cost + overtime_cost

    objective = cash_expenses + deferral_cost

    # 10. Return benchmark results
    return {
        "status": "GREEDY_FEASIBLE",
        "has_solution": True,
        "objective": objective,
        "calculated_objective": objective,
        "repair_cost": repair_cost,
        "overtime_cost": overtime_cost,
        "deferral_cost": deferral_cost,
        "cash_expenses": cash_expenses,
        "assignments": assignments,
        "deferred_jobs": deferred_jobs,
        "unassigned_jobs": [],
        "completed_jobs": len(assignments),
        "deferred_count": len(deferred_jobs),
        "deferred_hours": sum(hours[j] for j in deferred_jobs),
        "assigned_hours": assigned_hours,
        "regular_hours_used": regular_hours_used,
        "overtime_hours": overtime_hours,
    }
