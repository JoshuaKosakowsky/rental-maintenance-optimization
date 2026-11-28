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

## Evidence to record when work is completed

For each check, record the tester, date, source commit, input/version, command,
expected result, observed result, and limitations. Link CI or saved reports where
appropriate. Record failures and skipped checks honestly. Solver OPTIMAL alone
does not validate the problem translation or assumptions.
