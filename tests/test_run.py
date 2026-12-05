"""Test rental maintenance scenario preparation and execution."""

import csv
import json
import subprocess
from types import SimpleNamespace

import pytest

import rental_maintenance.run as runner
from rental_maintenance.model import ModelInputs
from rental_maintenance.run import (
    calculate_checksum,
    convert_workbook_data,
    get_run_metadata,
    load_configuration,
    prepare_scenario,
    run_all_experiments,
    run_all_scenarios,
    run_greedy_benchmark,
    run_scenario,
    save_results,
)


def scenario_example_inputs():
    """Create a small example for testing scenario changes."""

    # Parameters
    inputs = ModelInputs(
        hours={
            "J1": 2,
            "J2": 3,
            "J3": 1,
            "J4": 2,
            "J5": 2,
        },
        quotes={
            ("J1", "A"): 40,
            ("J1", "B"): 55,
            ("J2", "A"): 75,
            ("J3", "A"): 35,
            ("J3", "B"): 25,
            ("J4", "C"): 50,
            ("J5", "C"): 60,
        },
        regular_hours={
            "A": 4,
            "B": 4,
            "C": 4,
        },
        max_overtime={
            "A": 2,
            "B": 2,
            "C": 2,
        },
        overtime_surcharge={
            "A": 20,
            "B": 25,
            "C": 15,
        },
        can_defer={
            "J1": False,
            "J2": False,
            "J3": True,
            "J4": False,
            "J5": False,
        },
        deferral_penalty={
            "J1": 0,
            "J2": 0,
            "J3": 100,
            "J4": 0,
            "J5": 0,
        },
    )

    base_jobs = {"J1", "J2", "J3"}

    return inputs, base_jobs


def test_base_scenario():
    """Verify that only base repair jobs are selected."""

    inputs, base_jobs = scenario_example_inputs()

    scenario = prepare_scenario(inputs, base_jobs, "base")

    assert set(scenario.hours) == base_jobs
    assert len(scenario.hours) == 3
    assert scenario.regular_hours["C"] == 4


def test_contractor_unavailable():
    """Verify that Contractor C has zero available capacity."""

    inputs, base_jobs = scenario_example_inputs()

    scenario = prepare_scenario(
        inputs,
        base_jobs,
        "contractor_unavailable",
    )

    assert scenario.regular_hours["C"] == 0
    assert scenario.max_overtime["C"] == 0

    assert scenario.regular_hours["A"] == 4
    assert scenario.regular_hours["B"] == 4


def test_additional_repairs():
    """Verify that both additional urgent repairs are included."""

    inputs, base_jobs = scenario_example_inputs()

    scenario = prepare_scenario(
        inputs,
        base_jobs,
        "additional_repairs",
    )

    assert len(scenario.hours) == 5
    assert "J4" in scenario.hours
    assert "J5" in scenario.hours

    assert scenario.can_defer["J4"] is False
    assert scenario.can_defer["J5"] is False

    assert scenario.regular_hours["C"] == 4


def test_lower_penalties():
    """Verify a 25 percent decrease in deferral penalties."""

    inputs, base_jobs = scenario_example_inputs()

    scenario = prepare_scenario(
        inputs,
        base_jobs,
        "lower_penalties",
    )

    assert scenario.deferral_penalty["J3"] == pytest.approx(75)


def test_higher_penalties():
    """Verify a 25 percent increase in deferral penalties."""

    inputs, base_jobs = scenario_example_inputs()

    scenario = prepare_scenario(
        inputs,
        base_jobs,
        "higher_penalties",
    )

    assert scenario.deferral_penalty["J3"] == pytest.approx(125)


def test_original_inputs_unchanged():
    """Verify that scenarios do not modify the original parameters."""

    inputs, base_jobs = scenario_example_inputs()

    prepare_scenario(
        inputs,
        base_jobs,
        "contractor_unavailable",
    )

    prepare_scenario(
        inputs,
        base_jobs,
        "lower_penalties",
    )

    assert inputs.regular_hours["C"] == 4
    assert inputs.max_overtime["C"] == 2
    assert inputs.deferral_penalty["J3"] == 100

    assert len(inputs.hours) == 5


def test_invalid_scenario():
    """Reject an unknown scenario name."""

    inputs, base_jobs = scenario_example_inputs()

    with pytest.raises(ValueError, match="Unknown scenario"):
        prepare_scenario(inputs, base_jobs, "invalid")


def test_run_base_scenario():
    """Verify that the scenario runner produces optimization results."""

    inputs, base_jobs = scenario_example_inputs()

    results = run_scenario(inputs, base_jobs, "base")

    assert results["status"] == "OPTIMAL"
    assert results["has_solution"] is True
    assert results["objective"] == pytest.approx(155)

    assert results["scenario"] == "base"
    assert results["total_jobs"] == 3
    assert results["total_required_hours"] == 6
    assert results["total_capacity"] == 18


def test_run_all_scenarios():
    """Verify that all five scenarios can be executed."""

    inputs, base_jobs = scenario_example_inputs()

    results = run_all_scenarios(inputs, base_jobs)

    assert len(results) == 5

    assert results["base"]["objective"] == pytest.approx(155)

    assert results["additional_repairs"]["objective"] == pytest.approx(265)

    assert results["contractor_unavailable"]["total_capacity"] == 12

    for scenario in results:
        assert results[scenario]["status"] == "OPTIMAL"
        assert results[scenario]["has_solution"] is True
        assert results[scenario]["objective_difference"] == pytest.approx(0)


def test_load_configuration(tmp_path):
    """Verify that a TOML configuration can be loaded."""

    configuration_file = tmp_path / "scenarios.toml"

    configuration_file.write_text(
        "[solver]\nseed = 0\nthreads = 1\n",
        encoding="utf-8",
    )

    configuration = load_configuration(configuration_file)

    assert configuration["solver"]["seed"] == 0
    assert configuration["solver"]["threads"] == 1


def test_calculate_checksum(tmp_path):
    """Verify that input changes produce different checksums."""

    input_file = tmp_path / "input.txt"

    input_file.write_text("Original input", encoding="utf-8")
    original_checksum = calculate_checksum(input_file)

    assert len(original_checksum) == 64

    input_file.write_text("Modified input", encoding="utf-8")
    modified_checksum = calculate_checksum(input_file)

    assert original_checksum != modified_checksum


def test_run_metadata(tmp_path):
    """Verify that reproducibility metadata is recorded."""

    input_file = tmp_path / "input.txt"
    input_file.write_text("Test input", encoding="utf-8")

    configuration = {
        "penalty_multiplier": 1.0,
    }

    metadata = get_run_metadata(
        "base",
        input_file,
        configuration,
    )

    assert metadata["scenario"] == "base"
    assert metadata["python_version"] == "3.12.14"
    assert metadata["gurobi_version"] == "13.0.3"

    assert len(metadata["input_sha256"]) == 64

    assert metadata["configuration"] == configuration
    assert metadata["timestamp_utc"]


def test_scenario_solver_settings():
    """Verify that scenario settings are passed to Gurobi."""

    inputs, base_jobs = scenario_example_inputs()

    # Custom solver parameters
    solver_settings = {
        "mip_gap": 0.001,
        "seed": 42,
        "threads": 1,
    }

    # Run scenario
    results = run_scenario(
        inputs,
        base_jobs,
        "base",
        solver_settings,
    )

    # Verify settings
    solver = results["solver_information"]

    assert solver["mip_gap_tolerance"] == pytest.approx(0.001)
    assert solver["seed"] == 42
    assert solver["threads"] == 1
    assert results["objective"] == pytest.approx(155)


def test_configured_scenario():
    """Verify that scenario changes are controlled by configuration."""

    inputs, base_jobs = scenario_example_inputs()

    scenario_config = {
        "include_additional_repairs": False,
        "unavailable_contractors": ["C"],
        "penalty_multiplier": 0.70,
    }

    # Prepare configured scenario
    scenario = prepare_scenario(
        inputs,
        base_jobs,
        "base",
        scenario_config,
    )

    # Verify configuration changes
    assert set(scenario.hours) == base_jobs
    assert scenario.regular_hours["C"] == 0
    assert scenario.max_overtime["C"] == 0
    assert scenario.deferral_penalty["J3"] == pytest.approx(70)

    # Verify original inputs are unchanged
    assert inputs.regular_hours["C"] == 4
    assert inputs.deferral_penalty["J3"] == 100


def test_configured_scenario_execution():
    """Verify that TOML configuration controls scenario execution."""

    inputs, base_jobs = scenario_example_inputs()

    # Load project configuration
    configuration = load_configuration("configs/scenarios.toml")

    # Use synthetic job IDs for the verification example
    configuration["scenarios"]["additional_repairs"]["additional_job_ids"] = ["J4", "J5"]

    # Run all configured scenarios
    results = run_all_scenarios(
        inputs,
        base_jobs,
        configuration=configuration,
    )

    # Verify scenario results
    assert len(results) == 5
    assert results["base"]["objective"] == pytest.approx(155)
    assert results["base"]["total_jobs"] == 3

    assert results["additional_repairs"]["total_jobs"] == 5
    assert results["additional_repairs"]["objective"] == pytest.approx(265)

    assert results["contractor_unavailable"]["total_capacity"] == 12

    # Verify solver settings
    for result in results.values():
        assert result["status"] == "OPTIMAL"
        assert result["solver_information"]["seed"] == 0
        assert result["solver_information"]["threads"] == 1
        assert result["solver_information"]["mip_gap_tolerance"] == pytest.approx(0.0001)


def test_save_results(tmp_path):
    """Verify that numerical output files are generated."""

    inputs, base_jobs = scenario_example_inputs()

    # Run optimization scenarios
    results = run_all_scenarios(inputs, base_jobs)

    # Example run metadata
    metadata = {
        "python_version": "3.12.14",
        "gurobi_version": "13.0.3",
    }

    # Save output files
    save_results(
        results,
        metadata,
        tmp_path,
    )

    # Verify output files exist
    assert (tmp_path / "summary.csv").exists()
    assert (tmp_path / "assignments.csv").exists()
    assert (tmp_path / "contractor_utilization.csv").exists()
    assert (tmp_path / "run_metadata.json").exists()

    # Verify summary results
    with (tmp_path / "summary.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 5

    base = next(row for row in rows if row["scenario"] == "base")

    assert float(base["objective_usd"]) == pytest.approx(155)
    assert int(base["completed_jobs"]) == 3

    # Verify JSON results
    with (tmp_path / "run_metadata.json").open(encoding="utf-8") as file:
        record = json.load(file)

    assert record["metadata"] == metadata

    assert record["results"]["base"]["objective"] == pytest.approx(155)


def test_save_infeasible_results(tmp_path):
    """Verify that infeasible results are reported honestly."""

    inputs, base_jobs = scenario_example_inputs()

    # Make mandatory job J2 impossible to assign
    inputs.regular_hours["A"] = 0
    inputs.max_overtime["A"] = 0

    # Solve infeasible scenario
    result = run_scenario(
        inputs,
        base_jobs,
        "base",
    )

    assert result["has_solution"] is False

    # Save infeasible results
    save_results(
        {"base": result},
        {},
        tmp_path,
    )

    # Verify summary
    with (tmp_path / "summary.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["status"] == "INFEASIBLE"
    assert rows[0]["objective_usd"] == ""
    assert rows[0]["cash_expenses_usd"] == ""

    # Verify no assignments are reported
    with (tmp_path / "assignments.csv").open(encoding="utf-8") as file:
        assignments = list(csv.DictReader(file))
    assert assignments == []


def test_git_provenance_from_another_directory(
    tmp_path,
    monkeypatch,
):
    """Git provenance should not depend on the current directory."""

    expected_commit = runner.get_git_commit()
    expected_status = runner.get_git_status()

    monkeypatch.chdir(tmp_path)

    assert runner.get_git_commit() == expected_commit
    assert runner.get_git_status() == expected_status


def test_git_provenance_unrelated_repository(
    tmp_path,
    monkeypatch,
):
    """Reject Git provenance from an unrelated parent repository."""

    # Create an unrelated Git repository
    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        capture_output=True,
        check=True,
    )

    # Simulate an extracted project inside that repository
    project_root = tmp_path / "extracted_project"
    project_root.mkdir()

    monkeypatch.setattr(
        runner,
        "get_project_root",
        lambda: project_root,
    )

    assert runner.get_git_commit() is None
    assert runner.get_git_status() is None


def test_git_provenance_source_archive(
    tmp_path,
    monkeypatch,
):
    """Report unknown provenance when no Git checkout exists."""

    monkeypatch.setattr(
        runner,
        "get_project_root",
        lambda: tmp_path,
    )

    monkeypatch.setenv(
        "GIT_CEILING_DIRECTORIES",
        str(tmp_path.parent),
    )

    assert runner.get_git_commit() is None
    assert runner.get_git_status() is None


def test_git_provenance_without_git(monkeypatch):
    """Handle an environment where Git is not installed."""

    def missing_git(*args, **kwargs):
        raise FileNotFoundError("Git is unavailable.")

    monkeypatch.setattr(
        runner.subprocess,
        "run",
        missing_git,
    )

    assert runner.get_git_commit() is None
    assert runner.get_git_status() is None


def workbook_example_data():
    """Create workbook-style records for integration testing."""

    inputs, base_jobs = scenario_example_inputs()

    # Job records
    jobs = {
        j: SimpleNamespace(
            hours=inputs.hours[j],
            priority=2 if inputs.can_defer[j] else 1,
            can_defer=inputs.can_defer[j],
            deferral_penalty=inputs.deferral_penalty[j],
            base_job=j in base_jobs,
        )
        for j in inputs.hours
    }

    # Contractor records
    contractors = {
        c: SimpleNamespace(
            regular_hours=inputs.regular_hours[c],
            max_overtime=inputs.max_overtime[c],
            overtime_surcharge=inputs.overtime_surcharge[c],
        )
        for c in inputs.regular_hours
    }

    # Eligible contractor quotes
    quotes_by_job = {}

    for (j, c), cost in inputs.quotes.items():
        quotes_by_job.setdefault(j, {})[c] = cost

    return SimpleNamespace(
        jobs=jobs,
        contractors=contractors,
        quotes_by_job=quotes_by_job,
    )


def test_convert_workbook_data():
    """Verify that workbook parameters are transferred correctly."""

    data = workbook_example_data()

    expected_inputs, expected_base_jobs = scenario_example_inputs()

    inputs, base_jobs, priorities = convert_workbook_data(data)

    # Verify model parameters
    assert inputs.hours == expected_inputs.hours
    assert inputs.quotes == expected_inputs.quotes
    assert inputs.regular_hours == expected_inputs.regular_hours
    assert inputs.max_overtime == expected_inputs.max_overtime
    assert inputs.overtime_surcharge == expected_inputs.overtime_surcharge
    assert inputs.can_defer == expected_inputs.can_defer
    assert inputs.deferral_penalty == expected_inputs.deferral_penalty

    # Verify job selection
    assert base_jobs == expected_base_jobs

    # Verify priorities
    assert priorities == {
        "J1": 1,
        "J2": 1,
        "J3": 2,
        "J4": 1,
        "J5": 1,
    }


def test_convert_zero_cost_quote():
    """Preserve eligibility when a contractor quote is zero."""

    data = workbook_example_data()

    data.quotes_by_job["J1"]["A"] = 0

    inputs, _, _ = convert_workbook_data(data)

    assert ("J1", "A") in inputs.quotes
    assert inputs.quotes[("J1", "A")] == 0

    # Missing quotes remain ineligible
    assert ("J1", "C") not in inputs.quotes


def test_convert_job_without_quotes():
    """Retain jobs that do not have eligible contractors."""

    data = workbook_example_data()

    del data.quotes_by_job["J2"]

    inputs, base_jobs, _ = convert_workbook_data(data)

    assert "J2" in inputs.hours
    assert "J2" in base_jobs

    assert not any(j == "J2" for j, c in inputs.quotes)


@pytest.mark.parametrize("priority", [None, 0, 4, True])
def test_convert_invalid_priority(priority):
    """Reject missing or invalid repair priorities."""

    data = workbook_example_data()

    data.jobs["J1"].priority = priority

    with pytest.raises(ValueError, match="priority"):
        convert_workbook_data(data)


def test_convert_priority_one_deferral():
    """Reject optional deferral for a priority 1 repair."""

    data = workbook_example_data()

    data.jobs["J1"].can_defer = True

    with pytest.raises(ValueError, match="must be mandatory"):
        convert_workbook_data(data)


@pytest.mark.parametrize(
    "field, message",
    [
        ("can_defer", "deferral eligibility"),
        ("deferral_penalty", "deferral penalty"),
        ("base_job", "base job flag"),
    ],
)
def test_convert_missing_job_parameters(field, message):
    """Reject incomplete job parameters."""

    data = workbook_example_data()

    setattr(data.jobs["J1"], field, None)

    with pytest.raises(ValueError, match=message):
        convert_workbook_data(data)


@pytest.mark.parametrize(
    "field, message",
    [
        ("max_overtime", "overtime limit"),
        ("overtime_surcharge", "overtime surcharge"),
    ],
)
def test_convert_missing_contractor_parameters(field, message):
    """Reject incomplete contractor parameters."""

    data = workbook_example_data()

    setattr(data.contractors["A"], field, None)

    with pytest.raises(ValueError, match=message):
        convert_workbook_data(data)


def test_convert_no_base_jobs():
    """Reject a workbook without selected base repairs."""

    data = workbook_example_data()

    for job in data.jobs.values():
        job.base_job = False

    with pytest.raises(ValueError, match="No base repair jobs"):
        convert_workbook_data(data)


def test_run_greedy_benchmark():
    """Verify that the benchmark uses the base workload."""

    data = workbook_example_data()

    inputs, base_jobs, priorities = convert_workbook_data(data)

    greedy = run_greedy_benchmark(
        inputs,
        base_jobs,
        priorities,
    )

    optimized = run_scenario(
        inputs,
        base_jobs,
        "base",
    )

    assert greedy["scenario"] == "greedy_base"
    assert greedy["status"] == "GREEDY_FEASIBLE"
    assert greedy["has_solution"] is True

    # Verify equivalent input workloads
    assert set(greedy["job_ids"]) == base_jobs
    assert greedy["job_ids"] == optimized["job_ids"]
    assert greedy["total_jobs"] == optimized["total_jobs"]
    assert greedy["total_required_hours"] == optimized["total_required_hours"]
    assert greedy["total_capacity"] == optimized["total_capacity"]

    # Verify independently expected costs
    assert greedy["objective"] == pytest.approx(160)
    assert optimized["objective"] == pytest.approx(155)

    # Verify completed workloads
    assert greedy["completed_jobs"] == 3
    assert optimized["completed_jobs"] == 3
    assert greedy["deferred_jobs"] == []
    assert optimized["deferred_jobs"] == []


def test_run_all_experiments():
    """Verify execution of all six numerical experiments."""

    data = workbook_example_data()

    inputs, base_jobs, priorities = convert_workbook_data(data)

    configuration = load_configuration("configs/scenarios.toml")

    # Use the synthetic additional repair IDs
    configuration["scenarios"]["additional_repairs"]["additional_job_ids"] = ["J4", "J5"]

    results = run_all_experiments(
        inputs,
        base_jobs,
        priorities,
        configuration,
    )

    assert len(results) == 6

    assert set(results) == {
        "greedy_base",
        "base",
        "contractor_unavailable",
        "additional_repairs",
        "lower_penalties",
        "higher_penalties",
    }

    assert results["greedy_base"]["status"] == "GREEDY_FEASIBLE"
    assert results["greedy_base"]["objective"] == pytest.approx(160)

    assert results["base"]["objective"] == pytest.approx(155)
    assert results["additional_repairs"]["objective"] == pytest.approx(265)

    assert results["additional_repairs"]["total_jobs"] == 5
    assert results["contractor_unavailable"]["total_capacity"] == 12

    # Every synthetic scenario has a feasible solution
    for result in results.values():
        assert result["has_solution"] is True


def test_save_greedy_results(tmp_path):
    """Export benchmark results without Gurobi-specific statistics."""

    data = workbook_example_data()

    inputs, base_jobs, priorities = convert_workbook_data(data)

    greedy = run_greedy_benchmark(
        inputs,
        base_jobs,
        priorities,
    )

    save_results(
        {"greedy_base": greedy},
        {},
        tmp_path,
    )

    # Verify summary
    with (tmp_path / "summary.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["scenario"] == "greedy_base"
    assert rows[0]["status"] == "GREEDY_FEASIBLE"
    assert float(rows[0]["objective_usd"]) == pytest.approx(160)

    # Solver-specific fields do not apply to greedy
    assert rows[0]["objective_bound_usd"] == ""
    assert rows[0]["optimality_gap"] == ""
    assert rows[0]["runtime_seconds"] == ""

    # Verify assignments
    with (tmp_path / "assignments.csv").open(encoding="utf-8") as file:
        assignments = list(csv.DictReader(file))

    assert len(assignments) == 3

    # Verify raw result
    with (tmp_path / "run_metadata.json").open(encoding="utf-8") as file:
        record = json.load(file)

    assert record["results"]["greedy_base"]["objective"] == pytest.approx(160)


def test_save_greedy_failure(tmp_path):
    """Retain failure diagnostics without reporting a feasible solution."""

    data = workbook_example_data()

    inputs, base_jobs, priorities = convert_workbook_data(data)

    # Remove A's overtime capacity to create a greedy dead end
    inputs.max_overtime["A"] = 0

    greedy = run_greedy_benchmark(
        inputs,
        base_jobs,
        priorities,
    )

    assert greedy["status"] == "GREEDY_FAILED"
    assert greedy["has_solution"] is False
    assert greedy["objective"] is None

    save_results(
        {"greedy_base": greedy},
        {},
        tmp_path,
    )

    # Verify that no completed objective is reported
    with (tmp_path / "summary.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert rows[0]["status"] == "GREEDY_FAILED"
    assert rows[0]["objective_usd"] == ""
    assert rows[0]["cash_expenses_usd"] == ""

    # Partial work must not appear as a feasible assignment
    with (tmp_path / "assignments.csv").open(encoding="utf-8") as file:
        assignments = list(csv.DictReader(file))

    assert assignments == []

    # Verify that failure diagnostics remain available
    with (tmp_path / "run_metadata.json").open(encoding="utf-8") as file:
        record = json.load(file)

    result = record["results"]["greedy_base"]

    assert result["failed_job"] == "J2"
    assert result["unassigned_jobs"] == ["J2", "J3"]
    assert result["partial_assignments"] == [["J1", "A"]]
    assert result["objective"] is None
