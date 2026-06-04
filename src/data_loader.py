from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from .config import DEFAULT_TABLE_NAME


def load_hotel_bookings(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    if "children" in df.columns:
        df["children"] = df["children"].fillna(0)
    return df


def build_sqlite_database(
    csv_path: Path,
    sqlite_path: Path,
    table_name: str = DEFAULT_TABLE_NAME,
) -> Path:
    df = load_hotel_bookings(csv_path)
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(sqlite_path) as conn:
        df.to_sql(table_name, conn, if_exists="replace", index=False)
    return sqlite_path


def ensure_sqlite_database(
    csv_path: Path,
    sqlite_path: Path,
    table_name: str = DEFAULT_TABLE_NAME,
) -> Path:
    if not sqlite_path.exists() or sqlite_path.stat().st_mtime < csv_path.stat().st_mtime:
        return build_sqlite_database(csv_path, sqlite_path, table_name)
    return sqlite_path

