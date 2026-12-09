# Reusable Python code

Put reusable functions in this importable package. After installing the project,
scripts and notebooks can import them with `from rental_maintenance... import ...`.
Keep entry points thin and put business logic here so it can be tested and reused.

`data.py` loads and validates XLSX inputs using the
[workbook input contract](../../data/workbook-inputs.md). The runner uses the optimizer in
[`model.py`](model.py) and the greedy benchmark in [`baseline.py`](baseline.py).
[`verify.py`](verify.py) checks their returned assignments and costs against
independent scenario inputs. See the
[runnable examples](../../docs/verification.md#check-a-project-result).

Use `common/` for small helpers with multiple real callers, such as shared file
handling. Keep model-specific logic in its domain module. Independent solution
verification must not reuse the model's constraint-building logic as its oracle.
Importing the package must not solve a model, write files, or contact a service.
