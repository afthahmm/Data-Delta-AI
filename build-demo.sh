#!/bin/sh
set -eu
(cd frontend && npm ci && npm run build)
cd backend
python -m pip install -r requirements-ai.txt
python manage.py collectstatic --noinput
