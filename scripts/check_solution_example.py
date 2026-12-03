"""Check sample result files against the independently worked fixture."""

import argparse
import json
from math import isclose
from pathlib import Path

from rental_maintenance.verify import TOLERANCE, Job, verify_solution

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "tests" / "fixtures"


def check_result(fixture, case, result) -> str:
    quote_changes = case.get("quote_changes", {})
    jobs = {
        row["id"]: Job(row["hours"], row["quotes"] | quote_changes.get(row["id"], {}))
        for row in fixture["jobs"]
    }
    if len(jobs) != len(fixture["jobs"]):
        raise ValueError("Duplicate job IDs in the fixture")
    capacity = fixture["capacity"] | case.get("capacity_changes", {})
    rows = result["assignments"]
    if not isinstance(rows, list) or any(
        not isinstance(row, list) or len(row) != 2 or not all(isinstance(i, str) for i in row)
        for row in rows
    ):
        raise ValueError("assignments must be an array of [job ID, contractor ID] pairs")
    verification = verify_solution(
        jobs,
        capacity,
        status=result["status"],
        has_solution=result["has_solution"],
        assignments=[(job_id, contractor_id) for job_id, contractor_id in rows],
        reported_cost=result["reported_cost"],
    )
    if verification.errors:
        raise ValueError(" / ".join(verification.errors))

    expected = case["expected_feasible"]
    if not expected:
        if result["status"] != "INFEASIBLE":
            raise ValueError(f"Expected INFEASIBLE, got {result['status']}")
        return "INFEASIBLE, as confirmed by the fixture"

    minimum_cost = min(solution["cost"] for solution in expected)
    if result["status"] != "OPTIMAL":
        raise ValueError(f"Expected OPTIMAL, got {result['status']}")
    cost = verification.recomputed_cost
    if cost is None or not isclose(cost, minimum_cost, rel_tol=0, abs_tol=TOLERANCE):
        raise ValueError(f"Expected an optimum of ${minimum_cost:g}, recomputed cost {cost}")
    loads = ", ".join(f"{c}={hours:g} h" for c, hours in verification.assigned_hours.items())
    return f"OPTIMAL ${cost:g} | {loads}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "results",
        nargs="?",
        type=Path,
        default=FIXTURE_DIR / "weekly-assignment-results.json",
        help="JSON file with one or more candidate results for the hand-checked cases",
    )
    args = parser.parse_args()
    try:
        fixture = json.loads((FIXTURE_DIR / "weekly-assignment.json").read_text(encoding="utf-8"))
        results = json.loads(args.results.read_text(encoding="utf-8"))
        if not isinstance(results, list) or not results:
            raise ValueError("Expected a nonempty array of result records")
    except (ValueError, OSError) as error:
        print(f"FAIL | {error}")
        return 1

    cases = {case["name"]: case for case in fixture["cases"]}
    passed = 0
    for index, result in enumerate(results, start=1):
        try:
            case_name = result["case"]
            if case_name not in cases:
                raise ValueError(f"Unknown fixture case {case_name!r}")
            summary = check_result(fixture, cases[case_name], result)
        except (ValueError, KeyError, TypeError) as error:
            print(f"FAIL | Result {index} | {error}")
        else:
            print(f"PASS | {case_name} | {summary}")
            passed += 1

    print(f"{passed}/{len(results)} results verified.")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
