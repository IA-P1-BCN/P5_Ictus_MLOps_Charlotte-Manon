#!/bin/sh
# One Postgres instance, two databases (docs/DECISIONS.md §10): POSTGRES_DB is the app database,
# this creates the one MLflow uses. Runs only the first time the data volume is empty.
set -e
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" -c 'CREATE DATABASE mlflow'
