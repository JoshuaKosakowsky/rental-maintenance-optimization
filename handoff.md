# Current handoff

The public repository foundation is ready for team implementation. Start at the
[README](README.md) and [Project](https://github.com/users/JoshuaKosakowsky/projects/3).

## Independent solution checker

- The #19 checker builds on the #17 formulation and validates required jobs,
  eligible quotes, capacity, status, and cost for the baseline. The
  [verification instructions](docs/verification.md) document the runnable fixture
  and sample result format.
- On Windows, `uv run --locked python scripts/check_solution_example.py`
  verified 4/4 result records. The enumeration of hand cases passed 3/3.
  `uv run --locked pytest` passed 24 tests, including the environment checks.
  Ruff lint and format checks, the repository check, and the dependency
  export checks also passed.
- The expanded [project result checker](docs/verification.md#check-a-project-result)
  accepts Izzy's solver and greedy result formats. Both methods were exercised
  on five small cases, including the two worked examples from #17. Use the
  documented CLI with independent inputs when full-workbook outputs are available.

## Formulation and hand check

- The [two worked examples](docs/formulation.md#two-worked-examples-for-overtime-and-deferral)
  now give #19 independent expected values for overtime and optional deferral.
  Both matched the assignments, hours, cash, penalties and objective returned
  by Izzy's `solve_model` at `10e47157` with Gurobi 13.0.3. The original
  three-case hand check, both pytest tests, and Ruff lint and format passed.

- Branch `codex/17-formulation-hand-check` contains the
  [weekly assignment formulation](docs/formulation.md) for #17 and a
  [three-job fixture](tests/fixtures/weekly-assignment.md) for #18.
  The formulation follows Dora's expanded working scope in draft PR #39.
  Josh and Izzy can review assignment, deferral, pooled capacity, overtime,
  cash expense, objective and the five scenarios together in PR #35.
- Rechecked 3/3 hand cases and 8/8 Gurobi fixture comparisons on the demo
  branch. A separate hand-case enumeration checked the deferral equation
  with one mandatory case and one allowed deferral at a sample penalty.
- Exhaustive enumeration independently checked all four eligible assignment
  combinations against the worksheet. It confirmed a unique optimum of 155
  dollars, two optima at 165 dollars after a quote change, and infeasibility
  after reducing contractor A's hours. It also confirmed the fixed-order
  greedy dead end.
- Run `uv run --locked python scripts/check_hand_example.py` to reproduce
  the three cases. The checker passed all three with the standard library.
  A deliberately incorrect expected cost returned exit status 1.
- On Windows, the locked install, Ruff lint and formatting checks, both
  environment tests, repository checks, and both dependency export checks
  passed. The [project solver comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)
  records the three baseline outcomes.
- For this #17 revision, Codex compared the equations with Izzy's model at
  `10e47157` and the scenario inputs with Dora's scope at `5c65dcf2`.
  Ruff lint and format, pytest (2 tests), `scripts/check_repository.py`
  and `scripts/check_hand_example.py` (3 cases) passed in the locked environment.
  Dora and Izzy can review the updated rules. Independent checks for expanded
  workbook results belong to #19.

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
