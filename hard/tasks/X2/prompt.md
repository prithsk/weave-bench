Some transactions are monthly subscriptions: their description ends with ` (monthly)`.

Add budgetkit/recur.py with `expand_recurring(rows, until)`. `until` is a month written as `"YYYY-MM"`, and it is inclusive.

- For each subscription row, add one copy for every later month up to and including `until`. Keep the original row.
- A copy has the same description, amount, category and time of day as the original, and the same UTC offset. Its id is the original id followed by `-YYYY-MM` for the copy's month, for example `7-2026-04`.
- A copy falls on the same day of the month as the original. When that month is shorter, use its last day. Always start from the original day: a row on January 31 gives copies on February 28 and March 31.
- Rows that are not subscriptions pass through unchanged, and so do subscription rows whose own month is after `until`.
- Return a new list sorted by timestamp. When two timestamps are equal, original rows come first in their input order, then copies. Don't change the input rows or the input list.
