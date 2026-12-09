"""Expanded independent checks against known optima and damaged result records."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from rental_maintenance.verify import Job, verify_project_result

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"


def check(case, result):
    inputs = json.loads((FIXTURES / f"{case}-inputs.json").read_text())
    jobs = {
        j["id"]: Job(j["hours"], j["quotes"], j["can_defer"], j["deferral_penalty"], j["priority"])
        for j in inputs["jobs"]
    }
    return verify_project_result(
        jobs, inputs["regular_hours"], inputs["max_overtime"], inputs["overtime_surcharge"], result
    )


def record(case):
    overtime = case == "overtime"
    return dict(
        status="OPTIMAL",
        has_solution=True,
        assignments=[["M", "A"]],
        deferred_jobs=[] if overtime else ["O"],
        objective=120 if overtime else 72,
        repair_cost=100 if overtime else 60,
        overtime_cost=20 if overtime else 0,
        cash_expenses=120 if overtime else 60,
        deferral_cost=0 if overtime else 12,
        overtime_hours={"A": int(overtime)},
        assigned_hours={"A": 5 if overtime else 2},
        regular_hours_used={"A": 4 if overtime else 2},
    )


@pytest.mark.parametrize("case,cash,total", [("overtime", 120, 120), ("deferral", 60, 72)])
def test_known_plan(case, cash, total):
    checked = check(case, record(case))
    assert checked.errors == ()
    assert (checked.cash_expenses, checked.recomputed_cost) == (cash, total)


@pytest.mark.parametrize(
    "field,value,reason",
    [
        ("assignments", [], "M is unassigned"),
        ("assignments", [["M", "A"], ["O", "A"]], "Duplicate"),
        ("deferred_jobs", ["M", "O"], "Duplicate"),
        ("deferred_jobs", [], "O is unassigned"),
        ("objective", 60, "objective"),
        ("cash_expenses", 72, "cash_expenses"),
        ("overtime_cost", 1, "overtime_cost"),
        ("deferral_cost", 0, "deferral_cost"),
        ("overtime_hours", {"A": 1}, "overtime_hours"),
        ("solver_information", {"solution_count": 0}, "solution_count"),
    ],
)
def test_corrupted_result(field, value, reason):
    checked = check("deferral", record("deferral") | {field: value})
    assert any(reason in error for error in checked.errors)


def test_mandatory_cannot_be_deferred_even_with_zero_penalty():
    checked = check("overtime", record("overtime") | {"assignments": [], "deferred_jobs": ["M"]})
    assert "Mandatory job M cannot be deferred" in checked.errors


def test_overtime_cap():
    checked = verify_project_result(
        {"M": Job(6, {"A": 100})}, {"A": 4}, {"A": 1}, {"A": 20}, record("overtime")
    )
    assert "Contractor A exceeds capacity" in checked.errors


def test_greedy_dead_end_on_feasible_instance():
    jobs = {
        "J1": Job(2, {"A": 40, "B": 55}, priority=1),
        "J2": Job(3, {"A": 75}, priority=1),
        "J3": Job(1, {"A": 35, "B": 25}, priority=1),
    }
    capacity = {"A": 4, "B": 4}
    zeros = {"A": 0, "B": 0}
    failed = dict(
        status="GREEDY_FAILED",
        has_solution=False,
        assignments=[],
        deferred_jobs=[],
        objective=None,
        failed_job="J2",
        unassigned_jobs=["J2", "J3"],
        partial_assignments=[["J1", "A"]],
        partial_deferred_jobs=[],
    )
    checked = verify_project_result(jobs, capacity, zeros, zeros, failed)
    assert checked.errors == ()
    assert checked.recomputed_cost is None
    for changes in (
        {"unassigned_jobs": ["J2"]},
        {"objective": 0},
        {"partial_assignments": [["J1", "B"]]},
    ):
        assert verify_project_result(jobs, capacity, zeros, zeros, failed | changes).errors


def test_native_run_file_cli(tmp_path):
    path = tmp_path / "run_metadata.json"
    path.write_text(json.dumps({"results": {"deferral": record("deferral")}}))
    command = [
        sys.executable,
        str(ROOT / "scripts/check_project_result.py"),
        str(FIXTURES / "deferral-inputs.json"),
        str(path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
    assert "cash $60.00 | objective $72.00" in result.stdout
    path.write_text(json.dumps(record("deferral") | {"scenario": "outage"}))
    assert subprocess.run(command, capture_output=True).returncode == 1
