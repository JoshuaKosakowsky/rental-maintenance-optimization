import json
import subprocess
import sys
from pathlib import Path

import pytest

from rental_maintenance.verify import Job, verify_solution

ROOT = Path(__file__).resolve().parents[1]
JOBS = {
    "J1": Job(2, {"A": 40, "B": 55}),
    "J2": Job(3, {"A": 75}),
    "J3": Job(1, {"A": 35, "B": 25}),
}
CAPACITY = {"A": 4, "B": 4}
ASSIGNMENTS = [("J1", "B"), ("J2", "A"), ("J3", "B")]


def test_check_recomputes_hours_and_cost_for_a_limited_solve():
    result = verify_solution(
        JOBS,
        CAPACITY,
        status="TIME_LIMIT",
        has_solution=True,
        assignments=ASSIGNMENTS,
        reported_cost=155,
    )
    assert result.errors == ()
    assert result.assigned_hours == {"A": 3, "B": 3}
    assert result.recomputed_cost == 155


@pytest.mark.parametrize(
    ("assignments", "reported_cost", "message"),
    [
        (ASSIGNMENTS + [("J1", "B")], 155, "J1 is assigned more than once"),
        (ASSIGNMENTS[:-1], 130, "J3 is unassigned"),
        ([("J1", "B"), ("J2", "B"), ("J3", "B")], 155, "ineligible for job J2"),
        ([("J1", "A"), ("J2", "A"), ("J3", "B")], 140, "exceeds capacity"),
        (ASSIGNMENTS + [("J4", "B")], 155, "Unknown job J4"),
        (ASSIGNMENTS[:-1] + [("J3", "C")], 155, "Unknown contractor C"),
        (ASSIGNMENTS, 154, "does not match recomputed cost 155"),
        (ASSIGNMENTS, float("nan"), "does not match recomputed cost 155"),
    ],
)
def test_invalid_assignments(assignments, reported_cost, message):
    result = verify_solution(
        JOBS,
        CAPACITY,
        status="OPTIMAL",
        has_solution=True,
        assignments=assignments,
        reported_cost=reported_cost,
    )
    assert any(message in error for error in result.errors)


@pytest.mark.parametrize(
    ("status", "has_solution", "assignments", "reported_cost", "message"),
    [
        ("OPTIMAL", False, [], None, "requires a solution"),
        ("INFEASIBLE", True, ASSIGNMENTS, 155, "cannot report an incumbent assignment"),
        ("INFEASIBLE", False, [], 0, "must omit assignments and cost"),
        ("TIME_LIMIT", False, ASSIGNMENTS, None, "must omit assignments and cost"),
        ("FEASIBLE_MAYBE", False, [], None, "Unsupported solver status"),
    ],
)
def test_inconsistent_status_and_solution(
    status, has_solution, assignments, reported_cost, message
):
    result = verify_solution(
        JOBS,
        CAPACITY,
        status=status,
        has_solution=has_solution,
        assignments=assignments,
        reported_cost=reported_cost,
    )
    assert any(message in error for error in result.errors)


def test_no_solution_has_no_verified_cost():
    result = verify_solution(
        JOBS, CAPACITY, status="TIME_LIMIT", has_solution=False, assignments=[], reported_cost=None
    )
    assert result.errors == ()
    assert result.recomputed_cost is None
    assert result.assigned_hours == {}


@pytest.mark.parametrize(
    ("job", "capacity", "message"),
    [
        (Job(2, {"A": 0}), {"A": -1}, "Invalid capacity"),
        (Job(0, {"A": 0}), {"A": 2}, "Invalid duration"),
        (Job(2, {"A": -1}), {"A": 2}, "Invalid quote"),
        (Job(2, {"B": 0}), {"A": 2}, "unknown contractor"),
    ],
)
def test_invalid_input_is_separate_from_infeasibility(job, capacity, message):
    with pytest.raises(ValueError, match=message):
        verify_solution(
            {"J1": job},
            capacity,
            status="INFEASIBLE",
            has_solution=False,
            assignments=[],
            reported_cost=None,
        )


def test_zero_quote_establishes_eligibility():
    result = verify_solution(
        {"J1": Job(2, {"A": 0})},
        {"A": 2},
        status="OPTIMAL",
        has_solution=True,
        assignments=[("J1", "A")],
        reported_cost=0,
    )
    assert result.errors == ()
    assert result.recomputed_cost == 0


def test_example_cli_accepts_both_ties_and_the_infeasible_case():
    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_solution_example.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert "4/4 results verified" in completed.stdout


def test_example_cli_rejects_feasible_result_incorrectly_claimed_optimal(tmp_path):
    candidate = tmp_path / "candidate.json"
    candidate.write_text(
        json.dumps(
            [
                {
                    "case": "Original fixture",
                    "status": "OPTIMAL",
                    "has_solution": True,
                    "assignments": [["J1", "B"], ["J2", "A"], ["J3", "A"]],
                    "reported_cost": 165,
                }
            ]
        ),
        encoding="utf-8",
    )
    completed = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_solution_example.py"), str(candidate)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 1, completed.stderr
    assert "Expected an optimum of $155" in completed.stdout
