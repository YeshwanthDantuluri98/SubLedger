#!/bin/sh

set -e

echo "Waiting for PostgreSQL..."

python - <<'PY'
import os
import time

import psycopg


host = os.getenv("POSTGRES_HOST", "db")
port = os.getenv("POSTGRES_PORT", "5432")
database = os.getenv("POSTGRES_DB", "subledger")
user = os.getenv("POSTGRES_USER", "subledger")
password = os.getenv("POSTGRES_PASSWORD", "subledger")


for attempt in range(30):
    try:
        connection = psycopg.connect(
            host=host,
            port=port,
            dbname=database,
            user=user,
            password=password,
        )

        connection.close()

        print("PostgreSQL is ready.")
        break

    except Exception as exc:
        print(
            f"Database not ready "
            f"({attempt + 1}/30): {exc}"
        )

        time.sleep(2)

else:
    raise SystemExit(
        "Could not connect to PostgreSQL."
    )
PY

echo "Running database migrations..."

python manage.py migrate --noinput

echo "Starting Django..."

exec "$@"