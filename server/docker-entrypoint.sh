#!/bin/sh
set -e

echo "Applying Django migrations..."

python manage.py migrate --noinput

echo "Preparing car database..."

python manage.py shell -c "from djangoapp.models import CarMake; from djangoapp.populate import initiate; initiate() if not CarMake.objects.exists() else None"

echo "Preparing static files..."

python manage.py collectstatic --noinput

echo "Starting Django application..."

exec "$@"
