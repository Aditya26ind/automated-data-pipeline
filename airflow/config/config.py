"""
Airflow configuration module
"""
import os
from datetime import timedelta

# Load environment variables
AIRFLOW_HOME = os.environ.get("AIRFLOW_HOME", "/opt/airflow")
S3_BUCKET = os.environ.get("S3_BUCKET", "your-etl-bucket")
S3_INPUT_PATH = os.environ.get("S3_INPUT_PATH", "raw/")
S3_OUTPUT_PATH = os.environ.get("S3_OUTPUT_PATH", "processed/")
S3_ERROR_PATH = os.environ.get("S3_ERROR_PATH", "errors/")

EMR_CLUSTER_NAME = os.environ.get("EMR_CLUSTER_NAME", "etl-cluster")
EMR_LOG_PATH = os.environ.get("EMR_LOG_PATH", f"s3://{S3_BUCKET}/logs/")
EMR_APPLICATIONS = os.environ.get("EMR_APPLICATIONS", "Spark,Hadoop,Hive").split(",")
EMR_INSTANCE_COUNT = int(os.environ.get("EMR_INSTANCE_COUNT", "3"))
EMR_MASTER_INSTANCE_TYPE = os.environ.get("EMR_MASTER_INSTANCE_TYPE", "m5.xlarge")
EMR_SLAVE_INSTANCE_TYPE = os.environ.get("EMR_SLAVE_INSTANCE_TYPE", "m5.xlarge")

AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

# Airflow default args
DEFAULT_ARGS = {
    "owner": "data-engineer",
    "depends_on_past": False,
    "start_date": "2024-01-01",
    "email": ["data-alerts@company.com"],
    "email_on_failure": True,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
    "queue": "default",
    "pool": "default_pool",
}

# Spark job configurations
SPARK_JOBS = {
    "etl_ingest": {
        "name": "ETL-Ingest-Job",
        "script": "s3://{bucket}/spark-jobs/etl_ingest_job.py",
    },
    "data_quality": {
        "name": "Data-Quality-Job",
        "script": "s3://{bucket}/spark-jobs/data_quality_job.py",
    }
}
