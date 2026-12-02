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

## Contributions to complete during the project

| Member | Major AI tools and assistance | How important outputs were verified |
| --- | --- | --- |
| Dora | To be supplied by Dora | To be supplied by Dora |
| Josh | Foundation assistance described above; add later substantive assistance | Add model/verification evidence as completed |
| Izzy | ChatGPT (GPT-6.2) assisted with developing the Python/Gurobi optimization model, scenario runner, automated tests, reproducibility functions, debugging, and documentation. | Reviewed generated code against the agreed mathematical formulation and project requirements, compared small optimization examples with manually calculated expected results, executed 41 automated tests locally, and completed Ruff and repository validation checks. Full dataset execution and independent verification remain pending. |
| Anete | To be supplied by Anete | To be supplied by Anete |

Before submission, combine these notes into a brief practical statement describing
tools, contributions, and checks. Do not invent another member's usage. A complete
prompt transcript is not required by the instructor.
