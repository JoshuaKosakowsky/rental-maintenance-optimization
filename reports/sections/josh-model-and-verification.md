# Mathematical model and independent verification

## Mathematical model

Each week the property manager decides which company will complete each repair and which eligible repairs to carry forward. The base workload contains 40 repairs across 20 houses. Companies A, B and C each supply a pool of weekly labor hours. The workbook gives one duration per repair and a price for each company that quoted it. A company can receive a repair only if it provided a valid quote. [Workbook assumptions](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/60c0047b9964c00a412158d27ea3e6e1f226c3fd/data/README.md)

| Symbol | Meaning | Units or domain |
| --- | --- | --- |
| $J$, $C$, $E$ | Selected repairs, companies, and eligible repair–company pairs | $E\subseteq J\times C$ |
| $D$, $v_j$ | Repairs eligible for deferral and penalty for deferring repair $j$ | Subset of $J$, dollars per deferred repair |
| $q_{jc}$, $d_j$ | Company's quote including normal labor and materials, and repair duration common to all eligible companies | Dollars per repair, labor hours per repair |
| $H_c$, $U_c$, $p_c$ | Regular capacity, overtime cap, and incremental overtime premium for company $c$ | Hours per week, hours per week, dollars per overtime hour |
| $x_{jc}$, $z_j$ | Indicators for assigning repair $j$ to company $c$ and for deferring repair $j$ | Binary |
| $y_c$ | Overtime allocated to company $c$ | Continuous labor hours |

Each repair must have exactly one outcome. Priority 1 repairs must be completed. Priority 2 and 3 repairs may be deferred only when the workbook flags them as eligible. These rules prevent the model from splitting a repair across companies or paying a penalty to skip a mandatory repair.

$$
\begin{aligned}
\sum_{c:(j,c)\in E}x_{jc}+z_j &= 1 && (j\in J),\\
z_j &= 0 && (j\in J\setminus D),\\
\sum_{j:(j,c)\in E}d_jx_{jc} &\le H_c+y_c && (c\in C),\\
0\le y_c &\le U_c && (c\in C).
\end{aligned}
$$

The last two constraints require each company to cover its assignments with its own regular and overtime hours. Cash expense $K$ consists of quote payments plus overtime premiums. The objective adds the assumed cost of deferring eligible work. With positive premiums, the least-cost plan uses overtime only for assigned hours above regular capacity.

$$
K=\sum_{(j,c)\in E}q_{jc}x_{jc}+\sum_{c\in C}p_cy_c,
\qquad \min_{x,y,z}\left(K+\sum_{j\in D}v_jz_j\right).
$$

Five runs use the same equations. Starting from the normal 40-repair week, one run sets both of C’s capacities to zero. Another adds mandatory repairs J41 and J42 with all companies available. Two sensitivity runs multiply eligible deferral penalties by 0.75 and 1.25 separately under normal conditions. To interpret a cost difference, compare completed and deferred work alongside cash expense and total objective. [Formulation and scenario definitions](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/94955c17e6ebfcd40bf1c7ea6ba2e0dc7b7dd246/docs/formulation.md)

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

---

[Josh’s AI-use note for the team statement](../../AI_USE.md#model-and-verification-report-draft).
