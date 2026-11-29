# Team plan

This preserves the proposal's roles and dates. The team readiness target is
December 3, 2026; the course deadline is December 10, 2026. Live task status belongs
in [GitHub Issues](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues)
and the [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

## Responsibilities

| Member | Responsibility and deliverables |
| --- | --- |
| Dora | Explain the problem; create and justify repairs/contractors/costs/hours/skills/availability data; write problem/data/assumptions; organize recording |
| Josh | Define decisions/objective/constraints; hand-check a small example; help Izzy debug; independently verify outputs; write model/verification |
| Izzy | Implement Python/Gurobi model; run benchmark/base/scenarios; provide assignment/cost tables; write numerical results and README |
| Anete | Write recommendations/limitations; format results; combine completed report sections; assemble submission and everyone's AI notes |

Everyone supplies polished writing, their own AI-use notes and recording segment,
and reviews the final report/results/files. Josh and Izzy collaborate on coding
and verification. Anete combines completed sections rather than writing them all.

## Milestones from the proposal

| Due date in 2026 | Milestone | Lead |
| --- | --- | --- |
| [November 13](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/1) | Agree on scope, assumptions and roles; confirm Track A recording | Everyone |
| [November 17](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/2) | Complete data tables and first mathematical model | Dora and Josh |
| [November 22](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/3) | Working Python model and independent verification | Izzy and Josh |
| [November 25](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/4) | Benchmark, optimized base case and both scenarios; share results | Izzy with team |
| [November 28](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/5) | Deliver completed written sections to Anete | Everyone |
| [November 30](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/6) | Combined report; review results and recommendations | Anete with team |
| [December 2](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/7) | Finish recording; test README; review full package | Dora coordinates; everyone contributes |
| [December 3](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestone/8) | Final edits complete; files ready for submission | Anete with everyone |

December 10 is separately tracked as the course submission deadline. No deadline
time is supplied by the documents. Josh's November 28 Thanksgiving comment remains
open for team review; no milestone has been shifted automatically.

## Experiments

1. Greedy benchmark: order by priority then job ID; choose the eligible company
   with remaining capacity and lowest incremental quote plus marginal overtime
   surcharge, breaking company ties alphabetically. Defer optional jobs if
   their penalty is cheaper or no eligible capacity remains. Report mandatory
   assignment failures; they do not prove model infeasibility.
2. Optimized base case: 40 jobs, normal availability; compare the same workload
   and rules, reporting completed/deferred work, cash and total modeled cost.
3. Contractor C unavailable: set its regular and overtime capacity to zero;
   keep the base workload and other inputs unchanged.
4. Two additional urgent repairs: include J41 and J42 with the 40 base jobs
   under normal availability, not combined with the outage.
5. Sensitivity: independently reduce and increase optional-job deferral
   penalties by 25% from the normal base case.

Report assignments, deferred jobs, overtime, repair payments, overtime costs,
deferral penalties and total objective. Explain workload differences rather than
treating modeled objective improvements as cash savings.
