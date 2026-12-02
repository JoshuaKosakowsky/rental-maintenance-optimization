# Current handoff

The public repository foundation is ready for team implementation. Start at the
[README](README.md) and [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

- Scope: repository layout, guidance, dependencies, CI/release workflow, planning,
  security controls, and the disclosed AI reviewer policy.
- Planning: six parent issues, 26 native sub-issues, nine dated milestones, and
  all eight original proposal comments attached to the relevant issues.
- Dataset, mathematical model, optimizer, benchmark, results, and final report
  remain assigned team tasks. No project results are claimed by the setup tests.
- The original Word and PDF remain outside the public checkout.
- Python 3.12.14, Gurobi 13.0.3, pytest, Ruff, uv lock and hashed pip exports are set up.
- JoshKozy has accepted Write access. Its policy permits disclosed review and
  eligible merges and forbids all code/file edits and pushes.
- The Windows reviewer runtime still needs operator setup and verification:
  [issue #12](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/12).
- Joshua will invite classmates and map their handles to the documented human leads.
- First team decisions: overtime, repair priority, the Thanksgiving writing date,
  and Track A recording details; see scope parent #1. Original dates are preserved.
- [Setup evidence](docs/repository-setup.md) links checks and live GitHub controls.

## December 2 — Optimization model and scenario runner handoff

Branch: `feat/21-optimization-model`. Refs #21, PR #40.

Implemented:
- Reusable Gurobi optimization model with contractor eligibility, capacity, overtime, and repair deferral constraints.
- Configurable scenario runner covering the base case, contractor outage, additional urgent repairs, and deferral penalty sensitivity.
- CSV and JSON output generation, solver information, input checksums, and reproducibility metadata.
- Git provenance corrections following PR #40 review, including project-root validation and handling unavailable Git information.

Verification:
- Python 3.12.14 and Gurobi 13.0.3.
- All 41 automated tests passed locally on Windows.
- Ruff linting and formatting checks passed.
- Repository validation passed for 58 files.
- Verified small hand-calculated optimization examples and tested Git provenance under different working-directory and source-archive conditions.

Remaining work:
- Integrate the approved workbook loader.
- Complete command-line execution.
- Execute the full project dataset.
- Integrate independent feasibility and cost verification.

The standalone implementation is ready for further review. Full project numerical results have not yet been generated.