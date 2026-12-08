# December 8 workbook and runner verification

Dora used ChatGPT/Codex to check her actual Word section, reconcile issue #14,
run the current experiment candidate, and apply Josh's independent checker.
This is supplemental evidence for #16, #19, #23 and #44, not final integrated
acceptance, an independent human review or permission to bypass pending reviews.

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
test also passed. It is provided as a [handoff snippet](snippets/test_real_workbook_cli.py.txt),
not installed as a test before its data and runner dependencies merge.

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

## Handoff and remaining acceptance

Izzy should bring #44 onto reviewed main after #34, add the supplied smoke test,
and regenerate all six artifacts from a clean integrated version. Josh should
check those exact artifacts under #19. Anete can use this table provisionally
and reconcile it against final outputs for #24. Keep #19, #23 and #24 open until
those acceptance steps and eligible review are complete. This evidence does not
rewrite or replace the team's active implementation branches.
