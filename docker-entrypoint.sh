#!/bin/bash
set -e

export DATABASE_URL=${DATABASE_URL:-postgresql+asyncpg://postgres:postgres@127.0.0.1:5432/aftersale_db}
export SYNC_DATABASE_URL=${SYNC_DATABASE_URL:-postgresql://postgres:postgres@127.0.0.1:5432/aftersale_db}
export JWT_SECRET_KEY=${JWT_SECRET_KEY:-your-super-secret-key-change-in-production-please-use-at-least-32-chars}
export JWT_ALGORITHM=${JWT_ALGORITHM:-HS256}
export JWT_ACCESS_TOKEN_EXPIRE_MINUTES=${JWT_ACCESS_TOKEN_EXPIRE_MINUTES:-60}

PG_MAJOR=$(ls /etc/postgresql | sort -V | tail -1)
pg_ctlcluster "$PG_MAJOR" main start

until pg_isready -h 127.0.0.1 -p 5432 -U postgres >/dev/null 2>&1; do
    sleep 1
done

runuser -u postgres -- psql -v ON_ERROR_STOP=1 -c "ALTER USER postgres WITH PASSWORD 'postgres';"

DB_EXISTS=$(runuser -u postgres -- psql -tAc "SELECT 1 FROM pg_database WHERE datname = 'aftersale_db'" | grep -q 1 && echo "yes" || echo "no")
if [ "$DB_EXISTS" = "no" ]; then
    runuser -u postgres -- createdb aftersale_db
fi

alembic upgrade head

python -m scripts.seed

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
