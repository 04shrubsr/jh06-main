#!/bin/bash

# ===============================
# Setup script for Energy Dashboard
# ===============================

set -e  # Exit immediately if a command exits with a non-zero status

# Start Docker in detached mode
echo "Starting Docker containers..."
docker compose up --build -d

# Wait for Postgres to be ready
echo "Waiting for Postgres to be ready..."

until docker compose exec db pg_isready -U postgres > /dev/null 2>&1; do
  echo "Postgres is not ready yet... retrying in 2s"
  sleep 2
done
echo "Postgres is ready!"
echo "Populating tables with meter and building data..."
docker compose exec backend python -m app.database.populate
echo "Reading in .csv data"
docker compose exec backend python -m app.database.read

# Done
echo "✅ Setup complete! Backend and frontend should now be running."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
sleep 15