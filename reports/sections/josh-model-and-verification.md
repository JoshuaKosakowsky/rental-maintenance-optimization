# Mathematical model and independent verification

## Mathematical model

The property manager must assign each required repair to one qualified
contractor during the planning week. The baseline model minimizes total quoted
repair cost while keeping each contractor within its available regular labor
hours. The model allocates weekly work and leaves appointment times and travel
routes to the contractors.

| Symbol | Meaning | Units |
| --- | --- | --- |
| $J$, $C$ | Required repairs and contractors in the planning week | IDs |
| $E \subseteq J \times C$ | Eligible repair–contractor pairs with valid quotes | Pairs of IDs |
| $q_{jc}$ | Quote for contractor $c$ to complete repair $j$ | Dollars per repair |
| $d_{jc}$ | Labor contractor $c$ needs to complete repair $j$ | Labor hours per repair |
| $H_c$ | Regular labor capacity available to the selected repairs | Labor hours per week |
| $x_{jc}$ | 1 if repair $j$ is assigned to contractor $c$, 0 otherwise | Binary |

We define an assignment variable only for pairs in $E$. Under the draft
workbook convention, a valid quote identifies an eligible pair and gives its
cost. The workbook supplies one duration per repair, so that duration applies to
each eligible contractor. Available hours represent capacity for this week's
selected repairs after any already-booked regular work has been accounted for.
[Formulation and draft workbook mapping](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/8c964dc9cbd3ddd8f121a1400b1e52ccf9568e13/docs/formulation.md)

The objective adds the quotes for the selected assignments.

$$
\min \sum_{(j,c)\in E} q_{jc}x_{jc}
$$

The first constraint assigns each required repair exactly once. Since the sum
includes only eligible contractors, a repair with no eligible contractor makes
the case infeasible. The second constraint adds the labor hours assigned to
each contractor and limits that total to the contractor's weekly capacity.
Binary variables keep every repair whole.

$$
\begin{aligned}
\sum_{c:(j,c)\in E} x_{jc} &= 1 && \text{for each } j\in J \\
\sum_{j:(j,c)\in E} d_{jc}x_{jc} &\le H_c && \text{for each } c\in C \\
x_{jc} &\in \{0,1\} && \text{for each } (j,c)\in E
\end{aligned}
$$

The same equations apply to the two planned alternatives. A contractor outage
sets the affected contractor's available hours to zero. The added-repair case
adds two required jobs, with their durations and eligible quotes, and keeps
the base capacity. Each alternative starts from the same base inputs.

The team is reviewing minimum skill levels, a proposed 40-hour regular limit,
overtime, and deferral. A minimum skill threshold would narrow the eligible
pairs. Among qualified options, lower quotes already reduce the objective.
Applying the 40-hour proposal requires clarifying whether the limit applies to
each worker or each contractor company. If approved, overtime would add capped
hours at a stated premium and deferral would let designated repairs move to a
later week at a stated penalty.
[Proposed extensions](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/35)

## Independent verification

We used a synthetic example with three repairs and two contractors, each
available for four hours. J2 needs three hours and only contractor A can do it.
Giving the two-hour J1 to A would raise A's load to at least five hours.
Therefore J1 must go to B, leaving two feasible choices for J3. Assigning J3 to A
costs \$165 and uses four hours for A and two for B. Assigning J3 to B costs
\$155 (\$55 + \$75 + \$25) and uses three hours for each contractor. The latter
is the unique minimum in the original case.
[Worked hand calculation](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/8c964dc9cbd3ddd8f121a1400b1e52ccf9568e13/tests/fixtures/weekly-assignment.md)

Exhaustive enumeration matched the hand results in all three fixture cases.
The independent checker then accepted four prepared result records, including
both solutions for the tied case. It checked job coverage, quote eligibility,
available hours, and consistency between solver status and solution
availability. It recomputed cost from the input quotes. The test suite passed
24 tests, including a regression test that rejected the feasible \$165
assignment when it was reported as optimal for the original case. These tests
verify the hand example and checker. The project runner comparison remains
pending.
[Checker and verification results](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/36)

### Comparison with Izzy’s project solver

**Pending.** Run the project solver on the same three fixture cases. For each
case, record the termination status, solution availability, assignments,
contractor hours, solver-reported objective, and independently recomputed cost.
Record the runner commit, solver version, run date, and reproduction command
with the completed comparison.

| Fixture | Independent expectation | Observed solver result | Checker outcome |
| --- | --- | --- | --- |
| Original | Optimal at \$155. J1 and J3 go to B, J2 goes to A. Each contractor uses three hours. | Pending | Pending |
| Tied quote | Raising B's J3 quote to \$35 gives two optima at \$165. J3 can go to either contractor. | Pending | Pending |
| Reduced A capacity | Infeasible. A has two hours and is the only contractor eligible for the three-hour J2. Expect no assignment or objective. | Pending | Pending |

Either equal-cost assignment passes the tied case. A time-limited run with a
feasible assignment should be reported with its termination status and any
available bound or gap. The checker can confirm feasibility and cost for that
assignment. The hand calculation supplies the independent evidence for
optimality and infeasibility in this small fixture.

---

Anete can incorporate [Josh's AI-use note](../../AI_USE.md#model-and-verification-report-draft)
into the team's AI-use statement.
