#!/bin/bash
set -e

export PGPASSWORD="replicator_pass"

if [ ! -s "$PGDATA/PG_VERSION" ]; then
    echo "[db-2] Waiting for smartclinic-db-1 to be ready for basebackup..."
    until pg_isready -h smartclinic-db-1 -p 5432 -U "$POSTGRES_USER" >/dev/null 2>&1; do
        sleep 2
    done
    sleep 3
    echo "[db-2] Running pg_basebackup from smartclinic-db-1..."
    rm -rf "$PGDATA"/*
    pg_basebackup -h smartclinic-db-1 -p 5432 -U replicator -D "$PGDATA" -Fp -Xs -P -R
    chown -R postgres:postgres "$PGDATA"
    chmod 0700 "$PGDATA"
fi

# Background failover watchdog: promote db-2 if db-1 is down for 2 consecutive checks (4s)
(
    export PGPASSWORD="$POSTGRES_PASSWORD"
    fails=0
    while true; do
        sleep 2
        if pg_isready -h smartclinic-db-1 -p 5432 -U "$POSTGRES_USER" >/dev/null 2>&1; then
            fails=0
        else
            fails=$((fails + 1))
            if [ "$fails" -ge 2 ]; then
                IN_REC=$(psql -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -tAc "SELECT pg_is_in_recovery();" 2>/dev/null || echo "")
                if [ "$IN_REC" = "t" ]; then
                    echo "[db-2] Primary db-1 is DOWN! Promoting db-2 to Read-Write Primary..."
                    psql -h 127.0.0.1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT pg_promote();" >/dev/null 2>&1 || true
                fi
            fi
        fi
    done
) &

exec docker-entrypoint.sh postgres -c hot_standby=on -c listen_addresses='*'
