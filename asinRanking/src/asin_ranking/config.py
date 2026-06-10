from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


DEFAULT_DB_FILENAME = "asin_ranking.sqlite3"


@dataclass(frozen=True)
class AppPaths:
    root: Path
    data_dir: Path
    exports_dir: Path
    db_path: Path


def resolve_app_paths(root: str | Path | None = None, db_path: str | Path | None = None) -> AppPaths:
    configured_root = root or os.environ.get("ASIN_RANKING_HOME")
    root_path = Path(configured_root).resolve() if configured_root else Path.cwd().resolve()
    data_dir = root_path / "data"
    exports_dir = root_path / "exports"
    resolved_db_path = Path(db_path).resolve() if db_path else data_dir / DEFAULT_DB_FILENAME
    return AppPaths(
        root=root_path,
        data_dir=data_dir,
        exports_dir=exports_dir,
        db_path=resolved_db_path,
    )


def ensure_app_dirs(paths: AppPaths) -> None:
    paths.data_dir.mkdir(parents=True, exist_ok=True)
    paths.exports_dir.mkdir(parents=True, exist_ok=True)
    paths.db_path.parent.mkdir(parents=True, exist_ok=True)
