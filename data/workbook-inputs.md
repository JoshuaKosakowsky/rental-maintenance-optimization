# Workbook input contract

This is the proposed Python input contract for team review in
[#13](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/13).
It accepts Dora's draft XLSX layout. Each worksheet has column headers in row 1
and one record per row. Column order and row count can change.

| Worksheet | Required columns | Optional columns |
| --- | --- | --- |
| `Jobs` | `Job` is a unique text ID. `Hours` is positive labor hours per job, shared across eligible companies. | `House` and `Description` are text. `Priority` is a nonnegative whole number. `CanDefer` and `BaseJob` accept 0, 1, or Excel booleans. `DeferralPenalty` is nonnegative dollars per deferred job. |
| `Contractors` | `Contractor` is a unique text ID. `RegularHours` is nonnegative labor hours per week. | `MaxOvertime` is nonnegative labor hours per week. `OvertimeSurcharge` is nonnegative additional dollars per overtime hour. |
| `Quotes` | `Job` and `Contractor` refer to existing IDs and together identify a unique eligible assignment. `Cost` is nonnegative dollars per completed job. | |

The loader trims surrounding spaces on text fields and matches IDs
case-sensitively. Required values must be populated, and numeric fields must
contain finite Excel numbers. Formulas and Excel errors in recognized fields
are rejected. The loader skips rows with no values in recognized fields,
extra columns, and additional worksheets such as `Notes`. Optional blanks or
absent optional columns are returned as `None`.

A quote with zero cost represents an eligible pair. An absent quote means the
pair is ineligible. Jobs without quotes stay in the dataset for the model or
reviewer to assess. Zero contractor capacity is valid.

`load_workbook_data(path)` accepts the workbook selected by the local operator.
Relative paths start at the current working directory. Absolute paths can point
to a workbook in a separate shared folder. The CLI opens that file with the
operator's filesystem permissions and reads its worksheets. For Izzy’s local
scenario runner, the operator selects the TOML configuration that names the
workbook. The loader receives the path prepared by that caller. A runner that takes
input from another user or service must determine which files that user is
allowed to read before passing a path to the loader.

`load_workbook_data(path)` returns read-only mappings keyed by job and
contractor IDs, plus `quotes_by_job` keyed by job ID and then contractor ID.
The loader reads one workbook at a time and indexes only pairs with quotes.
The model or runner can select a workload explicitly using the preserved
`BaseJob` flags and apply the team's eventual overtime and deferral rules.

Append new rows under the same headers, with unique IDs and matching quote
references. Dataset size and scenario filenames are supplied by the workbook
and the caller. The pinned Gurobi installation has a separate
[solver size limit](../docs/reproducibility.md#solver-access).
