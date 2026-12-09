# Scenario inputs

Preserve the base workbook and apply explicit changes through
[configs/scenarios.toml](../../configs/scenarios.toml).

1. **Contractor C unavailable:** use the same 40 base jobs, set C's regular hours
   and overtime limit to zero, and retain its quotes. The supplied
   [outage workbook](rental_maintenance_contractor_C_unavailable.xlsx) records
   this change; the configured runner obtains the same inputs by transforming
   the [normal workbook](../base/rental_maintenance_data_40_jobs.xlsx).
2. **Two additional urgent repairs:** use J01-J42 under normal availability.
   J41 and J42 each require three hours and cannot be deferred. Do not combine
   these additions with the outage in this separate experiment.
3. **Penalty sensitivity:** use normal availability and J01-J40; multiply only
   optional-job penalties by 0.75 and 1.25 in separate runs.

The [data notes](../README.md) explain units, synthetic assumptions, eligibility
and capacity. Report solver status, cost components, overtime and deferred work.
Record infeasibility honestly; do not infer model infeasibility from greedy failure.
