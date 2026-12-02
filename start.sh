#!/bin/sh
set -e
mkdir -p /data/uploads
# First start only: fill the dashboard with demo history. It refuses if runs already exist, so "|| true".
(sleep 20; cd /app/backend && python -m scripts.seed_demo_history || true) &
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
