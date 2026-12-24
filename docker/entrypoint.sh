#!/bin/sh

set -eu

echo "Waiting for PostgreSQL..."

until python -c '
import os
from sqlalchemy import create_engine, text

engine = create_engine(os.environ["DATABASE_URL"])
with engine.connect() as connection:
    connection.execute(text("SELECT 1"))
engine.dispose()
' 2>/dev/null
do
    echo "PostgreSQL is not ready. Retrying in 2 seconds..."
    sleep 2
done

echo "PostgreSQL is ready."

echo "Applying database migrations..."
flask --app 'app:create_app()' db upgrade

echo "Seeding movie catalogue..."
flask --app 'app:create_app()' seed-db

echo "Starting ReelRadar..."
exec "$@"
