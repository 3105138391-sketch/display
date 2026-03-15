from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "game_design_db.sqlite"
EXPORT_DIR = BASE_DIR / "database" / "table_exports"

TABLES = [
    "games",
    "reviews",
    "game_mechanics",
    "culture_elements",
    "monetization",
    "ugc_features",
]


def main() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    summary = {"database_path": str(DB_PATH), "tables": {}}

    with sqlite3.connect(DB_PATH) as conn:
        for table in TABLES:
            frame = pd.read_sql_query(f"SELECT * FROM {table}", conn)
            frame.to_csv(EXPORT_DIR / f"{table}.csv", index=False, encoding="utf-8-sig")
            summary["tables"][table] = {
                "row_count": int(len(frame)),
                "columns": frame.columns.tolist(),
                "sample_preview": frame.head(3).fillna("").to_dict(orient="records"),
            }

    (BASE_DIR / "database" / "database_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
