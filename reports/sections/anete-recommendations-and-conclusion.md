## Recommendations and Limitations

The preferred weekly planning baseline is the optimized solution, even if its advantage over the greedy benchmark is small. Both methods have the same completion data: 29 of 40 repairs, 11 deferred, and no overtime usage. The optimized plan objective is $10,792. This is $2 lower than the greedy plan - $10,794. Managers should use the optimization as a consistent way to compare assignments and capacity scenarios, rather than as evidence of substantial savings in this dataset. ([Final experiment results](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/23))



The most important planning concern is the contractor availability. When Contractor C is unavailable, the optimized plan is able to complete 25 of 40 repairs, use 15 overtime hours, and has an objective of $11,475. When compared with the optimized baseline, that is four completed repairs less and a $683 higher objective. The difference includes $91 more in cash expenses and $592 more in assumed deferral penalties. Managers should consider backup capacity or alternate qualified contractors when a major contractor is unavailable, and make sure which optional repairs can safely be deferred. These optimization results show the effect of this project’s assumptions but they do not create a universal staffing level. ([Scenario results and verification](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19))



The additional-urgent-repairs scenario plan completes 31 of 42 repairs, including the two added urgent repairs, and no overtime. Its objective of $11,334 is $542 higher than the optimized baseline. This scenario shows how the modeled system accommodates these two additional urgent repairs under normal contractor availability. Managers should keep monitoring capacity as demand changes.



Penalty sensitivity shows that the assumed cost of postponing optional work affects the plan. With deferral penalties reduced by 25%, 25 repairs are completed and 15 deferred. With penalties increased by 25%, 33 are completed and 7 deferred. Managers should set penalties to reflect the actual service, tenant, and property consequences of delaying repairs. Because these penalties are modeled values rather than contractor payments, the report should distinguish them from cash expenses for repairs and overtime.

The analysis has numerous limitations. First, it uses synthetic data for one week, 40 base repairs across 20 houses, and 3 contractor companies. Contractor eligibility, quotes, available hours, overtime limits, and deferral penalties are assumptions for this case. Secondly, the model assigns weekly work but doesn't schedule appointments, travel routes, individual contractor calendars, or emergency dispatch. The results illustrate tradeoffs under the stated inputs. However, they don't predict actual savings or show that the same assignments would be best in another week. GitHub's final verification record covers four published result files across six scenarios. Independent feasibility and cost checks passed for all six, with 242 job outcomes, 18 utilization records, and six summary rows reconciled. The final workbook comparison passed, although issue #19 remains administratively open. Clean submission-package reproduction and final report acceptance remain tracked in [issue #30](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/30). ([Verification status](https://github.com/JoshuaKosakowsky/rental-maintenance-optimization/issues/19))

## Conclusion

For the modeled week, the optimizer and greedy benchmark produce the same completed and deferred work, with only a $2 difference in the objective. Management insights bring out problems around contractor availability, urgent demand, and deferral-penalty assumptions. If the inputs for the optimized plan are correct and current, it can really help with weekly decision-making. Nevertheless, managers should confirm all those inputs and apply operational judgment before using the assignments.
