#!/bin/bash

# Stop and remove containers
echo "Stopping ETL pipeline containers..."
cd "$(dirname "$0")/.."
docker-compose -f docker/docker-compose.yml down

echo "Services stopped!"
