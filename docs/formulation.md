# Weekly repair assignment formulation

For one planning week, the property manager assigns each required repair to
one qualified contractor and minimizes the total quoted cost within the
available labor hours. The baseline below specifies that model. The
extensions specify how skill levels, overtime, and deferral would enter
the model if the team adopts them. Josh leads the review with Dora and Izzy.
[Issue #17](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/17)

## Sets and inputs

| Symbol | Meaning | Units or domain |
| --- | --- | --- |
| $J$ | Required jobs selected for the run | Job IDs |
| $C$ | Contractor companies considered for the week | Contractor IDs |
| $E \subseteq J \times C$ | Eligible job–contractor pairs with valid quotes | Pairs of IDs |
| $q_{jc}$ | Cost of completing job $j$ with contractor $c$, defined for $(j,c) \in E$ | Dollars per job |
| $d_{jc}$ | Labor required if contractor $c$ completes job $j$, defined for $(j,c) \in E$ | Positive labor hours per job |
| $H_c$ | Regular labor capacity of contractor $c$ available to the selected jobs | Nonnegative labor hours per week |

The assignment covers an entire job. Each quote and duration is an input
estimate for this week. Contractors manage their own crews. Properties
identify where jobs occur. If a capacity input gives gross weekly regular
hours and existing work is tracked separately, subtract those already-booked
regular hours to obtain $H_c$. Capacity already reported as available uses
the supplied hours directly. This formulation covers weekly workload, with
exact appointments and travel routing outside its scope.

## Decision and objective

For each $(j,c) \in E$, set $x_{jc}=1$ when contractor $c$ is assigned job $j$ and
set $x_{jc}=0$ otherwise. Use one binary variable per eligible pair.

$$
\min \sum_{(j,c) \in E} q_{jc}x_{jc}
$$

The objective adds the quoted costs of all assignments in dollars.

## Constraints

**Complete every required job once.**

$$
\sum_{c\, :\, (j,c) \in E} x_{jc} = 1
\qquad \text{for all } j \in J
$$

Each job goes to one qualified contractor. Creating variables only on $E$
enforces eligibility. A required job with an empty eligibility set makes the
case infeasible.

**Limit each contractor to its available hours.**

$$
\sum_{j\, :\, (j,c) \in E} d_{jc}x_{jc} \le H_c
\qquad \text{for all } c \in C
$$

The assigned labor must fit within the company's capacity for the week.
Setting $H_c$ to zero for an unavailable contractor prevents assignments
because each eligible job duration is positive.

**Assign whole jobs.**

$$
x_{jc} \in \{0,1\}
\qquad \text{for all } (j,c) \in E
$$

The model has $|E|$ binary variables and $|J|+|C|$ assignment and capacity
constraints. The same equations apply when the selected workload changes.

## Workbook inputs

| Model input | Mapping to Dora's draft workbook |
| --- | --- |
| $J$ | Use the job IDs selected for the run. `BaseJob = 1` identifies the proposed base workload in Dora's draft. The scenario selects which records enter the run. |
| $C$ and $H_c$ | Use `Contractor` IDs and available weekly regular hours from `RegularHours`. Treat each row as a company with pooled labor under the draft convention. |
| $E$ and $q_{jc}$ | Join `Quotes.Job` and `Quotes.Contractor` to the input IDs. Under the draft convention a quote row establishes eligibility, and `Cost` covers normal labor and materials in dollars per job. A missing pair is ineligible. A valid zero-dollar quote still identifies an eligible pair. |
| $d_{jc}$ | Dora's draft records `Jobs.Hours` per job. Use that duration for each eligible contractor. The equations also support pair-specific durations if the team later supplies them. |

Review the workload, duration convention, and quote eligibility with Dora and
Izzy. Treat duplicate IDs or quote pairs, unknown references, and missing
required values as input errors. Report those separately from solver
infeasibility.
[Dora's draft input PR](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/34)
· [Input schema](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/13)

## Scenarios

| Run | Input changes |
| --- | --- |
| Base | Use the agreed base job IDs, available contractor hours, and eligible pairs. |
| Contractor unavailable | Keep the base jobs and quotes. Set available regular and any approved overtime capacity for the selected contractor to zero. Dora's draft selects C. |
| Two added repairs | Add two required jobs and their durations and eligible quotes. Keep normal contractor capacity. Dora's draft identifies J41 and J42. |

Each alternative starts from the same base. Record the selected job IDs and
settings for each run. Compare benchmark and optimizer costs for equivalent
completed workloads. [Scenario inputs](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/15)

## Extensions for team review

### Minimum skill

Let $Q$ be the job–contractor pairs with qualifying quotes. If skill levels
are adopted, let $m_j$ be the minimum level required for job $j$ and $s_c$
the capability level of contractor $c$, on the same ordinal scale. Set

$$
E = \{(j,c) \in Q : s_c \ge m_j\}.
$$

Both the quote eligibility and the skill threshold must be met. When this rule
is active, supply a minimum for each selected job and a capability for each
contractor considered. Keep minimum total
cost as the objective. If a lower-tier qualified contractor has a lower
quote, the cost term already captures that advantage subject to weekly
capacity and the rest of the assignment. The demo's labor-only rates
illustrate that behavior. Confirm the levels and the cost basis for the
actual runs in [#13](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/13).

### Overtime

For each contractor, let $U_c$ be the overtime limit in hours per week
and $p_c$ the incremental premium in dollars per overtime hour. Let $y_c$
be a continuous variable for allocated overtime hours. If overtime is adopted,
replace the regular-only capacity constraint with

$$
\sum_{j\, :\, (j,c) \in E} d_{jc} x_{jc} \le H_c + y_c,
\qquad 0 \le y_c \le U_c
\qquad \text{for all } c \in C.
$$

Add $\sum_{c \in C} p_c y_c$ to the objective. The premium is the extra cost
above quoted normal labor and materials. With a positive premium, an optimum
uses just enough overtime to cover assigned work. Recompute overtime needed
from the eligible assignments as $\max(0, \sum_{j : (j,c) \in E} d_{jc}x_{jc} - H_c)$.
This also works when a premium is zero. For a regular-only run use the baseline capacity
constraint. [Overtime decision](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/8)

### Deferral

If deferral is adopted, let $D \subseteq J$ be the jobs eligible for
deferral and $v_j$ the penalty in dollars per deferred job. Define binary
$z_j$ as 1 if job $j$ is deferred. Fix $z_j = 0$ for every $j \notin D$.
Replace the job completion constraint with

$$
\sum_{c\, :\, (j,c) \in E} x_{jc} + z_j = 1
\qquad \text{for all } j \in J.
$$

Add $\sum_{j \in D} v_j z_j$ to the objective. If overtime and deferral are
both enabled, the objective includes both added terms. Dora's draft provides
`CanDefer` and `DeferralPenalty` for this option. A priority label by itself
adds no constraint or cost. Report quote payments, overtime premiums, and
deferral penalties separately. [Priority and deferral decision](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/9)

## Decisions before the full workbook run

| Decision | Question for the team |
| --- | --- |
| [Workload #7](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/7) | Which base workload are we approving, the original eight repairs or the 40-job draft? |
| [Capacity and overtime #8](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/8) | Are hours measured per company or per worker, does the 40-hour proposal apply, and what overtime caps and premiums are allowed? |
| [Priority and deferral #9](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/9) | Must all selected jobs finish this week, or which jobs can be deferred and at what penalty? |
| [Data and skills #13](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/13) | Does a quote establish eligibility by itself or also require a skill threshold? Which durations and prices are authoritative? |

The choice affects feasibility. Dora's 40 base jobs require 165 labor
hours, which exceeds the draft's 140 normal regular hours and the proposed
120 hours at 40 per company. In Dora's C outage, regular hours plus maximum
overtime still total 140 hours. Completing every base job in that outage is
infeasible under those capacities alone.

The [worked fixture](../tests/fixtures/weekly-assignment.md) gives the first
implementation check. The baseline must reproduce the three-job optimum of
\$155, accept either tied optimum at \$165 in the price variant, and recognize
the reduced-capacity case as infeasible. Review the mapping and switches
with Dora and Izzy before applying the model to the team workbook.
