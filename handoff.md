# Current handoff

## Repository foundation

The public repository foundation was established for team implementation. Start at the [README](README.md) and [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

- Scope: repository layout, guidance, dependencies, CI/release workflow, planning, security controls, and the disclosed AI reviewer policy.
- Planning: six parent issues, 26 native sub-issues, nine dated milestones, and all eight original proposal comments attached to the relevant issues.
- The original course Word and PDF files remain outside the public checkout.
- Python 3.12.14, Gurobi 13.0.3, pytest, Ruff, uv lock and hashed pip exports are set up.
- JoshKozy has accepted Write access. Its policy permits disclosed review and eligible merges and forbids all code/file edits and pushes.
- The Windows reviewer runtime requires operator setup and verification: [issue #12](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/12).
- [Setup evidence](docs/repository-setup.md) links checks and live GitHub controls.

## November 28 — Scope documentation handoff

Branch: `codex/7-update-project-scope`. Refs #1, #7, #8, #9.

Dora confirmed prior team discussions of the expanded scope. The shared scope, decisions, data assumptions, benchmark and experiments were updated while preserving roles, dates, instructor requirements and infrastructure.

The revised scope includes:

- 40 base repair jobs across 20 rental houses.
- Three contractor companies and a one-week planning period.
- Regular labor capacity and capped overtime.
- Mandatory urgent repairs and priority-based optional deferrals.
- A fixed-order greedy benchmark and optimized base case.
- Contractor C unavailability and two additional urgent repairs.
- Deferral penalty sensitivity of -25% and +25%.

Initial documentation checks compared the existing GitHub documentation and contribution rules with Dora's transferred project context. No local workbook checks or solver runs were performed as part of the original scope documentation change.

Dataset and schema review are tracked under #34 and #38. Numerical experiments and independent solution verification are tracked under #23 and #19.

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

The optimization model and scenario runner were merged through PR #40. Subsequent workbook integration, command-line execution, full numerical experiments, and independent verification are tracked under #23 and #19.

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
- Addressed PR #41 review feedback by explicitly reporting ordered unassigned jobs when the greedy benchmark fails. Added regression coverage distinguishing intentional deferrals from unprocessed repairs while preserving the failure status and null objective.

The greedy benchmark was merged through PR #41. Issue #22 is closed. Final integrated numerical experiments and independent verification remain tracked under #23 and #19.