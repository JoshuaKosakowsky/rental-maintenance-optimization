# Data ownership and documentation

Dora leads the synthetic project data: 40 base repair jobs across 20 rental
houses and three contractor companies over one week. Inputs have been prepared
outside Git per Dora; the dataset and report draft are tracked in PR #34.

For the XLSX format, see the [workbook input contract](workbook-inputs.md)
for required columns, units, missing values, and validation rules. The workbook
loader was merged through PR #38.

The Excel inputs contain Jobs, Contractors, Quotes and Notes worksheets.
Jobs J01–J40 are base records (BaseJob=1); J41 and J42 are additional urgent
scenario records (BaseJob=0). Jobs include property identifiers, descriptions,
priority, required labor hours, CanDefer and deferral penalties. Contractors
include regular capacity, overtime limit and overtime surcharge. Quotes list
eligible job-company pairs and repair prices including normal labor and
materials; a missing pair means ineligible, not zero price. Notes explain
definitions and scenario assumptions. Durations are fixed by job, in hours;
costs are in dollars. Each completed job goes to one eligible company.

| Company | Regular hours | Overtime limit (hours) | Overtime surcharge ($/hour) |
| --- | ---: | ---: | ---: |
| A | 50 | 20 | 30 |
| B | 50 | 20 | 35 |
| C | 40 | 20 | 25 |

Capacity is pooled company labor, not individual schedules. Base jobs require
165 hours; normal regular capacity is 140 hours and maximum capacity is 200.
Completing all base jobs requires at least 25 overtime hours. Priority 1 is
mandatory (CanDefer=0), even with a zero penalty; eligible priority 2 and 3 jobs
have higher and lower assumed deferral penalties respectively. Overtime is
charged only on assigned hours exceeding regular capacity.

All values are illustrative assumptions, not real quotes or market averages.
Five groups of eight repair profiles use durations of two to six hours and
consistent eligibility by profile; quote and optional penalty multipliers of
0.90–1.10 introduce variation, rounded to whole dollars. Repeated profiles
limit realism. Urgent issues are assumed stabilized before weekly planning;
materials, prices and durations are assumed known.

## Scenario definitions

- Normal: J01–J40, all companies available.
- Outage: J01–J40, C regular and overtime capacity both zero; retain its quotes.
  A and B have 140 maximum hours combined, requiring at least 25 hours of
  optional work to be deferred if feasible.
- Additional urgent work: J01–J42, normal capacity; six additional labor hours.
- Sensitivity: normal base workload, optional penalties multiplied separately
  by 0.75 and 1.25.

The fixed-order greedy benchmark uses the same base workload and normal
contractor availability as the optimized base case.

## Data integration and verification

Store reviewed base inputs in `base/` and explicit scenario changes in
`scenarios/`. Scenario-specific adjustments are controlled through
`configs/scenarios.toml`.

Workbook loading and input validation are implemented in PR #38. Dataset
review and publication are tracked in PR #34. Final integrated numerical
experiments and independent verification are tracked under #23 and #19.

Never publish tenant names, addresses, contact details, credentials or original
course documents.