# Data ownership and documentation

Dora (`chinchillad-ux`) leads the synthetic dataset: 40 base repair jobs across
20 rental houses, three contractor companies and one planning week. Scope,
overtime, priorities and optional deferrals follow the documentation merged in
PR #39 at `cd06c17`. This data intake is tracked in PR #34. Original course documents remain
outside the public repository.

## Files and provenance

- [Normal-availability workbook](base/rental_maintenance_data_40_jobs.xlsx):
  40 base jobs and two additional urgent scenario records.
- [Contractor C unavailable workbook](scenarios/rental_maintenance_contractor_C_unavailable.xlsx):
  the same Jobs and Quotes tables; C's regular and overtime capacities are zero.
- Dora's [problem, data and assumptions draft](../reports/sections/Rental_Maintenance_Problem_and_Data_draft.docx).

The two workbooks are the originals supplied in PR #34. The Word file on this
report branch now incorporates Josh’s model and verification. Dora’s
[original section](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/blob/60c0047b9964c00a412158d27ea3e6e1f226c3fd/reports/sections/Rental_Maintenance_Problem_and_Data_draft.docx)
is available at the reviewed intake revision.
They contain synthetic property and company identifiers, not real tenant records,
market averages or observed contractor quotes. Dora's author metadata is retained
in the supplied outage workbook and report draft. The draft includes AI-use notes.

## Workbook schema

See the merged [workbook input contract](workbook-inputs.md) for loader validation,
optional fields and missing-value behavior. This supplied project dataset populates
all fields below; loader-level optionality does not remove scenario requirements.

| Worksheet | Fields, keys and units |
| --- | --- |
| Jobs | `Job`: unique repair ID; `House`: synthetic property ID; `Description`: repair description; `Priority`: 1 urgent, 2 routine, 3 minor; `Hours`: labor hours per job; `CanDefer`: 1 permits deferral, 0 requires completion; `DeferralPenalty`: dollars per job deferred one week; `BaseJob`: 1 base workload, 0 scenario addition. |
| Contractors | `Contractor`: unique company ID; `RegularHours` and `MaxOvertime`: pooled company labor hours per week; `OvertimeSurcharge`: additional dollars per overtime hour. |
| Quotes | `Job` and `Contractor`: existing IDs and unique eligible assignment pair; `Cost`: dollars per completed job including normal labor and materials. An absent pair is ineligible, not free. |
| Notes | Definitions, units, synthetic-value rationale and scenario instructions. The loader does not treat these notes as model inputs. |

Headers are in row 1 and each later populated row is one record. Both workbooks
contain 42 job records, three companies and 77 eligible quotes. Select
`BaseJob = 1` to obtain J01-J40 and their matching quotes for the 40-job base and
outage cases. Include J41 and J42 only for additional urgent work. Do not count
all 42 rows as the base workload.

Priority is required for the project's greedy ordering. Priority 1 jobs have
`CanDefer = 0` and must be completed even with a zero deferral penalty. Eligible
priority 2 and 3 jobs have higher and lower assumed postponement penalties.
Each completed job is assigned to exactly one eligible company.

## Capacity, prices and assumptions

| Company | Regular hours | Maximum overtime hours | Overtime surcharge ($/hour) |
| --- | ---: | ---: | ---: |
| A | 50 | 20 | 30 |
| B | 50 | 20 | 35 |
| C | 40 | 20 | 25 |

Base work requires 165 labor hours. Normal availability provides 140 regular
hours and 200 hours including maximum overtime. Completing every base job
requires at least 25 overtime hours, subject to qualifications and whole-job
assignments. The model may instead defer eligible work. Overtime surcharges apply
only to each company's assigned hours exceeding regular availability; quotes
already include normal labor. Report cash expense separately from assumed
penalties and total modeled cost.

Five groups of eight repair profiles use two-to-six-hour durations and consistent
eligibility by profile. Deterministic quote and optional-penalty multipliers of
0.90-1.10 introduce modest variation, rounded to whole dollars. Values are
illustrative assumptions; repeated profiles limit realism. Capacity was scaled
with workload. Urgent problems are stabilized before weekly planning; materials,
prices and durations are known. Exact appointments, routes, individual worker
schedules and emergency dispatch are excluded.

## Scenarios and benchmark

The existing [scenario configuration](../configs/scenarios.toml) uses the normal
base workbook for all five optimization cases and applies transformations in
code. The separate outage workbook records the same intended capacity change;
it is not necessary to replace the configuration's workbook path with it.

| Case | Workload and changes |
| --- | --- |
| Normal | J01-J40; all three companies available. |
| C unavailable | Same 40 jobs; set C regular and overtime capacity to zero, retain eligibility and quotes. A and B provide at most 140 hours, so at least 25 hours of optional work must wait if feasible. |
| Additional urgent repairs | J01-J42 under normal availability; J41 and J42 each add three mandatory labor hours, for 171 hours total. Do not combine with the outage. |
| Lower penalties | Normal 40-job workload; optional penalties multiplied by 0.75. |
| Higher penalties | Normal 40-job workload; optional penalties multiplied by 1.25. |

The greedy benchmark processes priority then job ID, chooses eligible companies
by quote plus marginal overtime cost and breaks company ties by ID. Optional
jobs may defer when their penalty is strictly cheaper or capacity is unavailable.
Mandatory assignment failure is reported and does not prove model infeasibility.
Use identical inputs and business rules for each benchmark comparison; explain
completed/deferred workload and separate cash from modeled cost.

## Validation and next steps

PR #38 implements workbook loading and validation. Input checks are distinct from
optimization feasibility and independent solution verification. The handoff records
checks performed on the current reconciliation. Final integrated runs and output
verification remain tracked under #44, #23 and #19. No final numerical results are
established by this documentation update.

Keep public inputs synthetic. Do not add tenant names, addresses, contact details,
credentials, solver licenses or original course documents.
