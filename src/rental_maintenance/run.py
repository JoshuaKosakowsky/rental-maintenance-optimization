"""Configure and run rental maintenance optimization scenarios."""

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import tomllib
from datetime import UTC, datetime
from math import isfinite
from pathlib import Path

import gurobipy as gp

from rental_maintenance.baseline import solve_greedy
from rental_maintenance.model import ModelInputs, solve_model, validate_inputs

# Scenario names
SCENARIOS = (
    "base",
    "contractor_unavailable",
    "additional_repairs",
    "lower_penalties",
    "higher_penalties",
)


def convert_workbook_data(data):
    """Convert validated workbook records into model parameters."""

    # 1. Initialize job parameters
    hours = {}
    can_defer = {}
    deferral_penalty = {}
    priorities = {}
    base_jobs = set()

    # 2. Read and validate job parameters
    for j, job in data.jobs.items():
        if type(job.priority) is not int or job.priority not in (1, 2, 3):
            raise ValueError(f"Invalid or missing priority for job {j}.")

        if not isinstance(job.can_defer, bool):
            raise ValueError(f"Missing deferral eligibility for job {j}.")

        if job.deferral_penalty is None:
            raise ValueError(f"Missing deferral penalty for job {j}.")

        if not isinstance(job.base_job, bool):
            raise ValueError(f"Missing base job flag for job {j}.")

        if job.priority == 1 and job.can_defer:
            raise ValueError(f"Priority 1 job {j} must be mandatory.")

        hours[j] = job.hours
        can_defer[j] = job.can_defer
        deferral_penalty[j] = job.deferral_penalty
        priorities[j] = job.priority

        if job.base_job:
            base_jobs.add(j)

    # 3. Initialize contractor parameters
    regular_hours = {}
    max_overtime = {}
    overtime_surcharge = {}

    # 4. Read and validate contractor parameters
    for c, contractor in data.contractors.items():
        if contractor.max_overtime is None:
            raise ValueError(f"Missing overtime limit for contractor {c}.")

        if contractor.overtime_surcharge is None:
            raise ValueError(f"Missing overtime surcharge for contractor {c}.")

        regular_hours[c] = contractor.regular_hours
        max_overtime[c] = contractor.max_overtime
        overtime_surcharge[c] = contractor.overtime_surcharge

    # 5. Convert eligible quotes into indexed parameters
    quotes = {
        (j, c): cost for j, options in data.quotes_by_job.items() for c, cost in options.items()
    }

    # 6. Create model inputs
    inputs = ModelInputs(
        hours=hours,
        quotes=quotes,
        regular_hours=regular_hours,
        max_overtime=max_overtime,
        overtime_surcharge=overtime_surcharge,
        can_defer=can_defer,
        deferral_penalty=deferral_penalty,
    )

    # 7. Validate the converted parameters
    validate_inputs(inputs)

    if not base_jobs:
        raise ValueError("No base repair jobs were selected.")

    return inputs, base_jobs, priorities


def prepare_scenario(
    inputs: ModelInputs,
    base_jobs: set[str],
    scenario: str,
    scenario_config: dict | None = None,
) -> ModelInputs:
    """Prepare model parameters for a selected scenario."""

    # Validate scenario
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")

    if not base_jobs or not base_jobs.issubset(inputs.hours):
        raise ValueError("Invalid base job selection.")

    # Default scenario configuration
    if scenario_config is None:
        scenario_config = {
            "include_additional_repairs": scenario == "additional_repairs",
            "additional_job_ids": sorted(set(inputs.hours) - base_jobs),
            "unavailable_contractors": (["C"] if scenario == "contractor_unavailable" else []),
            "penalty_multiplier": {
                "lower_penalties": 0.75,
                "higher_penalties": 1.25,
            }.get(scenario, 1.0),
        }

    # Sets and indices
    jobs = set(base_jobs)

    # Include additional urgent repairs
    if scenario_config["include_additional_repairs"]:
        additional_jobs = set(scenario_config["additional_job_ids"])

        if len(additional_jobs) != 2:
            raise ValueError("Expected two additional repair jobs.")

        if additional_jobs & base_jobs:
            raise ValueError("Additional jobs overlap with base jobs.")

        if not additional_jobs.issubset(inputs.hours):
            raise ValueError("Additional repair jobs are missing.")

        for j in additional_jobs:
            if inputs.can_defer[j]:
                raise ValueError(f"Additional repair {j} must be mandatory.")

        jobs.update(additional_jobs)

    # Job parameters
    hours = {j: inputs.hours[j] for j in inputs.hours if j in jobs}

    quotes = {(j, c): cost for (j, c), cost in inputs.quotes.items() if j in jobs}

    can_defer = {j: inputs.can_defer[j] for j in hours}

    deferral_penalty = {j: inputs.deferral_penalty[j] for j in hours}

    # Contractor parameters
    regular_hours = inputs.regular_hours.copy()
    max_overtime = inputs.max_overtime.copy()
    overtime_surcharge = inputs.overtime_surcharge.copy()

    # Apply contractor availability changes
    for c in scenario_config["unavailable_contractors"]:
        if c not in regular_hours:
            raise ValueError(f"Unknown contractor: {c}")

        regular_hours[c] = 0
        max_overtime[c] = 0

    # Apply deferral penalty changes
    penalty_multiplier = scenario_config["penalty_multiplier"]

    if not isfinite(penalty_multiplier) or penalty_multiplier < 0:
        raise ValueError("Invalid penalty multiplier.")

    for j in hours:
        if can_defer[j]:
            deferral_penalty[j] *= penalty_multiplier

    # Return scenario parameters
    return ModelInputs(
        hours=hours,
        quotes=quotes,
        regular_hours=regular_hours,
        max_overtime=max_overtime,
        overtime_surcharge=overtime_surcharge,
        can_defer=can_defer,
        deferral_penalty=deferral_penalty,
    )


def run_scenario(
    inputs: ModelInputs,
    base_jobs: set[str],
    scenario: str,
    solver_settings: dict | None = None,
    scenario_config: dict | None = None,
):
    """Solve a selected rental maintenance scenario."""

    # Prepare scenario parameters
    scenario_inputs = prepare_scenario(
        inputs,
        base_jobs,
        scenario,
        scenario_config,
    )

    # Default solver parameters
    if solver_settings is None:
        solver_settings = {
            "mip_gap": 0.0001,
            "seed": 0,
            "threads": 1,
        }

    # Solve optimization model
    results = solve_model(
        scenario_inputs,
        mip_gap=solver_settings["mip_gap"],
        seed=solver_settings["seed"],
        threads=solver_settings["threads"],
    )

    # Record scenario information
    results["scenario"] = scenario
    results["job_ids"] = list(scenario_inputs.hours)
    results["total_jobs"] = len(scenario_inputs.hours)
    results["total_required_hours"] = sum(scenario_inputs.hours.values())

    results["regular_capacity"] = sum(scenario_inputs.regular_hours.values())

    results["overtime_capacity"] = sum(scenario_inputs.max_overtime.values())

    results["total_capacity"] = results["regular_capacity"] + results["overtime_capacity"]

    return results


def run_all_scenarios(
    inputs: ModelInputs,
    base_jobs: set[str],
    solver_settings: dict | None = None,
    configuration: dict | None = None,
):
    """Solve all optimization scenarios using the same input data."""

    # Read configuration settings
    if configuration is not None:
        solver_settings = configuration["solver"]

    # Store numerical results
    results = {}

    # Run each scenario independently
    for scenario in SCENARIOS:
        scenario_config = None

        if configuration is not None:
            scenario_config = configuration["scenarios"][scenario]

        results[scenario] = run_scenario(
            inputs,
            base_jobs,
            scenario,
            solver_settings,
            scenario_config,
        )

    return results


def run_greedy_benchmark(
    inputs: ModelInputs,
    base_jobs: set[str],
    priorities: dict[str, int],
    scenario_config: dict | None = None,
):
    """Run the greedy benchmark using the normal base inputs."""

    # 1. Prepare the same inputs as the optimized base case
    scenario_inputs = prepare_scenario(
        inputs,
        base_jobs,
        "base",
        scenario_config,
    )

    # 2. Select priorities for the base workload
    scenario_priorities = {j: priorities[j] for j in scenario_inputs.hours}

    # 3. Execute the greedy benchmark
    results = solve_greedy(
        scenario_inputs,
        scenario_priorities,
    )

    # 4. Record scenario information
    results["scenario"] = "greedy_base"
    results["job_ids"] = list(scenario_inputs.hours)
    results["total_jobs"] = len(scenario_inputs.hours)

    results["total_required_hours"] = sum(scenario_inputs.hours.values())

    results["regular_capacity"] = sum(scenario_inputs.regular_hours.values())

    results["overtime_capacity"] = sum(scenario_inputs.max_overtime.values())

    results["total_capacity"] = results["regular_capacity"] + results["overtime_capacity"]

    return results


def run_all_experiments(
    inputs: ModelInputs,
    base_jobs: set[str],
    priorities: dict[str, int],
    configuration: dict,
):
    """Run the greedy benchmark and all optimization scenarios."""

    # 1. Run the greedy base benchmark
    results = {
        "greedy_base": run_greedy_benchmark(
            inputs,
            base_jobs,
            priorities,
            configuration["scenarios"]["base"],
        )
    }

    # 2. Run all five optimization scenarios
    results.update(
        run_all_scenarios(
            inputs,
            base_jobs,
            configuration=configuration,
        )
    )

    return results


def load_configuration(path: str | Path):
    """Load the scenario configuration file."""

    with Path(path).open("rb") as file:
        configuration = tomllib.load(file)

    return configuration


def calculate_checksum(path: str | Path):
    """Calculate the SHA-256 checksum of an input file."""

    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def get_project_root() -> Path:
    """Identify the project root from the package location."""

    return Path(__file__).resolve().parents[2]


def get_git_commit():
    """Identify the Git commit of the actual project checkout."""

    project_root = get_project_root()

    try:
        # Verify that Git belongs to this project
        root_result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=False,
        )

        if root_result.returncode != 0:
            return None

        git_root = Path(root_result.stdout.strip()).resolve()

        if git_root != project_root.resolve():
            return None

        # Identify the project commit
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            return None

        return result.stdout.strip()

    except OSError:
        return None


def get_git_status():
    """Record uncommitted changes in the project working tree."""

    project_root = get_project_root()

    # Confirm that the project has valid Git provenance
    if get_git_commit() is None:
        return None

    try:
        result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=False,
        )

        if result.returncode != 0:
            return None

        return result.stdout.strip()

    except OSError:
        return None


def get_run_metadata(
    scenario: str,
    input_path: str | Path,
    configuration: dict,
):
    """Record information needed to reproduce an analysis run."""

    # Software versions
    python_version = platform.python_version()

    gurobi_version = ".".join(str(version) for version in gp.gurobi.version())

    # Input file information
    input_checksum = calculate_checksum(input_path)

    # Run metadata
    metadata = {
        "scenario": scenario,
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "git_commit": get_git_commit(),
        "git_working_tree_status": get_git_status(),
        "python_version": python_version,
        "gurobi_version": gurobi_version,
        "input_file": str(input_path),
        "input_sha256": input_checksum,
        "configuration": configuration,
    }

    return metadata


def write_csv(path: Path, rows: list, fieldnames: list):
    """Write numerical results to a CSV file."""

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(rows)


def save_results(
    results: dict,
    metadata: dict,
    output_directory: str | Path,
):
    """Save scenario results and reproducibility information."""

    # Create output directory
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    # Initialize output tables
    summary_rows = []
    assignment_rows = []
    contractor_rows = []

    # Process each scenario
    for scenario, result in results.items():
        # Solver information
        solver = result.get("solver_information", {})

        # Scenario summary
        summary_rows.append(
            {
                "scenario": scenario,
                "status": result["status"],
                "has_solution": result["has_solution"],
                "objective_usd": result["objective"],
                "repair_cost_usd": result.get("repair_cost"),
                "overtime_cost_usd": result.get("overtime_cost"),
                "deferral_cost_usd": result.get("deferral_cost"),
                "cash_expenses_usd": result.get("cash_expenses"),
                "total_jobs": result["total_jobs"],
                "completed_jobs": result.get("completed_jobs"),
                "deferred_jobs": result.get("deferred_count"),
                "deferred_hours": result.get("deferred_hours"),
                "required_hours": result["total_required_hours"],
                "regular_capacity_hours": result["regular_capacity"],
                "overtime_capacity_hours": result["overtime_capacity"],
                "total_capacity_hours": result["total_capacity"],
                "objective_bound_usd": solver.get("objective_bound"),
                "optimality_gap": solver.get("optimality_gap"),
                "runtime_seconds": solver.get("runtime_seconds"),
            }
        )

        # Do not report assignments for infeasible scenarios
        if not result["has_solution"]:
            continue

        # Completed repair assignments
        for j, c in result["assignments"]:
            assignment_rows.append(
                {
                    "scenario": scenario,
                    "job_id": j,
                    "contractor_id": c,
                    "status": "Assigned",
                }
            )

        # Deferred repairs
        for j in result["deferred_jobs"]:
            assignment_rows.append(
                {
                    "scenario": scenario,
                    "job_id": j,
                    "contractor_id": "",
                    "status": "Deferred",
                }
            )

        # Contractor labor utilization
        for c in result["assigned_hours"]:
            contractor_rows.append(
                {
                    "scenario": scenario,
                    "contractor_id": c,
                    "assigned_hours": result["assigned_hours"][c],
                    "regular_hours_used": result["regular_hours_used"][c],
                    "overtime_hours": result["overtime_hours"][c],
                }
            )

    # Output 1: Scenario cost and performance summary
    write_csv(
        output_directory / "summary.csv",
        summary_rows,
        [
            "scenario",
            "status",
            "has_solution",
            "objective_usd",
            "repair_cost_usd",
            "overtime_cost_usd",
            "deferral_cost_usd",
            "cash_expenses_usd",
            "total_jobs",
            "completed_jobs",
            "deferred_jobs",
            "deferred_hours",
            "required_hours",
            "regular_capacity_hours",
            "overtime_capacity_hours",
            "total_capacity_hours",
            "objective_bound_usd",
            "optimality_gap",
            "runtime_seconds",
        ],
    )

    # Output 2: Individual repair assignments
    write_csv(
        output_directory / "assignments.csv",
        assignment_rows,
        [
            "scenario",
            "job_id",
            "contractor_id",
            "status",
        ],
    )

    # Output 3: Contractor labor utilization
    write_csv(
        output_directory / "contractor_utilization.csv",
        contractor_rows,
        [
            "scenario",
            "contractor_id",
            "assigned_hours",
            "regular_hours_used",
            "overtime_hours",
        ],
    )

    # Output 4: Reproducibility metadata
    run_record = {
        "metadata": metadata,
        "results": results,
    }

    with (output_directory / "run_metadata.json").open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            run_record,
            file,
            indent=4,
            allow_nan=False,
        )


def main():
    """Run all rental maintenance numerical experiments."""

    # 1. Read command-line arguments
    parser = argparse.ArgumentParser(description="Run rental maintenance numerical experiments.")

    parser.add_argument(
        "--config",
        type=Path,
        default=Path("configs/scenarios.toml"),
        help="Scenario configuration file.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("outputs"),
        help="Directory for numerical results.",
    )

    args = parser.parse_args()

    # 2. Load the scenario configuration
    project_root = get_project_root()

    configuration_path = project_root / args.config

    configuration = load_configuration(configuration_path)

    # 3. Identify the common workbook
    workbook_paths = {
        (project_root / configuration["scenarios"][scenario]["workbook"]).resolve()
        for scenario in SCENARIOS
    }

    if len(workbook_paths) != 1:
        raise ValueError("All scenarios must use the same source workbook.")

    input_path = workbook_paths.pop()

    if not input_path.is_file():
        raise FileNotFoundError(f"Workbook not found: {input_path}")

    # 4. Load and convert workbook data
    from rental_maintenance.data import load_workbook_data

    data = load_workbook_data(input_path)

    inputs, base_jobs, priorities = convert_workbook_data(data)

    # 5. Record reproducibility information
    metadata = get_run_metadata(
        "all_experiments",
        input_path,
        configuration,
    )

    metadata["configuration_file"] = str(configuration_path)
    metadata["configuration_sha256"] = calculate_checksum(configuration_path)

    # 6. Run numerical experiments
    results = run_all_experiments(
        inputs,
        base_jobs,
        priorities,
        configuration,
    )

    # 7. Save numerical results
    output_directory = project_root / args.output

    save_results(
        results,
        metadata,
        output_directory,
    )

    # 8. Display experiment results
    print("\nRental Maintenance Numerical Experiments")
    print("-" * 60)

    for scenario, result in results.items():
        status = result["status"]
        objective = result["objective"]

        if result["has_solution"]:
            print(f"{scenario:25s} | {status:16s} | ${objective:,.2f}")
        else:
            print(f"{scenario:25s} | {status:16s} | No solution")

    print("-" * 60)
    print(f"Results saved to: {output_directory}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
