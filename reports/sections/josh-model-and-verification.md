# Mathematical model and independent verification

## Mathematical model

Each week the property manager decides which company will complete each repair and which eligible repairs to carry forward. The base workload contains 40 repairs across 20 houses. Companies A, B and C each supply a pool of weekly labor hours. The workbook gives one duration per repair and a price for each company that quoted it. A company can receive a repair only if it provided a valid quote. [Workbook assumptions](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/5c65dcf2ca12f1726d069dbba4421fc3317b68bf/data/README.md)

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

Five runs use the same equations. Starting from the normal 40-repair week, one run sets both of C’s capacities to zero. Another adds mandatory repairs J41 and J42 with all companies available. Two sensitivity runs multiply eligible deferral penalties by 0.75 and 1.25 separately under normal conditions. To interpret a cost difference, compare completed and deferred work alongside cash expense and total objective. [Formulation and scenario definitions](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/9814c011da9bc20a9a8182a2301633fb57b3c74c/docs/formulation.md)

## Independent verification

### Comparison with Izzy’s project solver

The three-repair hand check can be solved by inspection. All jobs are mandatory, overtime is unavailable, and A and B each have four regular hours. J2 takes three hours and only A quoted it. Giving the two-hour J1 to A would overload A, so J1 must go to B. That leaves only J3 to decide. Giving J3 to B costs \$55 + \$75 + \$25 = \$155. Giving it to A raises the total to \$165. [Hand calculation and input quotes](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/9814c011da9bc20a9a8182a2301633fb57b3c74c/tests/fixtures/weekly-assignment.md)

On December 2, 2026, Izzy’s solver at commit 10e47157 and Josh’s prototype ran on the same three cases using Gurobi 13.0.3. Each produced the outcomes below. The independent checker recomputed hours and costs using the returned assignments and original inputs. [Recorded solver comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)

| Fixture | Independent expectation | Observed solver status and assignment | Independent check |
| --- | --- | --- | --- |
| Original quotes | Unique optimum of \$155 | Optimal. J1 → B, J2 → A, J3 → B. | A and B each used 3 h. Quotes totaled \$155. |
| B’s quote for J3 raised to \$35 | Either company can take J3 at an optimum of \$165. | Optimal. J1 → B, J2 → A, J3 → B. | A and B each used 3 h. Quotes totaled \$165. Assigning J3 to A also satisfies the hand check. |
| A’s capacity reduced to 2 h | Infeasible because J2 alone needs 3 h from A. | Infeasible. No solution, assignments, or objective. | The capacity shortfall establishes infeasibility independently. |

### Overtime, deferrals, and the greedy benchmark

Two small cases isolate the cost components that the original fixture sets to zero. Both the optimizer and the fixed-order greedy benchmark matched the hand calculations. [Worked examples](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/9814c011da9bc20a9a8182a2301633fb57b3c74c/docs/formulation.md#two-worked-examples-for-overtime-and-deferral)

| Case | Observed decision | Cash expense | Objective |
| --- | --- | ---: | ---: |
| Mandatory five-hour repair with four regular hours available | A completes it using one overtime hour. The quote is \$100 and the overtime premium is \$20. | \$120 | \$120 |
| Mandatory \$60 repair and optional \$30 repair with a \$12 deferral penalty | A completes the mandatory repair and defers the optional one. Both would fit within regular hours. Completing both would cost \$90. | \$60 | \$72 |

The checker accepted ten actual outputs across the five small cases, one from each method per case. On the original fixture, the greedy benchmark assigned J1 to A and then ran out of capacity for J2. The optimizer found the \$155 plan by reserving A for J2. This explains how a greedy dead end can occur on a feasible problem. Regression tests confirmed that the checker rejected omitted mandatory work, excess overtime, and incorrect cash expenses or objectives. The hand calculations establish the small-case optima. For larger runs, the checker verifies assignment feasibility and cost accounting, while optimality additionally depends on the solver’s termination status and bound. [Checker evidence and reproduction instructions](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/59625e618a8d116345f5d1759ac0fb1ebb68fc45/docs/verification.md#check-a-project-result)

### Pending full-workbook comparison

Once Izzy supplies the integrated base and scenario outputs under #23, Josh will check assignments, deferred jobs, company hours, cash expense, and objective against the inputs for each run. That verification will accompany Izzy’s numerical results. [Full-workbook verification handoff](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7363931384)

---

[Josh’s AI-use note for the team statement](../../AI_USE.md#model-and-verification-report-draft).
