# Business Rules

These rules should be used when generating SQL or Python analysis code.

## Cancellation Metrics

- Use `is_canceled = 1` for canceled bookings.
- Use `is_canceled = 0` for completed or active non-canceled bookings.
- Cancellation rate should be between `0` and `1`.
- Always include `COUNT(*) AS booking_count` when reporting grouped cancellation rates so small groups can be identified.

## Month Ordering

The source stores `arrival_date_month` as month names. SQL output may sort by month name for simplicity, but Python reporting should map month names to calendar order when plotting or presenting time trends.

## Missing Values

- Missing `agent` and `company` values should not be treated as zero unless explicitly needed.
- Rows with missing `children` can be filled as `0` for guest-count calculations.
- Rows with missing `country` should be grouped as `Unknown` if country-level analysis is requested.

## Validation Rules

Generated SQL must:

- Be a read-only `SELECT` query.
- Reference the `hotel_bookings` table.
- Avoid destructive keywords such as `DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, or `TRUNCATE`.
- Return at least one row for normal analytical questions.

Generated Python must:

- Define a callable `analysis(df)` function.
- Return a `pandas.DataFrame`.
- Avoid file-system writes and network calls.
- Use only columns that exist in the source dataset.

