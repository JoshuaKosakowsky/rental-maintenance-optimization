"""End-to-end integration tests for the numerical experiment runner."""

import csv
import json
import subprocess
import sys
from pathlib import Path

from rental_maintenance.run import calculate_checksum


def test_workbook_to_runner(tmp_path):
    """Execute all experiments using the actual project workbook."""

    # 1. Identify the project inputs
    project_root = Path(__file__).resolve().parents[1]

    workbook = project_root / "data" / "base" / "rental_maintenance_data_40_jobs.xlsx"

    configuration = project_root / "configs" / "scenarios.toml"

    original_checksum = calculate_checksum(workbook)

    # 2. Execute the complete numerical experiment CLI
    output_directory = tmp_path / "experiment_results"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "rental_maintenance.run",
            "--config",
            str(configuration),
            "--output",
            str(output_directory),
        ],
        cwd=project_root,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stdout + result.stderr

    # 3. Verify that all required output files were generated
    expected_files = {
        "summary.csv",
        "assignments.csv",
        "contractor_utilization.csv",
        "run_metadata.json",
    }

    assert expected_files.issubset({path.name for path in output_directory.iterdir()})

    # 4. Verify that all six experiments were executed
    with (output_directory / "summary.csv").open(encoding="utf-8") as file:
        summaries = {row["scenario"]: row for row in csv.DictReader(file)}

    expected_scenarios = {
        "greedy_base",
        "base",
        "contractor_unavailable",
        "additional_repairs",
        "lower_penalties",
        "higher_penalties",
    }

    assert set(summaries) == expected_scenarios

    # 5. Verify the expected workloads
    assert int(summaries["greedy_base"]["total_jobs"]) == 40
    assert int(summaries["base"]["total_jobs"]) == 40
    assert int(summaries["contractor_unavailable"]["total_jobs"]) == 40
    assert int(summaries["additional_repairs"]["total_jobs"]) == 42

    # 6. Verify scenario capacity and workload
    assert float(summaries["base"]["required_hours"]) == 165
    assert float(summaries["additional_repairs"]["required_hours"]) == 171

    assert float(summaries["base"]["total_capacity_hours"]) == 200

    assert float(summaries["contractor_unavailable"]["total_capacity_hours"]) == 140

    # 7. Verify reproducibility metadata
    with (output_directory / "run_metadata.json").open(encoding="utf-8") as file:
        record = json.load(file)

    assert set(record["results"]) == expected_scenarios

    metadata = record["metadata"]

    assert metadata["input_sha256"] == original_checksum
    assert metadata["configuration_sha256"] == calculate_checksum(configuration)

    # 8. Confirm that the original workbook was not modified
    assert calculate_checksum(workbook) == original_checksum
