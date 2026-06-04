# Code Examples

## SQL: Cancellation Rate by Hotel

```sql
SELECT
    hotel,
    COUNT(*) AS booking_count,
    AVG(CASE WHEN is_canceled = 1 THEN 1.0 ELSE 0 END) AS cancellation_rate
FROM hotel_bookings
GROUP BY hotel
ORDER BY cancellation_rate DESC;
```

## SQL: Cancellation Rate by Month

```sql
SELECT
    arrival_date_month,
    COUNT(*) AS booking_count,
    AVG(CASE WHEN is_canceled = 1 THEN 1.0 ELSE 0 END) AS cancellation_rate
FROM hotel_bookings
GROUP BY arrival_date_month
ORDER BY cancellation_rate DESC;
```

## Python: Cancellation Rate by Group

```python
import pandas as pd

def analysis(df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        df.groupby("hotel", dropna=False)
        .agg(
            booking_count=("is_canceled", "size"),
            cancellation_rate=("is_canceled", "mean"),
        )
        .reset_index()
        .sort_values("cancellation_rate", ascending=False)
    )
    return grouped
```

## Python: Average ADR by Hotel

```python
import pandas as pd

def analysis(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("hotel", dropna=False)
        .agg(booking_count=("hotel", "size"), avg_adr=("adr", "mean"))
        .reset_index()
        .sort_values("avg_adr", ascending=False)
    )
```

