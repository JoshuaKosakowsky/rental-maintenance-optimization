# AI use statement and team notes

## Repository foundation

Joshua used OpenAI Codex to review the supplied proposal and instructor guidelines, recommend and create the repository scaffold, prepare planning issues, transfer proposal comments, configure dependencies and CI, and document review boundaries.

The foundation does not contain an AI-invented project dataset, completed rental optimization model, numerical findings, or final report.

Verification evidence for the setup is recorded in `docs/repository-setup.md` and the associated GitHub Actions runs. Environment tests are distinct from independent model verification.

## Automated reviewer disclosure

JoshKozy is a fully AI reviewer operated for Joshua. Both JoshKozy and JoshuaKosakowsky belong to Joshua. Eligible automated reviews/merges are disclosed as such and are not counted as a second human's review or another teammate's work.

The reviewer never writes code or modifies project files. Its Windows runtime must be separately configured and verified; repository documentation is not installation.

## Team contributions

| Member | AI tools | Major AI assistance | Verification and validation |
| --- | --- | --- | --- |
| Dora | ChatGPT | Synthetic data preparation, assumptions, draft editing, preliminary checks and Phase 1 scope documentation. | Phase 1 compared existing GitHub documentation with Dora's transferred project context and confirmation of prior team discussions; workbook and solver verification are tracked separately. |
| Josh | OpenAI Codex | Repository setup, formulation, hand checks, and drafting the model and verification sections. | Compared solver and benchmark outputs with hand calculations and independently checked assignments, hours, and costs. |
| Izzy | ChatGPT (GPT-6.2) | Development of the Python/Gurobi optimization model (#21), configurable scenario runner, reproducibility functions, fixed-order greedy benchmark (#22), automated tests, debugging, code review assistance, and documentation. | Reviewed generated code against the mathematical formulation and project requirements. Compared small optimization and greedy benchmark examples with manually calculated expected results. All 52 combined automated tests passed locally, including 11 greedy benchmark tests. Ruff linting, formatting, and repository validation also passed. Subsequent numerical experiments and integration verification are tracked under #23 and #19. |
| Anete | To be supplied by Anete | To be supplied by Anete | To be supplied by Anete |

## Workbook input code

Joshua used OpenAI Codex to implement the XLSX loader, draft the input contract,
and add data validation tests. Codex verified the loader against Dora's two
workbooks and a generated large workbook. See [handoff.md](handoff.md) for the
checks and scope decisions still under review.

For the path review on PR #38, Codex read GitHub's CodeQL trace, examined the
CLI caller, added path-selection regression tests, and reran the CLI on both
workbooks. After Izzy confirmed how the local runner selects its configuration,
Codex reproduced the working-directory regression, restored the documented
path behavior, and reran the tests and both original workbooks.

Codex also reconciled the loader branch with the merged optimizer and benchmark.

## Model and verification report draft

Josh used OpenAI Codex to draft the mathematical model and verification
sections from [PR #35](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/35)
and [PR #36](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/36).
Codex checked the notation against the working scope and formulation, ran
Izzy's optimizer and greedy benchmark on synthetic examples, and used an
independent checker to recompute feasibility and costs from the inputs.
The [baseline comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)
and [expanded checker evidence](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7363931384)
support the report tables. Automated PR reviews acting for Josh were AI-assisted.
The integrated workbook results still require independent verification.

Codex updated the report table from the ten independently checked outputs on PR #36 at `7e8e5a7`. Codex refreshed the report against the scope adopted in #39. Josh will check Izzy’s integrated workbook run after she posts it on #23.

## Final AI-use statement

Before submission, combine these notes into a brief practical statement describing the AI tools used, their contributions, and how important outputs were reviewed and verified.

Each team member is responsible for confirming the accuracy of their own disclosure. Do not invent another member's usage. A complete prompt transcript is not required by the instructor.
