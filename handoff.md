# Current handoff

## Workbook path review for PR #38

CodeQL traced the positional argument in the local validation command to the
read-only workbook open. The operator chooses that file. Review of the CLI and
workflow found no external request or workbook cell supplying the filename.
The [input contract](data/workbook-inputs.md) documents this assumption for Izzy.
An independent reviewer should confirm this interpretation before disposition
of [alert 1](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/security/code-scanning/1).

The CLI tests cover a relative filename and an absolute filename outside the
working directory and compare the workbook bytes before and after reading.
Both workbooks from PR #34 at `2b8991ed` yielded 42 jobs, 3 companies and
77 quotes apiece. The loader API and workbook schema are the same.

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

## Workbook input code

- Branch `codex/13-workbook-inputs` starts from `main`. The loader and CLI read
  user-supplied XLSX files using the proposed [workbook contract](data/workbook-inputs.md).
  The two workbooks from [draft PR #34](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/34)
  served as verification inputs.
- On Windows with Python 3.12.14, the locked install, Ruff lint and format
  checks, 20 pytest tests, repository checks, and dependency export checks
  passed. Each draft workbook loaded with 42 jobs, 3 contractors, and 77 quotes.
  The 40 base jobs totaled 165 hours. Contractor C's regular and overtime
  hours changed from 40 and 20 to zero in the disruption workbook.
- The loader processed 100,042 jobs, 250 contractors, and 200,084 quotes in
  about 8 seconds from a 4.54 MiB generated workbook. This measured validation and
  indexing. Model feasibility and solve time require separate evidence.
- Agree on the schema and scope before wiring the loader into the model. The
  loader preserves the draft workload, overtime, and deferral fields for a
  later runner to interpret.
