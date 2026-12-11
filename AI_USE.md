# AI use statement and team notes

## Repository foundation

Joshua used OpenAI Codex to review the supplied proposal and instructor guidelines, recommend and create the repository scaffold, prepare planning issues, transfer proposal comments, configure dependencies and CI, and document review boundaries.

The foundation does not contain an AI-invented project dataset, completed rental optimization model, numerical findings, or final report.

Verification evidence for the setup is recorded in `docs/repository-setup.md` and the associated GitHub Actions runs. Environment tests are distinct from independent model verification.

## Dora's draft input intake

Joshua used Codex to organize Dora's supplied workbooks and draft section,
check their consistency, and document the proposed scope and file provenance.
PR #34 preserved the supplied Office files byte for byte. Dora's AI-use statement for her
dataset and writing is included in her [draft section](reports/sections/Rental_Maintenance_Problem_and_Data_draft.docx).

## Automated reviewer disclosure

JoshKozy is a fully AI reviewer operated for Joshua. Both JoshKozy and JoshuaKosakowsky belong to Joshua. Eligible automated reviews/merges are disclosed as such and are not counted as a second human's review or another teammate's work.

The reviewer never writes code or modifies project files. Its Windows runtime must be separately configured and verified; repository documentation is not installation.

## Team contributions

| Member | AI tools | Major AI assistance | Verification and validation |
| --- | --- | --- | --- |
| Dora | ChatGPT | Synthetic data preparation, assumptions, draft editing, preliminary checks and Phase 1 scope documentation. | Phase 1 compared existing GitHub documentation with Dora's transferred project context and confirmation of prior team discussions; workbook and solver verification are tracked separately. |
| Josh | GPT-6.2 Sol and GPT-6.2 Astra in OpenAI Codex | Repository setup, formulation, hand checks, and drafting the model and verification sections. | Compared solver and benchmark outputs with hand calculations and independently checked assignments, hours, and costs. |
| Izzy | ChatGPT (GPT-6.2) | Assisted with development of the Python/Gurobi optimization model (#21), fixed-order greedy benchmark (#22), workbook integration and numerical experiment runner (#23), automated tests, reproducibility metadata, debugging, code review, documentation conflict resolution, numerical interpretation, and report editing. | Reviewed generated code against the mathematical formulation and project requirements. Compared small examples with manually calculated expected results, independently tested workbook loading and data integrity, and inspected dataset files for privacy concerns. Executed all six final numerical experiments from clean integrated commit d1931b1. All 91 automated tests passed, including the real XLSX-to-runner integration smoke test. Ruff linting, formatting, and repository validation passed. Final objective values, repair assignments, contractor utilization, and input checksums matched the preliminary execution. Preliminary numerical results were also reproduced by team members. Final artifacts were published under #23 for independent verification under #19. |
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

## PR #34 documentation reconciliation

Dora used ChatGPT/Codex to reconcile the input-intake branch with current main
and the reviewed scope documentation in PR #39, document Priority and scenario
selection, and preserve the supplied workbook and report bytes. Verification
commands and outcomes are recorded in handoff.md. No final report rewriting,
model changes or final integrated numerical claims are part of this update.

## December 8 supplemental workbook verification

Dora used ChatGPT/Codex to audit her Word section against versioned inputs,
update the dataset issue, assemble the existing runner and loader for an earlier
six-experiment candidate run, and apply Josh's unchanged independent checker.
The [historical verification record](docs/workbook-verification-2026-12-08.md)
preserves source versions, numerical artifacts and limitations. The proposed
smoke-test handoff is superseded by the integration test merged through #44.
Dora also used Codex to reconcile this evidence-only PR after #34/#44 merged,
retain newer implementation disclosures and remove the obsolete test snippet.
This is AI-assisted contributor verification, not independent human approval.

## Model and verification report draft

Josh used GPT-6.2 Sol and GPT-6.2 Astra in OpenAI Codex to draft the mathematical model and verification
sections from [PR #35](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/35)
and [PR #36](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/pull/36).
Codex checked the notation against the working scope and formulation, ran
Izzy's optimizer and greedy benchmark on synthetic examples, and used an
independent checker to recompute feasibility and costs from the inputs.
The [baseline comparison](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/18#issuecomment-7363253520)
and [expanded checker evidence](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7363931384)
support the report tables. Automated PR reviews acting for Josh were AI-assisted.

Codex checked the ten small-case outputs and audited the four published files from Izzy’s integrated run. It compared the workbook and configuration hashes, applied the independent checker to each scenario, and reconciled all three CSV tables with the raw results. [Final verification record](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19#issuecomment-7536652506)

Codex expanded the report’s mathematical formulation using the merged solver and workbook definitions. The review checked the base model dimensions, company capacities, and J01 and J03 coefficients against the base inputs. The J03 overtime comparison is an illustration with other assignments held fixed.

Josh used Codex to incorporate his report section into the Word draft and format
the equations for editing in Word.

## Track A submission instructions

Codex helped Joshua reconcile the Track A team instructions with the syllabus and final-deliverables list.

## Final AI-use statement

Before submission, combine these notes into a brief practical statement describing the AI tools used, their contributions, and how important outputs were reviewed and verified.

Each team member is responsible for confirming the accuracy of their own disclosure. Do not invent another member's usage. A complete prompt transcript is not required by the instructor.
