"""Test rental maintenance scenario preparation and execution."""

import csv
import json
import subprocess

import pytest

import rental_maintenance.run as runner
from rental_maintenance.model import ModelInputs
from rental_maintenance.run import (
    calculate_checksum,
    get_run_metadata,
    load_configuration,
    prepare_scenario,
    run_all_scenarios,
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
