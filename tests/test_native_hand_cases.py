"""Run both project methods and check their native output against the five worked cases."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from rental_maintenance.baseline import solve_greedy
from rental_maintenance.model import ModelInputs, solve_model

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def scenario_inputs(name):
    if name in {"overtime", "deferral"}:
        return json.loads((FIXTURES / f"{name}-inputs.json").read_text())

    fixture = json.loads((FIXTURES / "weekly-assignment.json").read_text())
    case = next(row for row in fixture["cases"] if row["name"] == name)
    regular = fixture["capacity"] | case.get("capacity_changes", {})
    jobs = []
    for job in fixture["jobs"]:
        quotes = job["quotes"] | case.get("quote_changes", {}).get(job["id"], {})
        jobs.append(dict(job, quotes=quotes, can_defer=False, deferral_penalty=0, priority=1))
    return {
        "scenario": name,
        "jobs": jobs,
        "regular_hours": regular,
        "max_overtime": dict.fromkeys(regular, 0),
        "overtime_surcharge": dict.fromkeys(regular, 0),
    }


@pytest.mark.parametrize("method", ["optimizer", "greedy"])
@pytest.mark.parametrize(
    "case,optimum",
    [
        ("Original fixture", 155),
        ("Tied quote", 165),
        ("Reduced A capacity", None),
        ("overtime", 120),
        ("deferral", 72),
    ],
)
def test_native_result_against_hand_case(case, optimum, method, tmp_path):
    scenario = scenario_inputs(case)
    input_file = tmp_path / "inputs.json"
    input_file.write_text(json.dumps(scenario))
    jobs = {job["id"]: job for job in scenario["jobs"]}
    inputs = ModelInputs(
        hours={j: job["hours"] for j, job in jobs.items()},
        quotes={(j, c): cost for j, job in jobs.items() for c, cost in job["quotes"].items()},
        regular_hours=scenario["regular_hours"],
        max_overtime=scenario["max_overtime"],
        overtime_surcharge=scenario["overtime_surcharge"],
        can_defer={j: job["can_defer"] for j, job in jobs.items()},
        deferral_penalty={j: job["deferral_penalty"] for j, job in jobs.items()},
    )
    if method == "optimizer":
        result = solve_model(inputs)
    else:
        result = solve_greedy(inputs, {j: job["priority"] for j, job in jobs.items()})

    result_file = tmp_path / "result.json"
    result_file.write_text(json.dumps(result))
    checked = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_project_result.py"), input_file, result_file],
        capture_output=True,
        text=True,
        check=False,
    )
    assert checked.returncode == 0, checked.stdout + checked.stderr
    print(checked.stdout.strip(), result["assignments"], result["deferred_jobs"])

    if method == "greedy" and case in {"Original fixture", "Tied quote", "Reduced A capacity"}:
        assert result["status"] == "GREEDY_FAILED"
        assert result["objective"] is None
        assert result["failed_job"] == "J2"
        assert result["unassigned_jobs"] == ["J2", "J3"]
        assert result["partial_assignments"] == [("J1", "A")]
    elif optimum is None:
        assert result["status"] == "INFEASIBLE"
        assert result["objective"] is None
    else:
        assert result["status"] == ("OPTIMAL" if method == "optimizer" else "GREEDY_FEASIBLE")
        assert result["objective"] == pytest.approx(optimum)
        if case == "overtime":
            assert result["overtime_hours"] == {"A": 1}
            assert result["cash_expenses"] == 120
        if case == "deferral":
            assert result["deferred_jobs"] == ["O"]
            assert result["cash_expenses"] == 60
