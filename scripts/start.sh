#!/bin/bash

# Start Docker containers
echo "Starting ETL pipeline containers..."
cd "$(dirname "$0")/.."
docker-compose -f docker/docker-compose.yml up -d

# Wait for services to be ready
echo "Waiting for services to be ready..."
sleep 10

# Run initialization script
bash scripts/init_airflow.sh

echo "All services are running!"
docker-compose -f docker/docker-compose.yml ps
