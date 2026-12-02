Transactions can now be in other currencies.

- A CSV may have a sixth column named `currency` holding a code such as USD, EUR or JPY. A file without that column, or a row with an empty cell, is in USD. Codes are not case sensitive.
- `parse_csv` keeps each row's `amount_cents` in the row's own currency and adds a `currency` key holding the upper-case code.
- Add `"rates"` to `DEFAULTS` in budgetkit/config.py, mapping each code to its value in USD: `{"USD": 1.0, "EUR": 1.08, "JPY": 0.0067}`.
- Every amount the library reports must be in USD cents: `report.totals`, `report.by_category`, `report.monthly_totals` and every amount the CLI prints, including the remaining budget.
- Convert each row to USD cents on its own before adding rows together. Round half to even on the exact product of the amount and the rate.
- Always read the rates from `DEFAULTS["rates"]` at the moment of the call, so a change to `DEFAULTS` takes effect right away.
- A currency missing from the rates raises `ValueError`, and the message names the currency.
