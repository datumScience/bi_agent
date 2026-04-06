import json
from pathlib import Path

import duckdb
import pandas as pd

DATA_DIR = Path(__file__).parent.parent / "data"


def _connection() -> duckdb.DuckDBPyConnection:
    """Return a DuckDB connection with all CSVs registered as views."""
    conn = duckdb.connect()
    for csv_path in DATA_DIR.glob("*.csv"):
        conn.execute(
            f"CREATE VIEW IF NOT EXISTS {csv_path.stem} AS "
            f"SELECT * FROM read_csv_auto('{csv_path}')"
        )
    return conn


def list_datasets() -> str:
    names = [p.stem for p in DATA_DIR.glob("*.csv")]
    if not names:
        return "No CSV datasets found in the data/ directory."
    return json.dumps({"datasets": names})


def get_schema(dataset_name: str) -> str:
    path = DATA_DIR / f"{dataset_name}.csv"
    if not path.exists():
        return json.dumps({"error": f"Dataset '{dataset_name}' not found."})

    conn = _connection()
    columns = conn.execute(
        f"DESCRIBE SELECT * FROM {dataset_name}"
    ).fetchall()
    sample = conn.execute(
        f"SELECT * FROM {dataset_name} LIMIT 5"
    ).fetchdf()

    return json.dumps(
        {
            "columns": [{"name": r[0], "type": r[1]} for r in columns],
            "row_count": conn.execute(
                f"SELECT COUNT(*) FROM {dataset_name}"
            ).fetchone()[0],
            "sample_rows": sample.to_dict(orient="records"),
        },
        default=str,
    )


def run_query(sql: str) -> str:
    try:
        conn = _connection()
        df = conn.execute(sql).fetchdf()
        # Cap at 200 rows to avoid overflowing the context window
        if len(df) > 200:
            df = df.head(200)
        return json.dumps(
            {"rows": df.to_dict(orient="records"), "row_count": len(df)},
            default=str,
        )
    except Exception as exc:
        return json.dumps({"error": str(exc)})


def compute_stats(dataset_name: str) -> str:
    path = DATA_DIR / f"{dataset_name}.csv"
    if not path.exists():
        return json.dumps({"error": f"Dataset '{dataset_name}' not found."})

    conn = _connection()
    df = conn.execute(f"SELECT * FROM {dataset_name}").fetchdf()
    stats = df.describe(include="all").round(2).to_dict()
    return json.dumps({"statistics": stats}, default=str)
