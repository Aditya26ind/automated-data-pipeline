# Automated ETL Pipeline: S3 Ingestion & EMR Processing

A production-ready ETL pipeline using Apache Airflow, AWS EMR, S3, and PySpark with modern architecture and best practices.

## Project Overview

This project implements an automated data pipeline that:
- Ingests raw data from AWS S3
- Processes data using Apache Spark on EMR clusters
- Performs data quality checks
- Stores processed data back to S3
- Orchestrates all tasks using Apache Airflow

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     AWS Environment                          │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐         ┌────────────────┐               │
│  │  S3 (Raw)   │────────>│  EMR Cluster   │               │
│  │   Data      │         │  (Spark Jobs)  │               │
│  └──────────────┘         └────────┬───────┘               │
│                                    │                       │
│                           ┌────────▼────────┐              │
│                           │ S3 (Processed)  │              │
│                           │     Data        │              │
│                           └─────────────────┘              │
│                                                               │
└─────────────────────────────────────────────────────────────┘
                              ▲
                              │
                              │ Orchestrates
                              │
                    ┌─────────────────────┐
                    │  Apache Airflow     │
                    │  (DAG Scheduler)    │
                    └─────────────────────┘
```

## Folder Structure

```
Project/
├── airflow/                          # Apache Airflow components
│   ├── dags/                         # DAG definitions
│   │   ├── __init__.py
│   │   └── etl_pipeline_dag.py       # Main ETL pipeline DAG
│   ├── config/                       # Airflow configuration
│   │   ├── __init__.py
│   │   └── config.py                 # Configuration settings
│   ├── plugins/                      # Custom Airflow plugins
│   │   └── __init__.py
│   ├── logs/                         # Airflow logs (runtime)
│   ├── airflow.db                    # SQLite database (runtime)
│   └── webserver_config.py           # Webserver configuration
│
├── pyspark/                          # PySpark jobs
│   ├── __init__.py
│   ├── spark_base.py                 # Base class for Spark jobs
│   └── jobs/                         # Spark job scripts
│       ├── __init__.py
│       ├── etl_ingest_job.py         # Data ingestion job
│       └── data_quality_job.py       # Quality check job
│
├── aws/                              # AWS utilities
│   ├── __init__.py
│   ├── s3/                           # S3 operations
│   │   ├── __init__.py
│   │   └── s3_manager.py             # S3 file management
│   └── emr/                          # EMR operations
│       ├── __init__.py
│       └── emr_manager.py            # EMR cluster management
│
├── docker/                           # Docker configuration
│   ├── Dockerfile                    # Airflow Docker image
│   └── docker-compose.yml            # Multi-container setup
│
├── scripts/                          # Utility scripts
│   ├── start.sh                      # Start all services
│   ├── stop.sh                       # Stop all services
│   ├── init_airflow.sh               # Initialize Airflow
│   ├── deploy_spark_jobs.sh          # Deploy to S3
│   └── logs.sh                       # View logs
│
├── config/                           # Project configuration
│   └── aws_config.json               # AWS settings
│
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variables template
├── .gitignore                        # Git ignore file
└── README.md                         # This file
```

## Technology Stack

- **Apache Airflow 2.8.1**: Workflow orchestration
- **Apache Spark 3.5.0**: Distributed data processing
- **AWS EMR 7.1.0**: Managed Spark clusters
- **AWS S3**: Data storage
- **PostgreSQL 15**: Airflow metadata store
- **Redis 7**: Message broker for Celery
- **Python 3.11**: Primary language
- **Docker 24+**: Containerization

## Prerequisites

1. **AWS Account** with:
   - S3 bucket for data storage
   - EMR service access
   - IAM roles: `EMR_DefaultRole`, `EMR_EC2_DefaultRole`
   - AWS credentials (Access Key, Secret Key)

2. **Local Development**:
   - Docker & Docker Compose
   - Git
   - Bash shell

3. **Installed Tools**:
   ```bash
   docker --version        # Docker 24+
   docker-compose --version # Docker Compose 2+
   ```

## Quick Start

### 1. Clone and Setup

```bash
cd /Users/adityasalabh/Desktop/EMR_DE/Project
cp .env.example .env
```

### 2. Configure Environment Variables

Edit `.env` file with your AWS credentials and settings:

```bash
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_access_key_here
AWS_SECRET_ACCESS_KEY=your_secret_key_here
S3_BUCKET=your-etl-bucket
EMR_CLUSTER_NAME=etl-cluster
```

### 3. Start Services

```bash
chmod +x scripts/*.sh
bash scripts/start.sh
```

This will:
- Start PostgreSQL, Redis, and Airflow services
- Initialize Airflow database
- Create admin user (admin/admin)

### 4. Access Airflow

- **URL**: http://localhost:8080
- **Username**: admin
- **Password**: admin

### 5. Deploy Spark Jobs to S3

```bash
# Make sure AWS credentials are configured
bash scripts/deploy_spark_jobs.sh
```

### 6. Trigger DAG

1. Login to Airflow UI
2. Navigate to DAGs
3. Find `etl_pipeline_s3_emr` DAG
4. Click "Trigger DAG" button
5. Monitor execution in the UI

## Configuration

### AWS Credentials

Set up AWS credentials using one of these methods:

**Method 1: Using `.env` file**
```bash
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_REGION=us-east-1
```

**Method 2: AWS CLI Configuration**
```bash
aws configure
```

**Method 3: IAM Instance Profile** (for EC2 deployments)

### S3 Bucket Structure

```
your-etl-bucket/
├── raw/                    # Raw input data
├── processed/              # Processed output data
├── quality-reports/        # Data quality reports
├── errors/                 # Error logs
├── logs/                   # EMR cluster logs
└── spark-jobs/            # Spark job scripts
```

### EMR Configuration

Edit `airflow/config/config.py` to customize EMR settings:

```python
EMR_INSTANCE_COUNT = 3
EMR_MASTER_INSTANCE_TYPE = "m5.xlarge"
EMR_SLAVE_INSTANCE_TYPE = "m5.xlarge"
EMR_APPLICATIONS = ["Spark", "Hadoop", "Hive"]
```

## Pipeline Components

### 1. Airflow DAG (`etl_pipeline_dag.py`)

**Tasks:**
1. Create EMR cluster
2. Wait for cluster readiness
3. Run ETL ingestion job
4. Wait for ingestion completion
5. Run data quality checks
6. Wait for quality checks
7. Terminate EMR cluster

**Schedule**: Daily at midnight (configurable)

### 2. ETL Ingest Job (`etl_ingest_job.py`)

**Purpose**: Ingests raw CSV data from S3 and performs transformations

**Operations**:
- Read CSV from S3 path
- Remove null values
- Add processing timestamp
- Remove duplicates
- Write to Parquet format

**Usage**:
```bash
spark-submit etl_ingest_job.py s3a://bucket/raw/ s3a://bucket/processed/
```

### 3. Data Quality Job (`data_quality_job.py`)

**Purpose**: Validates data quality on processed data

**Checks**:
- Total row count
- Null value analysis per column
- Schema validation
- Quality metrics report

**Output**: JSON quality report to S3

## Spark Job Deployment

### Deploy to S3 (Automated)

```bash
bash scripts/deploy_spark_jobs.sh
```

### Manual Deployment

```bash
aws s3 cp pyspark/spark_base.py s3://your-bucket/spark-jobs/
aws s3 cp pyspark/jobs/etl_ingest_job.py s3://your-bucket/spark-jobs/
aws s3 cp pyspark/jobs/data_quality_job.py s3://your-bucket/spark-jobs/
```

## Monitoring and Logging

### Airflow Logs

```bash
# View webserver logs
bash scripts/logs.sh

# View specific DAG logs
docker-compose -f docker/docker-compose.yml logs airflow-scheduler
```

### EMR Cluster Logs

EMR logs are automatically stored in S3:
```
s3://your-bucket/logs/
```

### Spark Job Logs

Access via Airflow UI:
1. Click on DAG run
2. Click on task
3. View "Log" tab

## Local Testing

### Test Spark Job Locally

```bash
# Install PySpark locally
pip install pyspark==3.5.0

# Run job with local data
spark-submit pyspark/jobs/etl_ingest_job.py ./test_data.csv ./output/
```

### Validate DAG Syntax

```bash
docker-compose -f docker/docker-compose.yml exec airflow-webserver \
  airflow dags list
```

## Development Workflow

### Adding New Spark Jobs

1. Create new job in `pyspark/jobs/`:
```python
from spark_base import SparkJobBase

class NewJob(SparkJobBase):
    def __init__(self):
        super().__init__("New-Job-Name")
    
    def run(self, input_path: str, output_path: str):
        # Your logic here
        pass
```

2. Update DAG in `airflow/dags/etl_pipeline_dag.py`

3. Deploy to S3: `bash scripts/deploy_spark_jobs.sh`

### Adding New DAGs

1. Create new DAG file in `airflow/dags/`
2. Use Airflow 2.8.1 syntax
3. Restart Airflow scheduler: `docker-compose restart airflow-scheduler`

## Common Issues

### 1. EMR Cluster Creation Fails

**Solution**: Verify IAM roles exist:
```bash
aws iam list-roles | grep EMR
```

### 2. Spark Job Not Found

**Solution**: Verify S3 paths in DAG match deployed locations

### 3. Permission Denied Errors

**Solution**: Check AWS credentials and S3 bucket permissions:
```bash
aws s3 ls s3://your-bucket/
```

### 4. Airflow Not Starting

**Solution**: Check Docker logs:
```bash
docker-compose logs airflow-webserver
```

## Performance Tuning

### Spark Configuration

Modify executor settings in DAG:
```python
"--executor-memory", "4g",
"--executor-cores", "4",
"--num-executors", "10"
```

### EMR Instance Types

For large datasets, use compute-optimized instances:
```python
master_instance_type="c6i.2xlarge"
slave_instance_type="c6i.2xlarge"
```

### Airflow Concurrency

Edit `airflow/config/config.py`:
```python
AIRFLOW__CORE__PARALLELISM = 32
AIRFLOW__CORE__DAG_CONCURRENCY = 16
```

## Cleanup

### Stop All Services

```bash
bash scripts/stop.sh
```

### Remove Volumes

```bash
docker-compose -f docker/docker-compose.yml down -v
```

### Delete S3 Data

```bash
aws s3 rm s3://your-bucket --recursive
```

## Security Best Practices

1. **Never commit credentials** to Git
2. **Use IAM roles** in production instead of access keys
3. **Encrypt S3 data** at rest
4. **Enable S3 versioning** for data recovery
5. **Set up VPC** for EMR clusters
6. **Use Secrets Manager** for sensitive data
7. **Enable CloudTrail** for audit logs

## Production Deployment

### Deploy to AWS EC2

1. Create EC2 instance (Ubuntu 22.04)
2. Install Docker and Docker Compose
3. Clone repository
4. Set up environment variables in `.env`
5. Run `bash scripts/start.sh`
6. Configure SSL certificate for Airflow UI
7. Set up backup strategy for PostgreSQL

### Kubernetes Deployment

For HA setup, deploy using Helm:
```bash
helm repo add airflow-stable https://airflow-helm.github.io/charts
helm install airflow airflow-stable/airflow
```

## Contributing

1. Create feature branch
2. Make changes
3. Test locally
4. Submit pull request

## Troubleshooting

For detailed logs:
```bash
# Webserver logs
docker-compose logs -f airflow-webserver

# Scheduler logs
docker-compose logs -f airflow-scheduler

# Worker logs
docker-compose logs -f airflow-worker
```

## Support

For issues or questions:
1. Check Airflow logs
2. Verify AWS credentials
3. Confirm S3 bucket exists and is accessible
4. Check EMR IAM roles are properly configured

## License

MIT License

## References

- [Apache Airflow Documentation](https://airflow.apache.org/)
- [Apache Spark Documentation](https://spark.apache.org/)
- [AWS EMR Documentation](https://docs.aws.amazon.com/emr/)
- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
