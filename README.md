# Rental Maintenance Optimization

MSBC 5680, Fall 2026 · Track A Optimization Analysis · Dora, Josh, Izzy, and Anete

A property manager coordinates 40 maintenance jobs across 20 rental houses in
one week using three qualified contractor companies. The model minimizes repair
payments, overtime surcharges, and assumed deferral penalties. Urgent repairs
are mandatory; eligible lower-priority repairs may be postponed. Cash expenses
are reported separately from deferral penalties. Data are synthetic; exact
appointments, routing, individual schedules, and emergency dispatch are excluded.

**Current status:** The optimization model, fixed-order greedy benchmark,
and XLSX workbook loader have been implemented through PRs #40, #41, and #38.
The finalized synthetic workbooks and draft problem/data section were merged
through PR #34; see the [data documentation](data/README.md).

The integrated numerical experiment runner has completed all six experiments
using the finalized inputs. All 91 automated tests passed, including the
real XLSX-to-runner integration smoke test. Final results are in [#23](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/23).
Josh independently verified the six runs from merged PR #44 and posted the
[comparison in #19](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506).
Use these results for the numerical section in #24 and the integrated paper in #26.
The README and experiment results were also checked on December 10, 2026, from a
fresh repository ZIP. See [clean-environment reproduction](#clean-environment-reproduction).

## Start here

1. Read [the requirements](docs/requirements.md) and [team plan](docs/team-plan.md).
2. Find your task in the [Project](https://github.com/users/JoshuaKosakowsky/projects/3),
   [parent/sub-issues](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues),
   and [dated milestones](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/milestones).
3. Follow [CONTRIBUTING](CONTRIBUTING.md) to branch, change, test, and open a PR.
4. Put reusable Python functions in `src/rental_maintenance/`; small shared
   helpers belong in `src/rental_maintenance/common/` when they have real callers.

Team readiness target: **December 3, 2026**. Canvas deadline: **December 10, 2026**.
The proposal's milestone dates are preserved. Dates do not imply a submission
time; the instructor's documents do not specify one.

## Repository map

```text
rental-maintenance-optimization/
├── .github/                Issue/PR templates, reviewers, dependencies, CI/release
├── src/rental_maintenance/  Importable reusable analysis code
│   ├── common/             Small helpers shared by actual callers
│   ├── data.py             XLSX workbook loading and input validation
│   ├── model.py            Gurobi optimization model
│   ├── baseline.py         Fixed-order greedy benchmark
│   └── run.py              Numerical experiment runner and output generation
├── data/
│   ├── base/               Synthetic base workbook
│   └── scenarios/          Explicit scenario and sensitivity input changes
├── configs/                Nonsecret run/scenario settings
├── tests/
│   └── fixtures/           Small independently checked verification instances
├── docs/                   Requirements, formulation, verification, team guidance
├── reports/
│   ├── sections/           Each member's polished writing
│   └── figures/            Figures for the report appendix
├── scripts/                Repository checks and source-package helpers
├── outputs/                Generated analysis results, ignored by Git
├── dist/                   Generated source archives, ignored by Git
├── README.md               Setup and navigation
├── AGENTS.md               Contributor and AI reviewer role boundaries
├── CONTRIBUTING.md         Team development workflow
├── AI_USE.md               AI assistance and how outputs were verified
├── SECURITY.md             Private security reporting and credential handling
├── LICENSE                 Apache License 2.0
├── pyproject.toml          Authoritative Python dependency declarations
├── uv.lock                 Exact resolved dependencies
├── requirements.txt        Generated runtime requirements for pip users
├── requirements-dev.txt    Generated development requirements for pip users
└── .python-version         Tested Python version
```

The original proposal and instructor PDF remain local, outside this public
repository. [Source notes](docs/source-notes.md) identify the source versions.

## Install and check

Use **64-bit Python 3.12**. The tested patch version is in `.python-version`.
The approved solver is Gurobi. This project pins `gurobipy==13.0.3`; another solver
requires instructor approval. Gurobi's pip package includes a limited license for
small models. Check the [solver notes](docs/reproducibility.md) before scaling up.

Recommended, using **uv 0.12.19**:

```bash
git clone https://github.com/JoshuaKosakowsky/rental-maintenance-optimization.git
cd rental-maintenance-optimization
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
uv run --locked python scripts/check_repository.py
```

These commands work in PowerShell and macOS/Linux shells once Git and uv are
installed. [Official uv installation instructions](https://docs.astral.sh/uv/getting-started/installation/)
explain installation and choosing a specific version.

Alternatively, use pip. In **PowerShell**:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts/check_repository.py
```

On **macOS/Linux**:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements-dev.txt
.venv/bin/python -m pip install --no-deps --no-build-isolation -e .
.venv/bin/python -m pytest
.venv/bin/python scripts/check_repository.py
```

`requirements.txt` contains runtime dependencies. `requirements-dev.txt` also
includes tests, linting, and the build backend for the editable install above.
Both are generated from `uv.lock`; do not edit them by hand. See
[reproducibility](docs/reproducibility.md) for dependency regeneration and
analysis reproducibility guidance.

## Validate workbook inputs

From the repository root, validate the normal-availability workbook:

```bash
uv run --locked python -m rental_maintenance.data data/base/rental_maintenance_data_40_jobs.xlsx
```

Validate the separate contractor-unavailability workbook:

```bash
uv run --locked python -m rental_maintenance.data data/scenarios/rental_maintenance_contractor_C_unavailable.xlsx
```

The command reports job, contractor, and quote counts, plus jobs without quotes.
A malformed input reports the workbook and, for table errors, the worksheet,
row, and field.

Both supplied workbooks contain 42 repair records, three contractor companies,
and 77 eligible assignment quotes. Only 40 repairs belong to the base workload;
the remaining two repairs are reserved for the additional urgent repair scenario.

The [workbook input contract](data/workbook-inputs.md) lists required headers,
units, and how the loader handles new rows and optional fields.

See the [data documentation](data/README.md) for synthetic data provenance,
repair priorities, capacity assumptions, eligibility, and scenario definitions.

## Run numerical experiments

After installing the locked dependencies, execute the numerical experiments using the supplied synthetic workbook
and scenario configuration:

```bash
uv run --locked python -m rental_maintenance.run --config configs/scenarios.toml --output outputs/final_experiment_01
```

The configuration uses the normal-availability workbook at
`data/base/rental_maintenance_data_40_jobs.xlsx`.

A working Gurobi license is required to execute the optimization scenarios.
Do not publish license files, credentials, or machine-specific license settings.

### Experiments

The runner executes six numerical experiments:

| Experiment | Description |
| --- | --- |
| Greedy base | Fixed-order greedy assignment of the 40 base repairs. |
| Optimized base | Gurobi optimization of the same 40 repairs. |
| Contractor C unavailable | Base workload with C's regular and overtime capacities set to zero. |
| Additional urgent repairs | Expanded workload of 42 repairs under normal contractor availability. |
| Lower deferral penalties | Base workload with optional deferral penalties reduced by 25%. |
| Higher deferral penalties | Base workload with optional deferral penalties increased by 25%. |

All experiments use the same underlying workbook. Scenario transformations
are applied through the configuration without modifying the original files.

The additional urgent repairs are J41 and J42. They are excluded from the
base, contractor-unavailability, and penalty sensitivity experiments.

The separate contractor-unavailability workbook documents the equivalent
capacity change but is not required for the configured experiment run.

### Generated outputs

The runner produces four files in the specified output directory:

| File | Contents |
| --- | --- |
| `summary.csv` | Scenario statuses, objective values, repair costs, overtime expenses, deferral penalties, and workload summaries. |
| `assignments.csv` | Repair-level contractor assignments and deferral outcomes. |
| `contractor_utilization.csv` | Contractor assigned hours, regular hours used, and overtime usage. |
| `run_metadata.json` | Experiment settings, solver information, input checksums, Git provenance, and detailed results. |

Generated outputs are ignored by Git. Retain the output files together with
the producing commit and execution command for reproducibility and independent
verification.

Record the workbook and configuration checksums when comparing results
from different runs.

### Interpret numerical results

The modeled objective consists of:

- Repair payments.
- Overtime surcharges.
- Assumed deferral penalties.

Cash expense includes repair payments and overtime surcharges but excludes
deferral penalties. A reduction in modeled cost does not necessarily represent
an equivalent reduction in cash expense.

Compare completed and deferred repair IDs when evaluating the greedy and
optimized base cases. Changes in the number or identity of completed repairs
can affect the interpretation of cost differences.

The greedy benchmark provides a comparison solution, not a guarantee of
global optimality. A greedy assignment failure does not establish that the
optimization model is infeasible.

Optimization results must be interpreted using the reported solver status,
objective bound, and optimality gap. The configured relative optimality
gap tolerance is 0.01%.

## Verification and reproducibility

The final integrated numerical experiments were executed on December 8, 2026
(Mountain Time) from clean commit
`d1931b1605aa58a094bba8779c21f2d6134b82f8`.

The execution used Python 3.12.14, Gurobi 13.0.3, solver seed 0,
one solver thread, and a relative MIP gap tolerance of 0.01%.

Verification at the producing commit included:

- All 91 automated tests passed.
- The real XLSX-to-runner integration smoke test passed.
- Ruff linting and formatting checks passed.
- Repository validation passed for 67 files.
- All six objective values matched the preliminary execution.
- Repair assignments and contractor utilization CSV files were unchanged
  relative to the preliminary execution.
- Workbook and configuration SHA-256 checksums matched.

The greedy benchmark returned `GREEDY_FEASIBLE`. All five optimization
scenarios returned `OPTIMAL` within the configured tolerance. Four had
zero reported optimality gaps; the higher-penalty scenario had a reported
gap of approximately 0.00448%.

Use the installation and verification commands above to repeat the automated
checks. Use the numerical experiment command to reproduce the analysis.

Final numerical artifacts are available in
[issue #23](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/23).
Machine-specific input and configuration paths were normalized in the
publication metadata; numerical results and provenance hashes were preserved.

Automated tests and successful solver execution are distinct from independent
solution verification. Independent checks of assignments, deferrals, labor
hours, overtime, and objective calculations are tracked under issue #19.

See [reproducibility](docs/reproducibility.md) and [handoff](handoff.md)
for additional implementation and verification evidence.

### Clean-environment reproduction

On December 10, 2026, Izzy Racine extracted a fresh repository ZIP at
`d6dd146e27a4c2aec01eb48345c4299927cc4636` on Windows and created a new virtual
environment with Python 3.12.14, uv 0.12.19, and Gurobi 13.0.3. Locked dependency
installation, Ruff linting and formatting, all 91 tests, repository validation,
and validation of both Excel workbooks passed. She ran the analysis command above
and reproduced all six published objective values exactly. All five optimization
runs satisfied the documented 0.01% relative gap tolerance.
The [rehearsal in #30](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/30#issuecomment-7610252195)
records setup and validation. The [reproduction evidence](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/50#issuecomment-7610435801)
records the exact ZIP revision, all six objective comparisons, the input and
configuration SHA-256 hashes, and all four generated output files.

The [final independent verification in #19](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506)
covers all six published scenarios and reconciles the numerical summaries and
contractor utilization. Issue #30 tracks acceptance of the assembled submission
package.

## Team and review

| Member | Responsibility |
| --- | --- |
| Dora | Problem, data and assumptions |
| Josh | Formulation and independent verification; collaborate with Izzy |
| Izzy | Python implementation, experiments, results, README |
| Anete | Recommendations, limitations, report integration, submission assembly |

Everyone supplies their written section and AI-use notes and reviews the final package.

**JoshKozy is a fully AI code reviewer operated for Joshua. It does not write
code or modify project files.** It may review and merge eligible PRs through a
separately configured restricted reviewer profile. Both JoshKozy and
JoshuaKosakowsky belong to Joshua: this is disclosed automated review, not another
human's review or another teammate's contribution. See [reviewer policy](docs/ai-reviewer.md)
and [setup status](docs/reviewer-setup.md). Cloning this repository does not install
or start that reviewer.

AI-assisted contributions and their verification are documented in
[AI_USE.md](AI_USE.md).

## Deliverables and license

Track A requires a 10–12-page double-spaced analytical report, reproducible Python
code and data, a short README, and a brief AI-use statement. Put tables, graphs, and computer output in the appendix and refer to them from the report.
[The submission checklist](docs/submission-checklist.md) includes the
appendix limit and final review steps. Required files go to Canvas; a GitHub link
only supplements them.

Team-authored repository content is licensed under [Apache-2.0](LICENSE).
Third-party dependencies and the original course documents retain their own terms.
