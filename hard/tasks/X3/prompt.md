`parse_csv` in budgetkit/parse.py breaks on real bank exports. Make it accept all of these:

1. A UTF-8 byte order mark at the start of the text.
2. Windows line endings.
3. Header names in any order and any letter case, with spaces around them. Ignore columns it doesn't know.
4. Quoted fields, including commas and doubled quotes (`""`) inside the quotes.
5. Spaces around unquoted values.
6. An `amount` column in dollars, like `12.34` or `-0.5`, in place of `amount_cents`. Convert dollars to cents exactly, rounding half to even past the second decimal place.
7. Blank lines anywhere.

Each returned row keeps the same keys and types as now: `id`, `ts`, `desc` and `category` as strings, and `amount_cents` as an int.
