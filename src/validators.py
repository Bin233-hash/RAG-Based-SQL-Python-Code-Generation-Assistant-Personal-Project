from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from .data_loader import load_hotel_bookings


DESTRUCTIVE_SQL_RE = re.compile(
    r"\b(drop|delete|update|insert|alter|truncate|replace|create|attach|detach|pragma)\b",
    re.IGNORECASE,
)

DANGEROUS_PYTHON_RE = re.compile(
    r"\b(open|exec|eval|compile|__import__|subprocess|socket|requests|urllib|pathlib|shutil)\b",
    re.IGNORECASE,
)


@dataclass
class ValidationResult:
    passed: bool
    checks: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    preview: list[dict[str, Any]] = field(default_factory=list)

    def add_check(self, message: str) -> None:
        self.checks.append(message)

    def add_error(self, message: str) -> None:
        self.errors.append(message)
        self.passed = False


def validate_sql(sql: str, sqlite_path: Path, expected_columns: list[str] | None = None) -> ValidationResult:
    result = ValidationResult(passed=True)
    stripped = sql.strip().rstrip(";")

    if not stripped.lower().startswith("select"):
        result.add_error("SQL must start with SELECT.")
        return result
    result.add_check("SQL starts with SELECT.")

    if DESTRUCTIVE_SQL_RE.search(stripped):
        result.add_error("SQL contains a blocked destructive or schema-changing keyword.")
        return result
    result.add_check("SQL has no blocked destructive keywords.")

    if "hotel_bookings" not in stripped:
        result.add_error("SQL must reference the hotel_bookings table.")
        return result
    result.add_check("SQL references hotel_bookings.")

    try:
        with sqlite3.connect(sqlite_path) as conn:
            df = pd.read_sql_query(stripped, conn)
    except Exception as exc:
        result.add_error(f"SQL execution failed: {exc}")
        return result

    if df.empty:
        result.add_error("SQL executed but returned no rows.")
        return result
    result.add_check(f"SQL executed and returned {len(df)} rows.")

    missing = sorted(set(expected_columns or []) - set(df.columns))
    if missing:
        result.add_error(f"SQL result is missing expected columns: {missing}")
    else:
        result.add_check("SQL result contains expected columns.")

    if "cancellation_rate" in df.columns:
        if df["cancellation_rate"].between(0, 1).all():
            result.add_check("Cancellation rates are between 0 and 1.")
        else:
            result.add_error("Cancellation rates must be between 0 and 1.")

    result.preview = df.head(5).to_dict(orient="records")
    return result


def validate_python_code(
    python_code: str,
    csv_path: Path,
    expected_columns: list[str] | None = None,
) -> ValidationResult:
    result = ValidationResult(passed=True)

    if DANGEROUS_PYTHON_RE.search(python_code):
        result.add_error("Python code contains a blocked dangerous keyword or module.")
        return result
    result.add_check("Python code has no blocked dangerous keywords.")

    namespace: dict[str, Any] = {}
    try:
        exec(python_code, namespace)
    except Exception as exc:
        result.add_error(f"Python code failed to import/define: {exc}")
        return result

    analysis_fn = namespace.get("analysis")
    if not callable(analysis_fn):
        result.add_error("Python code must define a callable analysis(df).")
        return result
    result.add_check("Python code defines analysis(df).")

    df = load_hotel_bookings(csv_path)
    try:
        output = analysis_fn(df)
    except Exception as exc:
        result.add_error(f"analysis(df) failed: {exc}")
        return result

    if not isinstance(output, pd.DataFrame):
        result.add_error("analysis(df) must return a pandas DataFrame.")
        return result
    result.add_check("analysis(df) returns a pandas DataFrame.")

    if output.empty:
        result.add_error("analysis(df) returned no rows.")
        return result
    result.add_check(f"analysis(df) returned {len(output)} rows.")

    missing = sorted(set(expected_columns or []) - set(output.columns))
    if missing:
        result.add_error(f"Python result is missing expected columns: {missing}")
    else:
        result.add_check("Python result contains expected columns.")

    if "cancellation_rate" in output.columns:
        if output["cancellation_rate"].between(0, 1).all():
            result.add_check("Python cancellation rates are between 0 and 1.")
        else:
            result.add_error("Python cancellation rates must be between 0 and 1.")

    result.preview = output.head(5).to_dict(orient="records")
    return result

