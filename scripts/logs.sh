#!/bin/bash

# View Airflow logs
echo "Fetching Airflow logs..."
cd "$(dirname "$0")/.."
docker-compose -f docker/docker-compose.yml logs -f airflow-webserver
