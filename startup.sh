#!/bin/bash
# Azure Web App startup script
python manage.py migrate --no-input
python manage.py collectstatic --no-input
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 120
