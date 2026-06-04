from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    project_root: Path
    data_csv: Path
    sqlite_db: Path
    docs_dir: Path

    @classmethod
    def discover(cls) -> "ProjectPaths":
        project_root = Path(__file__).resolve().parents[1]
        return cls(
            project_root=project_root,
            data_csv=project_root.parent / "hotel_bookings.csv",
            sqlite_db=project_root / "hotel_bookings.sqlite",
            docs_dir=project_root / "docs",
        )


DEFAULT_TABLE_NAME = "hotel_bookings"

