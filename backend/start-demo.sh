#!/bin/sh
set -eu
cd "$(dirname "$0")"
export DJANGO_DEBUG=false SERVE_FRONTEND=true
export DJANGO_ALLOWED_HOSTS="${DJANGO_ALLOWED_HOSTS:-${RENDER_EXTERNAL_HOSTNAME:?Missing service hostname}}"
# Anonymous demo only. Signed state expires on restart without a stable host secret.
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_urlsafe(64))')}"
exec gunicorn datadelta_backend.wsgi:application --no-control-socket --bind "0.0.0.0:${PORT:-8000}" --timeout 90
