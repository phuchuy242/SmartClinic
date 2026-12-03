#!/bin/sh
set -e

echo "Running migrations for $SERVER_NAME..."
python manage.py makemigrations users clinics appointments --noinput
python manage.py migrate --noinput

# Only server 1 seeds initial data to avoid race conditions
if [ "$RUN_SEED" = "true" ]; then
    python manage.py seed_data
fi

exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3 --access-logfile - --error-logfile -
