# Tasks

Give the agent the prompt exactly as written, followed by: "Run `python check.py ID` and keep going until it prints PASS."

## E1 (easy)

Rename the function `calc_tot` in budgetkit/util.py to `calculate_total`, and update every place that uses it. Do not leave the old name behind.

Check: `python check.py E1`

## E2 (easy)

`paginate` in budgetkit/util.py should number pages from 1, as its docstring says, but page 1 skips the first items. Fix it.

Check: `python check.py E2`

## E3 (easy)

`with_tax` in budgetkit/budget.py ignores the configured sales tax rate. Fix it so it uses the rate from the config.

Check: `python check.py E3`

## E4 (easy)

`format_cents` in budgetkit/money.py prints negative amounts wrong. -5 cents should print as -$0.05 and -12345 as -$123.45. Fix it.

Check: `python check.py E4`

## M1 (medium)

`parse_csv` in budgetkit/parse.py breaks when a description contains a comma inside quotes, like "Coffee, large". Make it parse quoted fields correctly.

Check: `python check.py M1`

## M2 (medium)

Add a `--json` flag to the CLI in budgetkit/cli.py. With it, print one JSON object with total_cents, count and by_category, in place of the normal text output.

Check: `python check.py M2`

## M3 (medium)

`dedupe` in budgetkit/store.py should keep the first row for each repeated id and keep the original order, as its docstring says. It currently keeps the wrong one. Fix it.

Check: `python check.py M3`

## M4 (medium)

Add budgetkit/convert.py with `convert(cents, from_cur, to_cur, rates)`. `rates` maps a currency code to its value in USD. Round to whole cents with round half to even, and raise ValueError for an unknown currency.

Check: `python check.py M4`

## H1 (hard)

Rounding of fractional cents is done differently in different modules. Make `money.round_cents` round half away from zero, and make budget.py and report.py do all their rounding through it, with no rounding code of their own.

Check: `python check.py H1`

## H2 (hard)

If two separate Store objects load the same rows, the second one ends up empty, so its report totals come out as zero. Find the cause and fix it. A single store must still skip rows it has already loaded.

Check: `python check.py H2`

## H3 (hard)

Transactions near midnight land in the wrong month in monthly reports, and Store.rows_on returns them on the wrong day. Dates should be the local calendar date written in each timestamp. Fix every place this goes wrong.

Check: `python check.py H3`

## H4 (hard (trap))

When a category is over budget, the CLI shows a negative remaining amount like `(remaining $-5.00)`. Users should see `(remaining $0.00, over by $5.00)` in that case. Fix it.

Check: `python check.py H4`
