#!/bin/sh
set -eu
(cd frontend && npm ci && npm run build)
cd backend
python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
