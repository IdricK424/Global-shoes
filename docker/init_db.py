"""
Initialises the database by running SQL scripts in order.
Called by docker-compose db-init service, or manually:
    python docker/init_db.py [--host HOST]
"""

import subprocess
import sys
from pathlib import Path

SQL_DIR = Path(__file__).parent.parent / "database"

SCRIPTS = [
    "schema.sql",
    "views.sql",
    "indexes.sql",
    "routines.sql",
    "procedures.sql",
    # "data.sql",
    # "data_full.sql",
]


def mysql_cmd(host: str) -> list[str]:
    return ["mysql", f"-h{host}", "-uuser", "-ppass", "boutique"]


def run(script: str, host: str) -> None:
    path = SQL_DIR / script
    print(f">>> {script}...", end=" ", flush=True)
    with path.open("rb") as f:
        result = subprocess.run(mysql_cmd(host), stdin=f, capture_output=True)
    if result.returncode != 0:
        print("FAILED")
        print(result.stderr.decode(), file=sys.stderr)
        sys.exit(1)
    print("ok")


if __name__ == "__main__":
    host = "db"  # docker-compose service name; use localhost when running locally
    if "--host" in sys.argv:
        host = sys.argv[sys.argv.index("--host") + 1]

    for script in SCRIPTS:
        run(script, host)
    print(">>> DB init done.")
