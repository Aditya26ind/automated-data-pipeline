#!/bin/bash

# Initialize Airflow database
echo "Initializing Airflow database..."
docker-compose -f docker/docker-compose.yml exec airflow-webserver airflow db init

# Create Airflow admin user
echo "Creating Airflow admin user..."
docker-compose -f docker/docker-compose.yml exec airflow-webserver airflow users create \
    --username admin \
    --password admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com

echo "Airflow initialization complete!"
echo "Web UI: http://localhost:8080"
echo "Username: admin"
echo "Password: admin"
