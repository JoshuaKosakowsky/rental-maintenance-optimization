# Current handoff

## December 9 — Supplemental evidence reconciliation for PR #45

Branch: `codex/19-workbook-verification-evidence`. Refs #16, #19, #23, #45.
Reconciled against main `e279cb3`, preserving the newer #34 intake and #44 final
integration handoffs and individual AI-use disclosures. Retained December 8
candidate inputs, outputs and source hashes as historical supplemental evidence;
none are relabeled as the final clean integrated run. Removed the obsolete
smoke-test handoff snippet: `tests/test_integration.py` already merged with #44.

The [historical record](docs/workbook-verification-2026-12-08.md) now links
Josh's [final artifact verification](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506)
for Izzy's clean producing commit `d1931b1`. That final check is a separately
reported team result, not a new final-verification claim by this contributor.
Submission-package reproduction remains separately tracked under #30.

No model, runner, configuration, dependency, Office file, numerical artifact,
reviewer policy or review authority changes. This revision still requires
current-head CI and fresh eligible independent review. Local checks on Windows,
Python 3.12.14, uv 0.12.19 and Gurobi 13.0.3 passed: locked synchronization,
91 tests (workspace temporary directory), Ruff lint, formatting (46 files), both
requirements exports, repository checks (80 files), staged whitespace and all
six archived results through the unchanged independent checker. All retained
numerical artifacts match the prior PR #45 bytes; only documentation changed.

## December 8 — Final numerical experiment integration

Branch: `feat/23-integrated`. Refs #23, #24, PR #44.

### Integration

- Workbook loader PR #38 merged at `dbd2687`.
- Scope documentation PR #39 merged at `cd06c17`.
- Finalized dataset and report draft PR #34 merged at `3a71e03`
  following eligible review and seven passing CI checks.
- Synchronized the numerical experiment branch with main at `c4db7e1`
  without merge conflicts.
- Incorporated the previously developed real XLSX-to-runner integration
  smoke test from `ad3291a` at integrated commit `d1931b1`.
- Published the integrated implementation to PR #44.

### Automated verification

Verified on Windows using Python 3.12.14 and Gurobi 13.0.3:

- Locked dependency synchronization: all 16 packages checked.
- All 91 automated tests passed in 8.33 seconds.
- Real XLSX-to-runner smoke test passed individually.
- Ruff linting passed.
- Ruff formatting passed for all 45 files.
- Repository validation passed for 67 files.
- Git whitespace checks passed.

The initial dependency synchronization encountered a Windows access-denied
error during package replacement. A subsequent uv run repaired the
installation, and locked synchronization passed before the full test suite.
No application or test code changes were required.

### Final numerical execution

Producing commit: `d1931b1605aa58a094bba8779c21f2d6134b82f8`.

Execution timestamp: `2026-12-09T00:38:07.929607+00:00`
(December 8, 2026, Mountain Time).

The Git working tree was clean during execution.

From the repository root:

```bash
uv sync --locked
uv run --locked python -m rental_maintenance.run --config configs/scenarios.toml --output outputs/final_experiment_01
```

Solver settings:

- Relative MIP gap tolerance: 0.01%.
- Random seed: 0.
- Threads: 1.

Input workbook: `data/base/rental_maintenance_data_40_jobs.xlsx`.

Workbook SHA-256:

`5d10d19d6d9f2e8a692e3845d89b82b32625f9e07cf4ee24286d53cfccfd424a`

Configuration: `configs/scenarios.toml`.

Configuration SHA-256:

`b72730ce18a172f403dcc7f6c10a9499547c9acedde0f9fc699b601e106611c1`

### Final experiment results

All costs are in USD.

| Scenario | Status | Objective | Cash expense | Deferral penalty | Completed | Deferred |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Greedy base | GREEDY_FEASIBLE | 10,794 | 8,761 | 2,033 | 29 | 11 |
| Optimized base | OPTIMAL | 10,792 | 8,759 | 2,033 | 29 | 11 |
| Contractor C unavailable | OPTIMAL | 11,475 | 8,850 | 2,625 | 25 | 15 |
| Additional urgent repairs | OPTIMAL | 11,334 | 9,301 | 2,033 | 31 | 11 |
| Lower penalties | OPTIMAL | 10,228.75 | 8,260 | 1,968.75 | 25 | 15 |
| Higher penalties | OPTIMAL | 11,163 | 9,598 | 1,565 | 33 | 7 |

Four optimization scenarios returned zero reported optimality gaps.
The higher-penalty scenario returned an objective bound of 11,162.50
and an optimality gap of approximately 0.00448%, within the configured
0.01% tolerance.

All six objective values, cost breakdowns, workload summaries, and
contractor utilization results matched the preliminary execution.
Direct comparisons of the assignment and contractor utilization CSV
files returned no differences. Workbook and configuration hashes
also matched.

### Contractor workload

All values represent assigned labor hours.

| Scenario | Contractor A | Contractor B | Contractor C | Total overtime |
| --- | ---: | ---: | ---: | ---: |
| Greedy base | 50 | 46 | 29 | 0 |
| Optimized base | 50 | 46 | 29 | 0 |
| Contractor C unavailable | 65 | 50 | 0 | 15 |
| Additional urgent repairs | 50 | 49 | 32 | 0 |
| Lower penalties | 50 | 46 | 19 | 0 |
| Higher penalties | 50 | 50 | 39 | 0 |

Contractor A's 65 assigned hours in the contractor-unavailability
scenario consist of 50 regular hours and 15 overtime hours.

### Numerical findings for the report

- The greedy and optimized base cases complete identical repair IDs.
  Optimization reduces repair payments and the modeled objective by $2,
  approximately 0.019% of the greedy objective.
- The optimized base case reassigns J27 from Contractor A to Contractor C
  and J35 from Contractor C to Contractor A. Total contractor workloads
  and deferral outcomes remain unchanged.
- Contractor C's unavailability increases the modeled objective by $683,
  increases cash expenses by $91, and results in four additional
  deferred repairs. Contractor A uses 15 overtime hours.
- The additional urgent repairs, J41 and J42, are completed without
  displacing previously completed repairs or requiring overtime.
  Cash expenses and the modeled objective increase by $542.
- Lower deferral penalties reduce cash expenses by $499 but increase
  deferred repairs from 11 to 15 and deferred hours from 40 to 50.
- Higher deferral penalties increase cash expenses by $839 while reducing
  deferred repairs from 11 to 7 and deferred hours from 40 to 26.
- Comparisons across penalty settings reflect different objective weights
  and should not be interpreted as directly comparable savings.
- Cash expenses include repair payments and overtime surcharges.
  Deferral penalties represent assumed modeled costs rather than
  immediate cash payments.

### Published artifacts and remaining acceptance

Final artifacts were published in
[issue #23](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/23):

- `summary.csv`
- `assignments.csv`
- `contractor_utilization.csv`
- `run_metadata.json`

Machine-specific input and configuration paths were normalized to
repository-relative paths in the publication metadata. Original numerical
results, provenance hashes, and local output files were preserved.

Preliminary results were reproduced by Josh and Dora before the final
integrated execution. Independent verification of the published final
artifacts remains tracked under #19.

The README execution instructions and Izzy's AI-use disclosure have been
updated. The numerical analysis remains applicable because the final
results match the preliminary execution.

Final independent verification, current-head PR review, report integration,
and submission acceptance remain separate from this implementation handoff.

## December 8 — PR #34 dataset documentation reconciliation

Branch: `codex/14-dora-draft-inputs`. Refs #14, #15, #16.
PR #39 merged first at `cd06c17` on December 8. Its squash tree matches the
reviewed scope head `545ff9c`. The branch was refreshed against the actual
main commit, retaining the reconciled data docs and all original Office bytes.

Merged the current #39 scope branch (including main's loader/model/benchmark)
into the input-intake branch and resolved README, data README and handoff
conflicts. Preserved existing scope, loader security/verification notes and
implementation handoffs. Added Priority semantics, explicit base/addition
selection, pooled capacity, cost units, synthetic-value rationale, and the
relationship between the outage workbook and configured transformations.
Updated file links, report notes and AI assistance disclosure. No solver,
configuration, dependency, workbook or Word-draft changes relative to #39 plus
the original #34 intake files.

Checks on Windows, Python 3.12.14, uv 0.12.19, Gurobi 13.0.3:

- Locked dependency synchronization passed with workspace-local cache and an
  explicit pinned Python path. The initial managed-Python link creation failed
  under sandbox permissions; selecting the downloaded interpreter resolved setup.
- `ruff check .` and `ruff format --check .` passed (44 files formatted).
- Initial `pytest` had 44 passes and 28 temporary-directory setup errors under
  the sandbox temp path. Rerunning with a writable workspace `--basetemp` passed
  all 72 tests; no test or application changes were needed.
- `scripts/check_requirements.py`: both hashed exports match uv.lock.
- `scripts/check_repository.py`: passed for 66 files.
- Both workbook validation CLI runs: 42 jobs, 3 companies, 77 quotes, zero
  jobs without quotes. Input selection remains the runner's responsibility.
- All three Office files match their original #34 bytes at `2b8991ed` by SHA-256.
- Workbook relationship, priorities, workload selection and capacity-isolation
  assertions passed. Staged whitespace checks passed; no unresolved files remain.

Dependency #39 merged first. Following fresh CI and eligible independent
review, PR #34 was approved and merged at `3a71e03` on December 8.
The original contributor did not approve their own reconciliation.
Subsequent numerical integration and execution are documented above.
Final independent verification and report acceptance remain separate.

## Repository foundation

The public repository foundation was established for team implementation.
Start at the [README](README.md) and
[Project](https://github.com/users/JoshuaKosakowsky/projects/3).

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

### Completed

- [x] Finalize dataset review and merge PR #34.
- [x] Synchronize PR #44 with main.
- [x] Incorporate the real XLSX-to-runner smoke test.
- [x] Pass all 91 automated tests and repository checks.
- [x] Execute all six final numerical experiments.
- [x] Compare final and preliminary numerical results.
- [x] Publish numerical outputs and metadata under #23.
- [x] Update README execution instructions and Izzy's AI-use disclosure.
- [x] Record final numerical integration and reproducibility evidence.

### Pending

- [ ] Commit and publish final integration documentation.
- [ ] Independent verification of final numerical artifacts under #19.
- [ ] Finalize the numerical report verification statement under #24.
- [ ] Obtain current-head CI and eligible review for PR #44.
- [ ] Merge PR #44 after applicable acceptance requirements are met.
- [ ] Integrate, review, and assemble the final Track A submission.

The implementation and final numerical execution are complete.
Final review, independent verification, and report acceptance remain pending.
## December 9 — Formulation ready for workbook review

Josh used Codex to reconcile #35 with main at `d6dd146` after #45 merged.
The conflict was in AI_USE.md. The formulation, fixture and workbooks are unchanged by the reconciliation.
On Windows, `uv run --locked python scripts/check_hand_example.py` reproduced the $155 optimum, both $165 tied assignments and the infeasible reduced-capacity case. All 91 tests passed. Ruff, repository validation and both dependency exports passed. Dora's review of the workbook rules is pending on #35.
