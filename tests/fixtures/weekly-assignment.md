# Weekly assignment hand check

Use this synthetic fixture to check the required-job model independently of
the solver. Each repair must be assigned exactly once, and each company has
four hours for the week. [Issue #18](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18)

## Run the check

Run this command from the repository root.

```powershell
uv run --locked python scripts/check_hand_example.py
```

The [checker](../../scripts/check_hand_example.py) reads the
[fixture](weekly-assignment.json) and prints each eligible combination,
the hours assigned to each contractor, and the cost of each feasible
assignment. It compares every feasible combination and cost with the
hand results and exits with status 1 on a mismatch. The checker uses
Python's standard library, so `python scripts/check_hand_example.py` also
works with an installed Python 3.12 interpreter.

## Fixture inputs

| Repair | Hours | Contractor A quote (USD) | Contractor B quote (USD) |
| --- | ---: | ---: | ---: |
| J1 | 2 | 40 | 55 |
| J2 | 3 | 75 | Ineligible |
| J3 | 1 | 35 | 25 |

## How to work it by hand

1. Start with the repair with the fewest eligible contractors. J2 must go to A.
2. Write out the four possible combinations for J1 and J3.
3. Add the hours assigned to each contractor. Cross out any combination with
   a load above that contractor's capacity.
4. Add the three quotes for each remaining combination. Record the lowest cost,
   all assignments that achieve it, and the hours used by each contractor.

## Worked calculation

| J1 | J2 | J3 | A hours | B hours | Feasible cost (USD) |
| --- | --- | --- | ---: | ---: | ---: |
| A | A | A | 6 | 0 | Exceeds A capacity |
| A | A | B | 5 | 1 | Exceeds A capacity |
| B | A | A | 4 | 2 | 55 + 75 + 35 = 165 |
| B | A | B | 3 | 3 | 55 + 75 + 25 = 155 |

**Expected result:** the unique optimum is J1 to B, J2 to A, and J3 to B for
\$155. Each contractor uses three hours and has one hour left.

In the fixed order J1, J2, J3, the cheapest eligible assignment for J1 is A
at \$40. That leaves A with two hours, so the greedy rule cannot place J2.
The \$155 assignment above completes all three jobs.
[Greedy benchmark issue](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/22)

## Check two single changes

| Change from the original fixture | Expected result | Hand justification |
| --- | --- | --- |
| Raise B's quote for J3 from \$25 to \$35. | Two optima at \$165. | The same two assignments satisfy capacity and both cost 55 + 75 + 35 dollars. |
| Reduce A's capacity from four hours to two. | Infeasible. | J2 needs three hours and A is its only eligible contractor. A and B still have six hours combined, equal to the workload. |

After the model is implemented, compare its reported status and assignments
with these expectations. Recompute contractor hours and cost from the original
quotes. Either optimal assignment passes the tied case. The infeasible case
has no feasible assignment to price. Record the implementation commit, exact
command, and observed results in the [verification record](../../docs/verification.md).
