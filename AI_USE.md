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

## Contributions to complete during the project

| Member | Major AI tools and assistance | How important outputs were verified |
| --- | --- | --- |
| Dora | To be supplied by Dora | To be supplied by Dora |
| Josh | OpenAI Codex assisted with repository setup, formulation, and verification. See [Josh’s report note](#model-and-verification-report-draft). | Compared solver outputs with hand calculations and independently checked assignments, hours, and costs. |
| Izzy | To be supplied by Izzy | To be supplied by Izzy |
| Anete | To be supplied by Anete | To be supplied by Anete |

Before submission, combine these notes into a brief practical statement describing
tools, contributions, and checks. Do not invent another member's usage. A complete
prompt transcript is not required by the instructor.
