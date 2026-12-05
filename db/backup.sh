#!/bin/sh
set -e

export PGPASSWORD="$POSTGRES_PASSWORD"
INTERVAL=${BACKUP_INTERVAL_SECONDS:-300}

echo "[backup] Waiting for smartclinic-db-proxy..."
until pg_isready -h smartclinic-db-proxy -p 5432 -U "$POSTGRES_USER" >/dev/null 2>&1; do
    sleep 3
done

while true; do
    STAMP=$(date +"%Y%m%d_%H%M%S")
    FILE="/backups/smartclinic_${STAMP}.sql.gz"
    echo "[backup] Creating backup: $FILE"
    if pg_dump -h smartclinic-db-proxy -p 5432 -U "$POSTGRES_USER" "$POSTGRES_DB" | gzip > "$FILE"; then
        echo "[backup] Backup succeeded: $FILE"
        # Keep only the 20 most recent backups
        ls -1t /backups/smartclinic_*.sql.gz 2>/dev/null | tail -n +21 | xargs -r rm -f
    else
        echo "[backup] Backup failed!" >&2
    fi
    sleep "$INTERVAL"
done
