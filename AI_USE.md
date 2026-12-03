# AI use statement and team notes

## Repository foundation

Joshua used OpenAI Codex to review the supplied proposal and instructor guidelines,
recommend and create the repository scaffold, prepare planning issues, transfer
proposal comments, configure dependencies and CI, and document review boundaries.
The foundation does not contain an AI-invented project dataset, completed rental
optimization model, numerical findings, or final report.

Verification evidence for the setup is recorded in `docs/repository-setup.md` and
the associated GitHub Actions runs. Environment tests are distinct from the future
independent model verification led by Josh.

## Automated reviewer disclosure

JoshKozy is a fully AI reviewer operated for Joshua. Both JoshKozy and
JoshuaKosakowsky belong to Joshua. Eligible automated reviews/merges are disclosed
as such and are not counted as a second human's review or another teammate's work.
The reviewer never writes code or modifies project files. Its Windows runtime must
be separately configured and verified; repository documentation is not installation.

## Formulation and hand-check draft

Joshua used OpenAI Codex to draft the baseline equations and a small synthetic
verification fixture. Codex wrote the independent example checker and ran it
to cross-check the expected outcomes by exhaustive enumeration. Josh's hand
review and comparison with the project optimizer are pending.
Codex expanded the formulation for team review with conditional equations
for skill requirements, overtime, and deferral, plus an explicit mapping
to the draft workbook and controlled changes for each scenario.

## Independent solution checker

Joshua used Codex to implement the baseline assignment checker for #19
and to add sample results and regression tests. The sample results matched
the independently enumerated hand example, and tests detected deliberately
invalid assignments, costs, and status claims. Codex later extended the checker
to audit native solver and greedy records, including separate cash and penalties.

For the December 2 revision of #17, Josh used Codex to update the formulation
against Dora's expanded scope in PR #39 and compare its variables, objective
and constraints with Izzy's model in PR #40. Codex reran the existing
three-job hand check. The project solver comparison is recorded in
[issue #18](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520).

## Contributions to complete during the project

For the worked examples in #17, Codex selected synthetic inputs, wrote out the
expected costs and assignments, then ran Izzy's solver to check both outcomes.

| Member | Major AI tools and assistance | How important outputs were verified |
| --- | --- | --- |
| Dora | To be supplied by Dora | To be supplied by Dora |
| Josh | Foundation assistance described above; add later substantive assistance | Add model/verification evidence as completed |
| Izzy | To be supplied by Izzy | To be supplied by Izzy |
| Anete | To be supplied by Anete | To be supplied by Anete |

Before submission, combine these notes into a brief practical statement describing
tools, contributions, and checks. Do not invent another member's usage. A complete
prompt transcript is not required by the instructor.
