#!/bin/bash
set -e

export PGPASSWORD="$POSTGRES_PASSWORD"

# Check if db-2 is alive and currently acting as Primary (not in recovery)
DB2_IS_RECOVERY=$(psql -h smartclinic-db-2 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "SELECT pg_is_in_recovery();" 2>/dev/null || echo "unreachable")

if [ "$DB2_IS_RECOVERY" = "f" ] && [ -s "$PGDATA/PG_VERSION" ]; then
    echo "[db-1] Detected db-2 is currently Primary! Syncing latest data from db-2 before opening port 5432..."
    # Start local postgres temporarily on port 5433 so HAProxy does not route traffic here yet
    su-exec postgres pg_ctl -D "$PGDATA" -o "-p 5433" -w start
    pg_dump -h smartclinic-db-2 -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists | psql -p 5433 -U "$POSTGRES_USER" -d "$POSTGRES_DB"
    su-exec postgres pg_ctl -D "$PGDATA" -m fast -w stop
    echo "[db-1] Resync from db-2 completed! Starting db-1 as Primary on port 5432."
fi

exec docker-entrypoint.sh postgres -c wal_level=replica -c max_wal_senders=5 -c wal_keep_size=64MB -c listen_addresses='*'
