# Decisions and questions

Only explicit owner/team/instructor decisions belong in the adopted column.
Proposal comments are transferred verbatim into relevant GitHub issues for review.

| Topic | Current disposition |
| --- | --- |
| Repository | Owner approved public JoshuaKosakowsky/rental-maintenance-optimization in a separate local subfolder |
| Project scope | 40 base jobs, 20 rental houses, three contractor companies, one week; no appointments, routing, individual scheduling or emergency dispatch |
| Source files | Original Word/PDF remain local; derived guidance and requested comments may be public |
| License | Owner selected Apache-2.0 |
| Python tools | Owner approved Python 3.12, Gurobi, pytest, Ruff, uv.lock and exported requirements.txt |
| Reviewer | Owner approved fully AI JoshKozy review and eligible merges, with no file/code writing |
| Overtime | Included: pooled regular capacity plus capped overtime, charged only for assigned hours exceeding regular capacity |
| Repair priority | Priority 1 mandatory; priorities 2 and 3 may defer when eligible, with higher and lower assumed penalties respectively; urgent issues stabilized before planning |
| November 28 writing deadline | Original date retained; Thanksgiving adjustment remains for team review |
| Track A recording | Required by general instructions/rubric; instructor must clarify format/duration |
| Course-grade share | Instructor PDF says both 20% and 15%; seek clarification |
| Objective | Minimize repair payments + overtime surcharges + deferral penalties; report cash expenses separately |
| Experiments | Normal 40 jobs; C unavailable; two additional urgent jobs under normal availability; separate optional penalty changes of -25% and +25% |
| Actual data and detailed schema | Synthetic inputs prepared outside Git per Dora; schema and file review remain team tasks |
| Final Canvas uploader | Team to designate |

The proposal's descriptive comments connecting this topic to finance/business and
workforce planning support its motivation. They do not expand the model into
revenue management or introduce another objective.

Scope updates reflect prior team discussions as confirmed by Dora on November 28,
2026; formal review of this documentation remains pending.
