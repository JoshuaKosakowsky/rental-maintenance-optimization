# Current handoff

The public repository foundation is ready for team implementation. Start at the
[README](README.md) and [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

## Model and verification sections

- Issue #20 draft on branch `codex/20-model-verification-report` is in
  [Josh's report sections](reports/sections/josh-model-and-verification.md).
  It uses the formulation from PR #35 and independent checks from PR #36.
- Reran `uv run --locked python scripts/check_hand_example.py` (3/3 cases),
  `uv run --locked python scripts/check_solution_example.py` (4/4 sample
  results), and `uv run --locked pytest -q` (24 passed) in the formulation
  worktree with the checker changes.
- The December 2 report for Anete explains the expanded model in
  PR #35, gives the three observed solver outcomes from #18, and documents
  the overtime and optional-deferral cases checked in #19. The linked AI-use
  note covers Josh's contribution. Anete can incorporate these sections now.
  After Izzy posts the integrated runs on #23, Josh verifies them on #19
  and updates the full-workbook comparison.
- On the report checkout, Ruff lint and format, pytest (2 tests),
  `scripts/check_repository.py` and `git diff --check` passed. On checker
  commit `59625e61`, pytest passed 40 tests, the baseline solver output
  passed 3/3 comparisons, and the saved deferral benchmark reproduced
  $60 cash expense and a $72 objective.

## Repository setup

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
