# December 8 candidate workbook verification archive

Dora used ChatGPT/Codex to check her actual Word section, reconcile issue #14,
run the then-current experiment candidate, and apply Josh's independent checker.
This record preserves earlier supplemental evidence for #16, #19, #23 and #44.
It is not the final integrated run or an independent human review. PRs #34 and
#44 have since merged. Josh separately checked Izzy's final published artifacts
from producing commit `d1931b1`; see the
[December 9 final verification record](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506).
The candidate source hashes and artifacts below remain historical and unchanged.

## Written section consistency

The DOCX at PR #34 head `60c0047` already matches 40 jobs, 20 houses, three
companies, mandatory urgent work, optional deferrals, quote eligibility, overtime,
the capacity table, J41/J42 under normal availability and penalty sensitivity.
It includes an AI-use statement. No substantive rewrite was required; the Word
and Excel bytes remain unchanged. An optional editorial improvement is naming
Lecture 17 before "the example's record count". Final layout, Anete's receipt
and report integration remain team tasks.

## Source combination and method

- Dataset, configuration, merged loader/model/benchmark and base checkout:
  [`60c0047`](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/commit/60c0047b9964c00a412158d27ea3e6e1f226c3fd).
- Override exactly `src/rental_maintenance/run.py` and `tests/test_run.py` from
  Izzy's [PR #44 source `b5536da`](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/commit/b5536da4a22878a205a52098c9ef554504c51422).
- Independent checker: unchanged `verify.py` from Josh's
  [PR #36 source `7e8e5a7`](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/commit/7e8e5a7096302927f386b677c2c84eab49cec9d4).

The candidate has two explicitly recorded source overrides, not a clean merged
commit. The run metadata preserves that dirty status. Published copies normalize
only machine-local path labels. The [manifest](../reports/verification/2026-12-08/source_manifest.json)
records exact source and input hashes. No runtime code, data policy or dependency
is changed by this evidence PR.

On Windows, Python 3.12.14 and Gurobi 13.0.3, the published TOML ran all six
experiments through the real XLSX loader. The existing candidate suite passed
90 tests; Ruff lint/format checks passed. A separate real-workbook CLI smoke
test also passed at that time. The old handoff snippet is now removed because
#44 merged the actual [integration test](../tests/test_integration.py). This
historical 90-test count is not the final integrated suite's 91-test count.

Independent inputs were rebuilt directly from workbook cells with openpyxl and
explicit scenario definitions, without calling the runner's conversion or
scenario-building functions. The checker independently recomputed assignments,
eligibility, mandatory work, deferrals, company hours, capped overtime and cost
components. Every saved result passed. Adding $1 to each reported objective was
rejected in all six cases. The selected job IDs and scenario configuration were
also checked. Saved [scenario inputs](../reports/verification/2026-12-08/independent_inputs/base.json)
make these checks reproducible using Josh's existing checker CLI.

## Observed results

| Case | Completed / selected | Deferred | Overtime hours | Cash expense | Deferral penalty | Objective |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Greedy base | 29 / 40 | 11 | 0 | $8,761 | $2,033 | $10,794 |
| Optimized base | 29 / 40 | 11 | 0 | $8,759 | $2,033 | $10,792 |
| C unavailable | 25 / 40 | 15 | 15 | $8,850 | $2,625 | $11,475 |
| Additional urgent repairs | 31 / 42 | 11 | 0 | $9,301 | $2,033 | $11,334 |
| Lower penalties | 25 / 40 | 15 | 0 | $8,260 | $1,968.75 | $10,228.75 |
| Higher penalties | 33 / 40 | 7 | 0 | $9,598 | $1,565 | $11,163 |

All five solver runs returned OPTIMAL at the configured 0.01% relative tolerance.
The higher-penalty run retained a $11,162.50 bound against a $11,163 incumbent,
with a relative gap of approximately 0.00448%; do not claim all solver gaps were
zero. Feasibility and arithmetic checks alone do not prove global optimality.
The objectives also match the previously independently checked values on #19.

The base methods completed the same 29 repair IDs, making their $2 difference
like for like. Losing C caused four fewer completions and 15 overtime hours.
Two urgent additions raised cost and completions but not the deferred count or
overtime. Penalty sensitivity changes the number of repairs completed; changes
in its objective do not by themselves represent cash savings.

The [raw results](../reports/verification/2026-12-08/run_metadata.json),
[summary](../reports/verification/2026-12-08/summary.csv),
[assignments](../reports/verification/2026-12-08/assignments.csv),
[utilization](../reports/verification/2026-12-08/contractor_utilization.csv) and
[checker outcomes](../reports/verification/2026-12-08/verification_results.json)
retain the run evidence.

## Reproduce the candidate

Use a separate clone so source overrides cannot overwrite someone's work.

```powershell
git fetch origin
git switch --detach 60c0047b9964c00a412158d27ea3e6e1f226c3fd
git restore --source b5536da4a22878a205a52098c9ef554504c51422 -- src/rental_maintenance/run.py tests/test_run.py
uv sync --locked
uv run --locked python -m rental_maintenance.run --config configs/scenarios.toml --output outputs/dora-verification
```

Use the repository's pinned uv 0.12.19 and Python 3.12.14. The exact raw result
can be rechecked from a separate #36 checkout with its existing CLI:

```powershell
uv run --locked python scripts/check_project_result.py PATH/TO/independent_inputs/base.json PATH/TO/run_metadata.json
```

Repeat for greedy_base, contractor_unavailable, additional_repairs,
lower_penalties and higher_penalties JSON inputs. PATH/TO refers to the evidence
files from this PR, kept outside the separate checker checkout.

## Superseded handoff and final verification

The original handoff asked Izzy to integrate reviewed data and a real workbook
test, then run all experiments from a clean checkout. PR #34 merged the data;
PR #44 merged the runner and real integration test after the clean run at
`d1931b1605aa58a094bba8779c21f2d6134b82f8`. Its final artifacts were
[published on #23](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/23#issuecomment-7536157224).
Josh subsequently reported that all six final outputs passed the independent
checker, with 242 job outcomes, 18 utilization records and six summary rows
reconciled. His [final verification record](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506)
is the reference for those final checked figures.

Retain the candidate artifacts here for provenance and the independently
reconstructed scenario inputs. Do not present their dirty-source metadata as
final clean-run provenance. The archived inputs were also used by Josh when
checking the final artifacts. Submission-package reproduction remains under
#30; report and submission acceptance are separate. This archive does not
replace or reopen the already completed integration work.
