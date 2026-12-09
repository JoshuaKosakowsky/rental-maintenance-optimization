"""Check one native solver or benchmark result against independent scenario inputs."""

import argparse
import json
from pathlib import Path

from rental_maintenance.verify import Job, verify_project_result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Independent inputs for one scenario")
    parser.add_argument("results", type=Path, help="Raw result or run_metadata.json")
    args = parser.parse_args()
    try:
        inputs = read_json(args.inputs)
        jobs = {}
        for row in inputs["jobs"]:
            job_id = row["id"]
            if job_id in jobs:
                raise ValueError(f"Duplicate job ID {job_id}")
            jobs[job_id] = Job(
                row["hours"],
                row["quotes"],
                row["can_defer"],
                row["deferral_penalty"],
                row["priority"],
            )
        record = read_json(args.results)
        scenario = inputs["scenario"]
        if "results" in record:
            record = record["results"][scenario]
        if "scenario" in record and record["scenario"] != scenario:
            raise ValueError("Result belongs to a different scenario")
        checked = verify_project_result(
            jobs,
            inputs["regular_hours"],
            inputs["max_overtime"],
            inputs["overtime_surcharge"],
            record,
        )
        if checked.errors:
            raise ValueError(" / ".join(checked.errors))
        status = record["status"]
        if checked.recomputed_cost is not None:
            print(
                f"PASS | {scenario} | {status} | cash ${checked.cash_expenses:.2f} | "
                f"objective ${checked.recomputed_cost:.2f}"
            )
        elif status == "GREEDY_FAILED":
            print(f"PASS | {scenario} | greedy dead end at {record['failed_job']} | no objective")
        else:
            print(f"PASS | {scenario} | {status} | no incumbent; status consistency only")
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as exc:
        print(f"FAIL | {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
