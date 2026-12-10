# Base case inputs

The [normal-availability workbook](rental_maintenance_data_40_jobs.xlsx) contains
42 job records: J01-J40 are 40 base repairs across 20 houses; J41/J42 are reserved
for additional urgent work. Select `BaseJob = 1` and matching quotes for normal
and outage comparisons. All three companies have normal capacity in this file.

See the [data documentation](../README.md) for provenance, Priority, overtime,
deferral rules and verification status, and the [loader contract](../workbook-inputs.md)
for accepted headers and validation. Preserve this workbook; apply scenario
changes through the existing configuration and runner.
