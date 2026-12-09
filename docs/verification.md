# Verification plan and evidence

Josh leads independent verification with Izzy. The
[weekly assignment hand check](../tests/fixtures/weekly-assignment.md) records
the expected assignments and costs for a small test fixture. The
[comparison on #18](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)
records the three outcomes from Izzy's optimizer. The environment test
checks Python and a tiny Gurobi installation solve.

## Required project checks

- Work a small instance independently by hand and compare its result to the code.
- Validate every required repair is assigned exactly once, the selected contractor
  is qualified, and available hours are respected.
- Recompute objective cost from original inputs and selected assignments.
- Inspect solver termination status and solution availability before using results.
  Record bounds/gaps where relevant; do not label a time-limited incumbent optimal.
- Test invalid inputs, infeasibility, and alternative equally optimal assignments.
- Verify the greedy benchmark follows fixed ordering and documented tie-breaking.
  A greedy dead end is not proof of model infeasibility.
- Compare costs only for equivalent completed workloads. Report unfinished work
  separately rather than presenting its lower cost as a saving.
- Verify both scenarios modify exactly the documented inputs and interpret results.

Run the [independent hand-example checker](../tests/fixtures/weekly-assignment.md#run-the-check)
to reproduce the expected outcomes for the three-job fixture. Exhaustive
enumeration is intended for small cases. Eight jobs and three contractors give
3^8 = 6,561 combinations before eligibility and capacity filtering.

## Check submitted assignments against the hand example

Run from the repository root.

```powershell
uv run --locked python scripts/check_solution_example.py
```

This command reads [sample results](../tests/fixtures/weekly-assignment-results.json)
for the three hand-checked cases. Expect four passing results, including both
$165 assignments for the tied case. It uses the original inputs and each case's
overrides to check required jobs, quote eligibility, available hours, and cost.
The worked example supplies the expected optimum or infeasibility.

To check your own results for these cases, supply a JSON file with the same
fields. Each record uses the fixture's case name, a solver status string,
a boolean solution flag, a list of `[job ID, contractor ID]` pairs, and a
reported cost in dollars. Use an empty list and `null` cost when there is no
solution. Failed checks exit with status 1.

```powershell
uv run --locked python scripts/check_solution_example.py outputs/hand-example-results.json
```

The reusable `verify_solution` function checks baseline assignments without
importing Gurobi or building a model. It can check a feasible incumbent from
a time-limited run. Confirm an optimum or infeasibility with independent
evidence. The project result checker below covers overtime and deferrals.

On November 28, 2026, the command verified all four sample records on Windows
with Python 3.12.14. The fixture regression tests also rejected a complete
$165 solution reported as optimal for the original case, whose optimum is
$155. The sample records were prepared from the hand check.

## Check a project result

Run this command from the checker checkout. It uses the independent inputs
for the [worked deferral case](formulation.md#two-worked-examples-for-overtime-and-deferral)
and a result returned by Izzy's greedy benchmark at `6fccd094`.

```powershell
uv run --locked python scripts/check_project_result.py tests/fixtures/deferral-inputs.json tests/fixtures/deferral-greedy-result.json
```

Expected output is `PASS | deferral | GREEDY_FEASIBLE | cash $60.00 | objective $72.00`.
For another run, supply the same two arguments:

1. A JSON input file in the [example format](../tests/fixtures/deferral-inputs.json).
   Use the selected jobs, quoted pairs, company hours, premiums, and penalties from
   the original scenario inputs. Include the scenario name exactly as used by the runner.
2. The raw JSON result from `solve_model` or `solve_greedy`, or the runner's
   `run_metadata.json`. For the latter, the checker selects `results[scenario]`.

The checker recomputes company loads, regular and overtime hours, quote payments,
overtime premiums, cash expense, deferral penalties, and objective. Every selected job
must appear exactly once as assigned or legally deferred. A greedy dead end carries
no objective. Its partial work, remaining jobs, and capacity at the failed job are
checked as diagnostics. A passing feasible record establishes feasible assignments
and consistent costs. An optimum or model infeasibility needs separate evidence.
An input error or failed check exits with status 1.

On December 2 the checker read ten actual outputs across five small cases from
Izzy's optimizer (`10e47157`) and greedy benchmark (`6fccd094`). Both matched
the worked overtime case ($120 cash and objective) and deferral case ($60 cash,
$72 objective). On the original three-job fixture the benchmark stopped at J2
while the optimizer found the known $155 solution. Full-workbook results await
the integrated project run.

## Five cases against the merged solver and benchmark

On December 8, Codex reran both methods from main at `cd06c17` with the
formulation from #35 at `94955c1` and Gurobi 13.0.3. Each run produced a
fresh JSON result. The independent CLI read that result alongside a separate
scenario input file. All ten checks passed.

| Case | Optimizer | Fixed-order greedy |
| --- | --- | --- |
| Original fixture | J1 → B, J2 → A, J3 → B. Cash and objective $155. | Stopped at J2 after assigning J1 to A. |
| Tied quote | Same observed assignments. Cash and objective $165. J3 → A is also optimal. | Stopped at J2 after assigning J1 to A. |
| Reduced A capacity | Infeasible. J2 needs three hours and A has two. | Stopped at J2 after assigning J1 to A. |
| Mandatory overtime | M → A, one overtime hour. Cash and objective $120. | Same assignment, overtime and totals. |
| Optional deferral | M → A, O deferred. Cash $60 plus $12 penalty gives a $72 objective. | Same assignment, deferral and totals. |

In the three greedy dead ends J2 and J3 remained unassigned, and the benchmark
returned no objective. Independent enumeration establishes infeasibility for
the reduced-capacity case and identifies the two tied optima. The larger
workbook scenarios remain pending under #23 and #19.

Run these commands from the repository root to enumerate the baseline cases
and regenerate the ten native results. The second command prints each check.

```powershell
uv run --locked python scripts/check_hand_example.py
uv run --locked pytest -q -s tests/test_native_hand_cases.py
```

## Evidence to record when work is completed

For each check, record the tester, date, source commit, input/version, command,
expected result, observed result, and limitations. Link CI or saved reports where
appropriate. Record failures and skipped checks honestly. Solver OPTIMAL alone
does not validate the problem translation or assumptions.
