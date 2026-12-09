# Current handoff

## Repository foundation

The public repository foundation was established for team implementation.
Start at the [README](README.md) and
[Project](https://github.com/users/JoshuaKosakowsky/projects/3).

## Independent solution checker

PR #36 includes the refreshed #35 branch at `94955c1`. All ten fresh outputs
from the optimizer and benchmark on main at `cd06c17` passed the checker. All 120 tests passed on Windows, along with the three-case
hand enumeration, Ruff lint and format checks, repository validation and both locked exports.
The [five-case results and rerun command](docs/verification.md#five-cases-against-the-merged-solver-and-benchmark)
are ready for team review. Josh will verify Izzy’s integrated workbook outputs after she posts them on #23.

- The #19 checker builds on the #17 formulation and validates required jobs,
  eligible quotes, capacity, status, and cost for the baseline. The
  [verification instructions](docs/verification.md) document the runnable fixture
  and sample result format.
- On Windows, `uv run --locked python scripts/check_solution_example.py`
  verified 4/4 result records. The enumeration of hand cases passed 3/3.
  `uv run --locked pytest` passed 24 tests, including the environment checks.
  Ruff lint and format checks, the repository check, and the dependency
  export checks also passed.
- The expanded [project result checker](docs/verification.md#check-a-project-result)
  accepts Izzy's solver and greedy result formats. Both methods were exercised
  on five small cases, including the two worked examples from #17. Use the
  documented CLI with independent inputs when full-workbook outputs are available.

## Formulation and hand check

On December 8 the formulation branch incorporated main at `cd06c17`, including
the scope adopted in #39. Run `uv run --locked python scripts/check_hand_example.py`
to reproduce the $155 optimum (B/A/B), both $165 optima (B/A/A and B/A/B),
and infeasibility when A has two hours. All three cases passed. Gurobi 13.0.3
also matched the two worked examples: one overtime hour and $120 cash/objective
for the mandatory repair, and $60 cash plus a $12 penalty for the $72 deferral
objective. All 72 pytest tests passed. Dora can review the workbook mapping in
[the formulation](docs/formulation.md) against #34. Final workbook verification
is tracked on #19 and #23.

- The [two worked examples](docs/formulation.md#two-worked-examples-for-overtime-and-deferral)
  now give #19 independent expected values for overtime and optional deferral.
  Both matched the assignments, hours, cash, penalties and objective returned
  by Izzy's `solve_model` at `10e47157` with Gurobi 13.0.3. The original
  three-case hand check, both pytest tests, and Ruff lint and format passed.

- Branch `codex/17-formulation-hand-check` contains the
  [weekly assignment formulation](docs/formulation.md) for #17 and a
  [three-job fixture](tests/fixtures/weekly-assignment.md) for #18.
  The formulation follows Dora's expanded scope adopted in PR #39.
  Josh and Izzy can review assignment, deferral, pooled capacity, overtime,
  cash expense, objective and the five scenarios together in PR #35.
- Rechecked 3/3 hand cases and 8/8 Gurobi fixture comparisons on the demo
  branch. A separate hand-case enumeration checked the deferral equation
  with one mandatory case and one allowed deferral at a sample penalty.
- Exhaustive enumeration independently checked all four eligible assignment
  combinations against the worksheet. It confirmed a unique optimum of 155
  dollars, two optima at 165 dollars after a quote change, and infeasibility
  after reducing contractor A's hours. It also confirmed the fixed-order
  greedy dead end.
- Run `uv run --locked python scripts/check_hand_example.py` to reproduce
  the three cases. The checker passed all three with the standard library.
  A deliberately incorrect expected cost returned exit status 1.
- On Windows, the locked install, Ruff lint and formatting checks, both
  environment tests, repository checks, and both dependency export checks
  passed. The [project solver comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)
  records the three baseline outcomes.
- For this #17 revision, Codex compared the equations with Izzy's model at
  `10e47157` and the scenario inputs with Dora's scope at `5c65dcf2`.
  Ruff lint and format, pytest (2 tests), `scripts/check_repository.py`
  and `scripts/check_hand_example.py` (3 cases) passed in the locked environment.
  Dora and Izzy can review the updated rules. Independent checks for expanded
  workbook results belong to #19.

## Repository setup

- Scope: repository layout, guidance, dependencies, CI/release workflow, planning,
  security controls, and the disclosed AI reviewer policy.
- Planning: six parent issues, 26 native sub-issues, nine dated milestones, and
  all eight original proposal comments attached to the relevant issues.
- The original course Word and PDF files remain outside the public checkout.
- Python 3.12.14, Gurobi 13.0.3, pytest, Ruff, uv lock and hashed pip exports are set up.
- JoshKozy has accepted Write access. Its policy permits disclosed review and
  eligible merges and forbids all code/file edits and pushes.
- The Windows reviewer runtime requires operator setup and verification:
  [issue #12](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/12).
- [Setup evidence](docs/repository-setup.md) links checks and live GitHub controls.

## November 28 — Scope documentation handoff

Branch: `codex/7-update-project-scope`. Refs #1, #7, #8, #9.

Dora confirmed prior team discussions of the expanded scope. The shared scope,
decisions, data assumptions, benchmark and experiments were updated while
preserving roles, dates, instructor requirements and infrastructure.

The revised scope includes:

- 40 base repair jobs across 20 rental houses.
- Three contractor companies and a one-week planning period.
- Regular labor capacity and capped overtime.
- Mandatory urgent repairs and priority-based optional deferrals.
- A fixed-order greedy benchmark and optimized base case.
- Contractor C unavailability and two additional urgent repairs.
- Deferral penalty sensitivity of -25% and +25%.

Initial documentation checks compared the existing GitHub documentation and
contribution rules with Dora's transferred project context. No local workbook
checks or solver runs were performed as part of the original scope documentation
change.

Dataset and schema review are tracked under #34 and #38. Numerical experiments
and independent solution verification are tracked under #23 and #19.

## December 2 — Optimization model and scenario runner handoff

Branch: `feat/21-optimization-model`. Refs #21, PR #40.

Implemented:

- Reusable Gurobi optimization model with contractor eligibility, capacity,
  overtime, and repair deferral constraints.
- Configurable scenario runner covering the base case, contractor outage,
  additional urgent repairs, and deferral penalty sensitivity.
- CSV and JSON output generation, solver information, input checksums, and
  reproducibility metadata.
- Git provenance corrections following PR #40 review, including project-root
  validation and handling unavailable Git information.

Verification:

- Python 3.12.14 and Gurobi 13.0.3.
- All 41 automated tests passed locally on Windows.
- Ruff linting and formatting checks passed.
- Repository validation passed for 58 files.
- Verified small hand-calculated optimization examples and tested Git
  provenance under different working-directory and source-archive conditions.

The optimization model and scenario runner were merged through PR #40.
Subsequent workbook integration, command-line execution, full numerical
experiments, and independent verification are tracked under #23 and #19.

## Fixed-order greedy benchmark — Issue #22

- Branch: `feat/22-greedy-benchmark`.
- Implemented a reusable greedy benchmark in `src/rental_maintenance/baseline.py`.
- Processes repairs in priority order, using job ID to break priority ties.
- Selects eligible contractors based on remaining capacity and incremental
  assignment cost, including overtime premiums. Equal-cost contractor choices
  are resolved by contractor ID.
- Allows eligible repair deferrals when the penalty is strictly lower than
  the available assignment cost or when no feasible assignment exists.
- Reports unsuccessful benchmark execution when a mandatory repair cannot be
  assigned.
- Returns assignments, deferred repairs, contractor utilization, repair costs,
  overtime costs, deferral penalties, and total modeled objective for
  successful runs.
- Added 11 automated benchmark tests covering eligibility, priority ordering,
  tie-breaking, capacity, overtime, deferral, and greedy failure.
- Confirmed that the greedy benchmark can fail on the three-job fixture even
  though the optimization model finds a feasible $155 solution.
- Combined verification: 52/52 pytest tests passed on Windows with Python
  3.12.14. Ruff linting, formatting, and repository validation for 60 files
  also passed.
- Addressed PR #41 review feedback by explicitly reporting ordered unassigned
  jobs when the greedy benchmark fails. Added regression coverage distinguishing
  intentional deferrals from unprocessed repairs while preserving the failure
  status and null objective.

The greedy benchmark was merged through PR #41. Issue #22 is closed.
Final integrated numerical experiments and independent verification remain
tracked under #23 and #19.

## Workbook input code — PR #38

- Branch: `codex/13-workbook-inputs`.
- The loader and CLI read user-supplied XLSX files using the
  [workbook input contract](data/workbook-inputs.md).
- The two workbooks from [PR #34](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/34)
  served as verification inputs.
- On Windows with Python 3.12.14, the locked install, Ruff lint and format
  checks, 20 pytest tests, repository checks, and dependency export checks
  passed.
- Each draft workbook loaded with 42 jobs, 3 contractors, and 77 quotes.
  The 40 base jobs totaled 165 hours. Contractor C's regular and overtime
  hours changed from 40 and 20 to zero in the disruption workbook.
- The loader processed 100,042 jobs, 250 contractors, and 200,084 quotes in
  about 8 seconds from a 4.54 MiB generated workbook. This measured validation
  and indexing. Model feasibility and solve time require separate evidence.
- The loader preserves workload, overtime, priority, and deferral fields
  for the numerical experiment runner.

## Workbook path review for PR #38

CodeQL traced the positional argument in the local validation command to the
read-only workbook open. The operator chooses that file. Review of the CLI
and workflow found no external request or workbook cell supplying the filename.

The [input contract](data/workbook-inputs.md) describes the supported paths.
Izzy [confirmed the runner uses an operator-selected local TOML file](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/38#pullrequestreview-6216172275).
This is the caller reviewed for [alert 1](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/security/code-scanning/1).

The CLI tests cover a relative filename and an absolute filename outside the
working directory and compare the workbook bytes before and after reading.
Both workbooks from PR #34 at `2b8991ed` yielded 42 jobs, 3 companies and
77 quotes apiece.

## December 7 — Workbook loader integration and verification

After integrating main at `c47c308`, the loader branch passed all 72 tests
on Windows with Python 3.12.14. Ruff, repository validation and both dependency
export checks passed.

The loader at `0e0f89c` failed 19 of 20 loader tests because it rejected
files outside the current directory. Restoring the documented local path
behavior at `d31b9b1` resolved the regression.

Both original workbooks again passed the CLI check with unchanged SHA-256
hashes. Izzy independently verified the corrected revision, with all 20
loader tests and all 72 full-branch tests passing.

PR #38 was merged into main at `dbd2687`.

## Remaining integration work

- Finalize dataset review and merge PR #34.
- Synchronize the numerical experiment runner in PR #44 with main.
- Include the existing XLSX-to-runner integration smoke test.
- Reproduce all six numerical experiments from the integrated checkout.
- Publish numerical outputs and metadata for independent verification under
  #19 and #23.
- Finalize the numerical report and README execution instructions under #24.