"""Enumerate the weekly assignment fixture independently of the project solver."""

import json
from itertools import product
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "weekly-assignment.json"


def check_case(jobs, base_capacity, case) -> bool:
    capacity = base_capacity | case.get("capacity_changes", {})
    quote_changes = case.get("quote_changes", {})
    quotes = [job["quotes"] | quote_changes.get(job["id"], {}) for job in jobs]
    capacity_summary = ", ".join(f"{c}={hours}h" for c, hours in capacity.items())
    print(f"\n{case['name']} ({capacity_summary} available)")

    feasible = {}
    for assignment in product(*quotes):
        hours = dict.fromkeys(capacity, 0)
        cost = 0
        for job, contractor, job_quotes in zip(jobs, assignment, quotes, strict=True):
            hours[contractor] += job["hours"]
            cost += job_quotes[contractor]

        overloaded = [c for c in capacity if hours[c] > capacity[c]]
        choices = ", ".join(
            f"{job['id']}={contractor}" for job, contractor in zip(jobs, assignment, strict=True)
        )
        loads = ", ".join(f"{c}={used}h" for c, used in hours.items())
        if overloaded:
            result = f"infeasible (capacity exceeded for {', '.join(overloaded)})"
        else:
            feasible[assignment] = cost
            result = f"feasible (${cost})"
        print(f"  {choices} | {loads} assigned | {result}")

    if feasible:
        best_cost = min(feasible.values())
        best_assignments = [choices for choices, cost in feasible.items() if cost == best_cost]
        best_summary = ", ".join("/".join(choices) for choices in best_assignments)
        print(f"  Minimum cost ${best_cost} | optimal assignments in job order {best_summary}")
    else:
        print("  Infeasible | no assignment fits the capacities")

    expected = {
        tuple(outcome["contractors"]): outcome["cost"] for outcome in case["expected_feasible"]
    }
    if feasible == expected:
        print("  PASS: all feasible assignments and costs match the hand check.")
        return True

    print(f"  FAIL: expected {expected}, found {feasible}")
    return False


def main() -> int:
    fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
    results = [check_case(fixture["jobs"], fixture["capacity"], case) for case in fixture["cases"]]
    print(f"\n{results.count(True)}/{len(results)} cases passed.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
