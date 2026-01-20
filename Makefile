.PHONY: help install build up down logs test deploy clean restart

help:
	@echo "ETL Pipeline - Available Commands"
	@echo "=================================="
	@echo "make install   - Install dependencies"
	@echo "make build     - Build Docker images"
	@echo "make up        - Start all services"
	@echo "make down      - Stop all services"
	@echo "make restart   - Restart services"
	@echo "make logs      - View service logs"
	@echo "make test      - Run tests"
	@echo "make deploy    - Deploy Spark jobs to S3"
	@echo "make clean     - Clean up Docker resources"
	@echo "make shell     - Open bash shell in webserver"
	@echo "make airflow-init - Initialize Airflow"

install:
	pip install -r requirements.txt

build:
	docker-compose -f docker/docker-compose.yml build

up:
	bash scripts/start.sh

down:
	bash scripts/stop.sh

restart:
	docker-compose -f docker/docker-compose.yml restart

logs:
	bash scripts/logs.sh

webserver-logs:
	docker-compose -f docker/docker-compose.yml logs -f airflow-webserver

scheduler-logs:
	docker-compose -f docker/docker-compose.yml logs -f airflow-scheduler

worker-logs:
	docker-compose -f docker/docker-compose.yml logs -f airflow-worker

test-local-spark:
	python scripts/test_local_spark.py

test-s3:
	docker-compose -f docker/docker-compose.yml exec airflow-webserver python /scripts/test_s3_operations.py

test-emr:
	docker-compose -f docker/docker-compose.yml exec airflow-webserver python /scripts/test_emr_operations.py

deploy:
	bash scripts/deploy_spark_jobs.sh

clean:
	docker-compose -f docker/docker-compose.yml down -v
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

shell:
	docker-compose -f docker/docker-compose.yml exec airflow-webserver bash

airflow-init:
	bash scripts/init_airflow.sh

ps:
	docker-compose -f docker/docker-compose.yml ps

ps-a:
	docker ps -a

status:
	@echo "=== Docker Containers ==="
	docker-compose -f docker/docker-compose.yml ps
	@echo ""
	@echo "=== Airflow Status ==="
	@echo "URL: http://localhost:8080"
	@echo "User: admin"
	@echo "Pass: admin"
