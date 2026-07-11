from pathlib import Path

import duckdb


def create_connection():
    project_root = Path(__file__).resolve().parent.parent

    database_path = (
        project_root
        / "database"
        / "airbnb.duckdb"
    )

    database_path.parent.mkdir(
        exist_ok=True,
        parents=True,
    )

    return duckdb.connect(str(database_path))