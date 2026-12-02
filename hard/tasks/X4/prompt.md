Budgets are monthly, and unused budget rolls over for one month.

Add `budget_report(rows, budgets, month)` to budgetkit/budget.py. `budgets` maps a category to its monthly limit in cents, and `month` is a string like `"2026-03"`. Return a dict with one entry for every category in `budgets`, each a dict with these keys:

- `spent`: what the category spent in that month.
- `limit`: the monthly budget plus the rollover. The rollover is whatever the category left unspent in the month just before, and it is never negative. Only that one month rolls over, so January takes its rollover from the December before it.
- `remaining`: what is left of `limit`, never below 0.
- `over`: how far spending went past `limit`, never below 0.

A transaction belongs to the month of the local date written in its timestamp, so `2026-03-31T23:30:00-06:00` is in March.

Also add a `--month YYYY-MM` option to the CLI. With it, `cli.main([file, "--month", "2026-03"], out, budgets)` prints one line per budgeted category in alphabetical order, like `food: spent $45.99 of $60.00, remaining $14.01` or `food: spent $70.00 of $60.00, over by $10.00`, and then `TOTAL spent $X` for that month across every category, budgeted or not. Without `--month`, the CLI works as before.
