# Verification plan and evidence

Josh leads independent verification with Izzy. The
[weekly assignment hand check](../tests/fixtures/weekly-assignment.md) records
the expected assignments and costs for a small test fixture. Comparison
against the project optimizer is pending implementation. The environment test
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
evidence. Integrating Izzy's runner and verifying any adopted skill,
overtime, or deferral rules are pending team review of the interfaces and
scope.

On November 28, 2026, the command verified all four sample records on Windows
with Python 3.12.14. The fixture regression tests also rejected a complete
$165 solution reported as optimal for the original case, whose optimum is
$155. The sample records were prepared from the hand check. Verification
against results from the project solver is pending.

## Evidence to record when work is completed

For each check, record the tester, date, source commit, input/version, command,
expected result, observed result, and limitations. Link CI or saved reports where
appropriate. Record failures and skipped checks honestly. Solver OPTIMAL alone
does not validate the problem translation or assumptions.
