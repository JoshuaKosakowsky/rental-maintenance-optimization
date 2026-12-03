# Weekly repair assignment formulation

The property manager chooses which company completes each repair this week and which eligible repairs to defer. The base workload contains 40 repairs across 20 houses, with three contractor companies sharing the work. Each company manages its own crew. The planning decision is at the company and week level.

This formulation uses the scope Dora documented for team review in [draft PR #39](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/39). The data definitions and the solver implementation used for this revision are pinned in [Dora’s data notes](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/5c65dcf2ca12f1726d069dbba4421fc3317b68bf/data/README.md) and [Izzy’s model](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/10e471572bfb3fe2aec0ea47fb56bb8dabb9bbcd/src/rental_maintenance/model.py).

## Sets and workbook inputs

| Symbol | Definition and units | Workbook source |
| --- | --- | --- |
| $J$ | Jobs selected for this run, including both mandatory and deferrable repairs | Select by job ID and scenario. `BaseJob = 1` selects the 40 base jobs. |
| $C$ | Contractor companies A, B and C | `Contractors.Contractor` |
| $E$ | Eligible job–company pairs in the selected workload | A valid `Quotes` row for the job and company establishes eligibility, including a zero-dollar quote. A missing pair is ineligible. |
| $q_{jc}$ | Quoted repair payment in dollars, including normal labor and materials | `Quotes.Cost` for $(j,c)\in E$ |
| $d_j$ | Positive labor hours to complete the whole repair, fixed across eligible companies | `Jobs.Hours` |
| $H_c, U_c$ | Pooled regular hours available this week and maximum additional overtime hours | `Contractors.RegularHours`, `Contractors.MaxOvertime` |
| $p_c$ | Incremental dollars per overtime hour | `Contractors.OvertimeSurcharge` |
| $D\subseteq J$ | Jobs eligible for deferral this week | `Jobs.Priority` and `Jobs.CanDefer`. Priority 1 must have `CanDefer = 0`. Priority 2 or 3 may defer only when flagged. |
| $v_j$ | Assumed penalty in dollars for deferring job $j\in D$ | `Jobs.DeferralPenalty`. Dora assigns higher penalties to eligible priority 2 jobs than to priority 3 jobs. |

Job and company IDs must be unique, and each quote pair must occur once. Flag inconsistent priority and deferral flags, missing required values, or unknown IDs as input errors before solving. A mandatory job with valid data and no eligible company makes the model infeasible. The separate skill-level and uniform 40-hour demo is outside this workbook specification.

## Decisions and constraints

- $x_{jc}\in\{0,1\}$ equals 1 when company $c$ completes job $j$. Create it only for pairs in $E$.
- $z_j\in\{0,1\}$ equals 1 when job $j$ is deferred for the week.
- $y_c\in[0,U_c]$ is continuous overtime in labor hours for company $c$.

**Complete or defer each job exactly once.** Assign the entire job to one quoted company or use its allowed deferral. Fixing the deferral variable to zero forces every mandatory job to be assigned, even when its penalty field is zero.

$$
\sum_{c:\,(j,c)\in E}x_{jc}+z_j=1 \quad(j\in J),
\qquad z_j=0 \quad(j\in J\setminus D).
$$

**Respect each company’s weekly hours.** Let $L_c$ denote total assigned labor hours. One company’s spare capacity cannot cover another company’s assignment.

$$
L_c=\sum_{j:\,(j,c)\in E}d_j x_{jc}, \qquad
L_c\le H_c+y_c,\qquad 0\le y_c\le U_c \quad(c\in C).
$$

## Cost and objective

Cash expense $K$ is what the property manager pays for the assigned repairs, including the incremental overtime surcharge. Minimize the sum of that expense and the penalties for eligible repairs left until a later week.

$$
K=\sum_{(j,c)\in E} q_{jc}x_{jc}+\sum_{c\in C}p_c y_c,
\qquad \min_{x,y,z}\left(K+\sum_{j\in D}v_j z_j\right).
$$

All terms are in dollars. Dora’s positive surcharges make each optimal $y_c$ equal to the hours above regular capacity. For reporting, compute overtime as $\max(0,L_c-H_c)$ directly from assignments, which also gives the hours used if a surcharge is zero. Report repair payments, overtime premiums, cash expense, deferral penalties and total objective alongside completed and deferred jobs. A lower objective can reflect a different mix of work or penalties.

## Scenario inputs

Each row starts from the normal base. Apply the same inputs and eligibility rules to both methods when comparing the optimizer with the fixed-order greedy benchmark.

| Run | Workload and change from normal |
| --- | --- |
| Normal base | J01–J40. Companies A/B/C have 50/50/40 regular hours, 20 overtime hours each, and respective surcharges of $30/$35/$25 per overtime hour. |
| Contractor C unavailable | Keep J01–J40 and all quotes. Set both $H_C$ and $U_C$ to zero. Positive job durations preclude assigning work to C. |
| Two urgent repairs added | Include mandatory J41 and J42 alongside J01–J40. Use normal company capacities. |
| Lower deferral penalties | Keep the normal workload and capacities. Multiply every eligible job’s base penalty by 0.75. |
| Higher deferral penalties | Keep the normal workload and capacities. Multiply every eligible job’s base penalty by 1.25. |

The base workload totals 165 hours against 140 regular hours. Completing all 40 jobs would therefore require at least 25 overtime hours. During C’s outage, A and B together have at most 140 hours including overtime, so any feasible solution must defer at least 25 hours of eligible work. Eligibility and company-specific capacity determine whether such a solution exists.

The [three-job hand check](../tests/fixtures/weekly-assignment.md) is the special case with all jobs mandatory and zero overtime capacity. Its comparison with Izzy’s solver is recorded on [issue #18](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520).
