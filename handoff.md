# Current handoff

## PR #38 after the solver and benchmark merges

The loader branch includes `main` at `c47c308`. The combined suite passed all
72 tests on Windows with Python 3.12.14. Ruff, repository validation and both
dependency export checks passed. Reading Dora’s original base and outage
workbooks through the CLI returned 42 jobs, 3 contractors, 77 quotes and zero
jobs without quotes for each. Both SHA-256 hashes matched before and after.

On December 7, the loader at `0e0f89c` failed 19 of 20 loader tests because
it rejected files outside the current directory. Restoring the documented
local path behavior passed all 20 loader tests and all 72 tests on the branch.
Both original workbooks again passed the CLI check with unchanged SHA-256 hashes.
Izzy can use the updated branch for the integrated runs under #23.

## Workbook path review for PR #38

CodeQL traced the positional argument in the local validation command to the
read-only workbook open. The operator chooses that file. Review of the CLI and
workflow found no external request or workbook cell supplying the filename.
The [input contract](data/workbook-inputs.md) describes the supported paths.
Izzy [confirmed the runner uses an operator-selected local TOML file](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/38#pullrequestreview-6216172275).
This is the caller reviewed for [alert 1](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/security/code-scanning/1).

The CLI tests cover a relative filename and an absolute filename outside the
working directory and compare the workbook bytes before and after reading.
Both workbooks from PR #34 at `2b8991ed` yielded 42 jobs, 3 companies and
77 quotes apiece. The loader API and workbook schema are the same.

The public repository foundation is ready for team implementation. Start at the
[README](README.md) and [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

- Scope: repository layout, guidance, dependencies, CI/release workflow, planning,
  security controls, and the disclosed AI reviewer policy.
- Planning: six parent issues, 26 native sub-issues, nine dated milestones, and
  all eight original proposal comments attached to the relevant issues.
- Dataset, mathematical model, optimizer, benchmark, results, and final report
  remain assigned team tasks. No project results are claimed by the setup tests.
- The original Word and PDF remain outside the public checkout.
- Python 3.12.14, Gurobi 13.0.3, pytest, Ruff, uv lock and hashed pip exports are set up.
- JoshKozy has accepted Write access. Its policy permits disclosed review and
  eligible merges and forbids all code/file edits and pushes.
- The Windows reviewer runtime still needs operator setup and verification:
  [issue #12](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/12).
- Joshua will invite classmates and map their handles to the documented human leads.
- First team decisions: overtime, repair priority, the Thanksgiving writing date,
  and Track A recording details; see scope parent #1. Original dates are preserved.
- [Setup evidence](docs/repository-setup.md) links checks and live GitHub controls.

## Workbook input code

- Branch `codex/13-workbook-inputs` starts from `main`. The loader and CLI read
  user-supplied XLSX files using the proposed [workbook contract](data/workbook-inputs.md).
  The two workbooks from [draft PR #34](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/34)
  served as verification inputs.
- On Windows with Python 3.12.14, the locked install, Ruff lint and format
  checks, 20 pytest tests, repository checks, and dependency export checks
  passed. Each draft workbook loaded with 42 jobs, 3 contractors, and 77 quotes.
  The 40 base jobs totaled 165 hours. Contractor C's regular and overtime
  hours changed from 40 and 20 to zero in the disruption workbook.
- The loader processed 100,042 jobs, 250 contractors, and 200,084 quotes in
  about 8 seconds from a 4.54 MiB generated workbook. This measured validation and
  indexing. Model feasibility and solve time require separate evidence.
- Agree on the schema and scope before wiring the loader into the model. The
  loader preserves the draft workload, overtime, and deferral fields for a
  later runner to interpret.

## December 2 — Optimization model and scenario runner handoff

Branch: `feat/21-optimization-model`. Refs #21, PR #40.

Implemented:
- Reusable Gurobi optimization model with contractor eligibility, capacity, overtime, and repair deferral constraints.
- Configurable scenario runner covering the base case, contractor outage, additional urgent repairs, and deferral penalty sensitivity.
- CSV and JSON output generation, solver information, input checksums, and reproducibility metadata.
- Git provenance corrections following PR #40 review, including project-root validation and handling unavailable Git information.

Verification:
- Python 3.12.14 and Gurobi 13.0.3.
- All 41 automated tests passed locally on Windows.
- Ruff linting and formatting checks passed.
- Repository validation passed for 58 files.
- Verified small hand-calculated optimization examples and tested Git provenance under different working-directory and source-archive conditions.

Remaining work:
- Integrate the approved workbook loader.
- Complete command-line execution.
- Execute the full project dataset.
- Integrate independent feasibility and cost verification.

The standalone implementation is ready for further review. Full project numerical results have not yet been generated.

## Fixed-order greedy benchmark — Issue #22

- Branch: `feat/22-greedy-benchmark`.
- Implemented a reusable greedy benchmark in `src/rental_maintenance/baseline.py`.
- Processes repairs in priority order, using job ID to break priority ties.
- Selects eligible contractors based on remaining capacity and incremental assignment cost, including overtime premiums. Equal-cost contractor choices are resolved by contractor ID.
- Allows eligible repair deferrals when the penalty is strictly lower than the available assignment cost or when no feasible assignment exists.
- Reports unsuccessful benchmark execution when a mandatory repair cannot be assigned.
- Returns assignments, deferred repairs, contractor utilization, repair costs, overtime costs, deferral penalties, and total modeled objective for successful runs.
- Added 11 automated benchmark tests covering eligibility, priority ordering, tie-breaking, capacity, overtime, deferral, and greedy failure.
- Confirmed that the greedy benchmark can fail on the three-job fixture even though the optimization model finds a feasible $155 solution.
- Combined verification: 52/52 pytest tests passed on Windows with Python 3.12.14. Ruff linting, formatting, and repository validation for 60 files also passed.
- Remaining work: integrate the approved workbook loader, connect the benchmark to the scenario runner, execute the project dataset, and complete independent verification.
- Addressed PR #41 review feedback by explicitly reporting ordered unassigned jobs when the greedy benchmark fails. Added regression coverage distinguishing intentional deferrals from unprocessed repairs while preserving the failure status and null objective.
