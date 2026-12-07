# Current handoff

The public repository foundation is ready for team implementation. Start at the
[README](README.md) and [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

## Model and verification sections

Verification on the refreshed report branch passed 52 pytest tests, Ruff lint
and formatting, repository validation and both locked dependency exports.
The ten native hand-case tests also passed again on checker commit `7e8e5a7`.

The December 6 [report draft for Anete](reports/sections/josh-model-and-verification.md) includes all five cases from checker PR #36 at `7e8e5a7`, run with the solver and benchmark on main at `c47c308`. Anete can integrate the model and small-case comparison. Josh will fill the workbook comparison after Izzy posts #23 and he checks those outputs under #19.

- Issue #20 draft on branch `codex/20-model-verification-report` is in
  [Josh's report sections](reports/sections/josh-model-and-verification.md).
  It uses the formulation from PR #35 and independent checks from PR #36.
- Reran `uv run --locked python scripts/check_hand_example.py` (3/3 cases),
  `uv run --locked python scripts/check_solution_example.py` (4/4 sample
  results), and `uv run --locked pytest -q` (24 passed) in the formulation
  worktree with the checker changes.
- The December 2 report for Anete explains the expanded model in
  PR #35, gives the three observed solver outcomes from #18, and documents
  the overtime and optional-deferral cases checked in #19. The linked AI-use
  note covers Josh's contribution. Anete can incorporate these sections now.
  After Izzy posts the integrated runs on #23, Josh verifies them on #19
  and updates the full-workbook comparison.
- On the report checkout, Ruff lint and format, pytest (2 tests),
  `scripts/check_repository.py` and `git diff --check` passed. On checker
  commit `59625e61`, pytest passed 40 tests, the baseline solver output
  passed 3/3 comparisons, and the saved deferral benchmark reproduced
  $60 cash expense and a $72 objective.

## Repository setup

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
