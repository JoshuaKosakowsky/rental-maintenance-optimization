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
| Josh | OpenAI Codex | Repository setup, formulation and workbook mapping, synthetic hand examples, and the independent enumeration script. | Checked repository setup and CI, enumerated all three baseline cases, and checked both overtime and deferral examples against the merged solver. |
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

## Formulation and hand-check draft

Josh used Codex to draft the baseline equations, map Dora's workbook fields,
and explore skill, overtime and deferral options. The December 2 revision
follows the working scope in PR #39. Codex wrote the three-job enumeration
script and the synthetic overtime and deferral examples. It compared the
expected assignments and costs with Izzy's model on PR #40 and repeated the
checks after the solver and benchmark reached main at `c47c308`. The initial
[solver comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)
records the outcomes for the three baseline cases.

Codex reconciled the disclosure with the December 8 scope update from #39.

## Independent solution checker

Joshua used Codex to implement the baseline assignment checker for #19
and to add sample results and regression tests. The sample results matched
the independently enumerated hand example, and tests detected deliberately
invalid assignments, costs, and status claims. Codex later extended the checker
to audit native solver and greedy records, including separate cash and penalties.

Codex ran the merged optimizer and greedy benchmark on all five hand cases and
added a regression test that feeds each fresh result to the independent checker.

## Final AI-use statement

Before submission, combine these notes into a brief practical statement describing the AI tools used, their contributions, and how important outputs were reviewed and verified.

Each team member is responsible for confirming the accuracy of their own disclosure. Do not invent another member's usage. A complete prompt transcript is not required by the instructor.
