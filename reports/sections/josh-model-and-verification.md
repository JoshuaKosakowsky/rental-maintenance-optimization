# Mathematical model and independent verification

## Mathematical model

The property manager has one week to allocate 40 repairs across 20 houses to companies A, B and C. Each repair takes a fixed number of labor hours, whichever company does it. A quote makes a company eligible for that repair and sets the price for completing the whole job. The model chooses one quoted company for each mandatory repair. For an eligible routine or minor repair, it can instead choose to carry the job into the following week. Houses identify the properties served. Capacity is pooled within each company for the week.

We minimize the sum of three dollar amounts: **accepted quotes + overtime premiums + penalties for postponed repairs**. The first two are the manager’s cash expense. The third represents the assumed consequence of leaving work unfinished for a week. Including this cost lets the manager weigh using scarce hours now against delaying an optional repair. Priority 1 work must be completed regardless of its price. For other repairs, the workbook’s deferral flag determines whether that tradeoff is available.

The assignment and capacity decisions interact. For example, A quotes \$162 for the three-hour repair J03 and C quotes \$210. If A has already filled its regular hours and C has three regular hours available, assigning J03 to A costs another \$252 (\$162 plus three hours at \$30), assuming A has three overtime hours left. Assigning it to C costs \$210. With all other assignments held fixed, C saves \$42 despite its higher quote. The optimizer considers these choices jointly across all repairs. The [detailed formulation](#detailed-mathematical-formulation) gives the equations, their workbook inputs, and the changes used for each scenario.

## Independent verification

### Comparison with Izzy’s project solver

The three-repair hand check can be solved by inspection. All jobs are mandatory, overtime is unavailable, and A and B each have four regular hours. J2 takes three hours and only A quoted it. Giving the two-hour J1 to A would overload A, so J1 must go to B. That leaves only J3 to decide. Giving J3 to B costs \$55 + \$75 + \$25 = \$155. Giving it to A raises the total to \$165. [Hand calculation and input quotes](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/94955c17e6ebfcd40bf1c7ea6ba2e0dc7b7dd246/tests/fixtures/weekly-assignment.md)

On December 2, Izzy’s solver and Josh’s prototype agreed on all three variants of this hand calculation. On December 6, both the optimizer and the fixed-order greedy benchmark from main at `c47c308` ran on five small cases. The independent checker at `7e8e5a7` used the scenario inputs to check assignment eligibility, company hours, overtime, deferrals and costs for each returned solution. All ten outputs passed, including the checks on unsuccessful runs. [Earlier solver comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520) · [Five-case results and reproduction commands](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/7e8e5a7096302927f386b677c2c84eab49cec9d4/docs/verification.md#five-cases-against-the-merged-solver-and-benchmark)

| Hand-checked case | Optimizer | Fixed-order greedy benchmark |
| --- | --- | --- |
| Original quotes | J1 → B, J2 → A, J3 → B. Each company worked 3 hours. The minimum cost was \$155. | Assigned J1 to A, then stopped at J2. |
| B’s quote for J3 raised to \$35 | Same observed assignments, now at \$165. Assigning J3 to A also achieves the minimum. | Assigned J1 to A, then stopped at J2. |
| A’s capacity reduced to 2 hours | Infeasible. Only A quoted J2, which needs 3 hours. | Assigned J1 to A, then stopped at J2. |
| Mandatory 5-hour repair, 4 regular hours | A completed the repair. The \$100 quote and one hour of overtime at \$20 gave a cash expense and objective of \$120. | Same assignment, overtime and cost. |
| Mandatory \$60 repair and optional \$30 repair with a \$12 deferral penalty | A completed the mandatory repair and deferred the optional one. Cash expense was \$60 and the objective was \$72. | Same assignment, deferral and costs. |

In each greedy dead end, J2 and J3 remained unassigned and the benchmark returned no objective. In the first two cases, reserving A for J2 allowed the optimizer to complete all three repairs. Only the reduced-capacity case was infeasible, as confirmed by enumerating every eligible assignment. The deferral case shows how a penalty affects the choice even when capacity is available. Completing both repairs would cost \$90. Deferral lowered the objective by \$18. [Hand calculations for overtime and deferral](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/94955c17e6ebfcd40bf1c7ea6ba2e0dc7b7dd246/docs/formulation.md#two-worked-examples-for-overtime-and-deferral)

The checker also rejected deliberately damaged records with omitted mandatory repairs, excess overtime, or incorrect costs. For larger runs, it can verify assignments and recompute costs from the inputs. Assessing optimality also requires the solver’s termination status and objective bound. [Checker tests](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/7e8e5a7096302927f386b677c2c84eab49cec9d4/tests/test_project_verification.py)

### Verification of the final workbook results

The independent checker verified all six results from Izzy’s integrated run at `d1931b1` against scenario inputs reconstructed from the workbook. The workbook and configuration hashes matched the producing commit. Across the six runs, all 242 assignment or deferral records and all 18 company utilization records agreed with the published results. The six summary rows reconciled to the repair payments, overtime premiums, and deferral penalties. [Published run and tables](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/23#issuecomment-7536157224) · [Independent verification and six-scenario comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506)

The greedy and optimized base plans completed the same 29 of 40 repairs with zero overtime and the same \$2,033 deferral penalty. The optimizer reduced cash expense from \$8,761 to \$8,759, lowering the objective from \$10,794 to \$10,792. With Contractor C unavailable, the plan completed 25 repairs and used 15 overtime hours. Gurobi reported optimal solutions within the configured 0.01% relative gap tolerance for all five optimization runs. Four had a zero reported gap. In the higher-penalty run the feasible objective was \$11,163 and the solver bound was \$11,162.50, a relative gap of about 0.00448%.

## Detailed mathematical formulation

### Sets, inputs and decisions

For a selected week, let $J$ be its repairs and $C$ its companies. The set $E\subseteq J\times C$ contains exactly the pairs with a valid quote. Write $C_j=\{c:(j,c)\in E\}$ for the companies that quoted repair $j$, and $J_c=\{j:(j,c)\in E\}$ for the repairs quoted by company $c$. Let $D\subseteq J$ contain the repairs flagged as eligible for deferral. In the supplied workbooks these are priority 2 or 3 jobs with the flag set. All priority 1 repairs are mandatory. [Workbook definitions](../../data/README.md)

| Parameter | Workbook field | Interpretation and units |
| --- | --- | --- |
| $d_j$ | Jobs.Hours | Labor hours to complete repair $j$ once |
| $q_{jc}$ | Quotes.Cost | Dollars quoted for the whole repair, including normal labor and materials |
| $v_j$ | Jobs.DeferralPenalty | Assumed dollar cost of carrying eligible repair $j$ forward one week |
| $H_c$ | Contractors.RegularHours | Regular labor hours available at company $c$ this week |
| $U_c$ | Contractors.MaxOvertime | Maximum additional labor hours company $c$ can supply this week |
| $p_c$ | Contractors.OvertimeSurcharge | Incremental dollars per overtime hour at company $c$ |

The binary assignment variable $x_{jc}$ equals one when $c$ completes $j$. It exists only for $(j,c)\in E$. The binary variable $z_j$ equals one when repair $j$ is deferred. The continuous variable $y_c$ measures overtime hours at company $c$.

### Objective and feasible assignments

The following mixed-integer linear program is solved once per optimization scenario. Equation (1) measures total modeled cost in dollars for the week.

$$
\min_{x,z,y}\quad
\underbrace{\sum_{(j,c)\in E}q_{jc}x_{jc}}_{\text{repair payments}}
+\underbrace{\sum_{c\in C}p_c y_c}_{\text{overtime premiums}}
+\underbrace{\sum_{j\in D}v_j z_j}_{\text{deferral penalties}}.
\tag{1}
$$

$$
\begin{aligned}
\sum_{c\in C_j} x_{jc} + z_j &= 1 && j\in J &\qquad (2)\\
z_j &= 0 && j\in J\setminus D &\qquad (3)\\
\sum_{j\in J_c} d_j x_{jc} &\le H_c+y_c && c\in C &\qquad (4)\\
0 \le y_c &\le U_c && c\in C &\qquad (5)\\
x_{jc}\in\{0,1\} &&& (j,c)\in E &\qquad (6)\\
z_j\in\{0,1\} &&& j\in J &\qquad (7)
\end{aligned}
$$

Equations (2), (3), (6) and (7) give each repair exactly one outcome. For J01, only A quoted, so its row reads $x_{\mathrm{J01},A}+z_{\mathrm{J01}}=1$. Its mandatory flag fixes $z_{\mathrm{J01}}=0$. Thus A must receive the repair, adding six hours to A’s load and \$378 to repair payments. For J03 the row is $x_{\mathrm{J03},A}+x_{\mathrm{J03},C}+z_{\mathrm{J03}}=1$. Its three alternatives contribute \$162, \$210 or \$315, respectively, before overtime. A missing quote eliminates that assignment altogether. A mandatory repair with no eligible company would therefore make (2) and (3) incompatible.

In (4), the left side is the company’s assigned load $L_c$ in hours. Constraints (4) and (5) place a hard ceiling of $H_c+U_c$ on that load. Since each supplied overtime rate is positive, the minimizing choice for any feasible assignment is $y_c=\max(0,L_c-H_c)$. This charges the premium only on hours above regular capacity. The first two terms of (1) then give cash expense directly. The implementation sums penalties over all jobs, which gives the same objective because (3) eliminates every mandatory job’s penalty term. [Gurobi model](../../src/rental_maintenance/model.py)

### Base instance and scenario changes

Selecting the 40 base repairs produces 75 quoted pairs, 10 mandatory jobs and 30 deferrable jobs. Before presolve, the implementation creates 115 binary variables (75 assignments and 40 deferrals), three continuous overtime variables, and 53 constraint rows (40 outcome equations, 10 mandatory equations and three company capacities). The solver enforces (5) through variable bounds. [Base inputs used for independent verification](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/d6dd146e27a4c2aec01eb48345c4299927cc4636/reports/verification/2026-12-08/independent_inputs/base.json)

In A, B, C order, $H=(50,50,40)$, $U=(20,20,20)$ and $p=(30,35,25)$. The base workload requires 165 hours. Completing it all would require at least $165-140=25$ overtime hours across the companies. The optimizer can use fewer by deferring eligible jobs. Company-specific quotes and capacity limits still govern which repairs fit.

- **C unavailable.** Keep all 40 repairs and quotes and set $H_C=U_C=0$. With positive repair durations, (4) rules out every assignment to C. Even using all available overtime, A and B together can supply only 140 hours, so at least 25 hours of repair work must be deferred in any feasible plan.
- **Two urgent repairs added.** Restore normal company capacities and include J41 and J42, their quotes, and their required hours. Equation (3) fixes both new deferral variables at zero.
- **Penalty sensitivity.** Starting separately from the normal base, replace $v_j$ by $0.75v_j$ or $1.25v_j$ for each $j\in D$. These changes affect the objective while leaving the feasible assignments and contractor prices unchanged.

These four alternatives and the base produce five optimization runs. The sixth result is the fixed-order greedy benchmark on the same base inputs.

---

[Josh’s AI-use note for the team statement](../../AI_USE.md#model-and-verification-report-draft).
