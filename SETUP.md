# Setup and Installation Guide

## Prerequisites

Before starting, ensure you have:

### System Requirements
- macOS/Linux/Windows with WSL2
- Docker Desktop (24.0+) with Docker Compose
- Git
- 8GB+ RAM available
- 20GB+ disk space

### AWS Requirements
- AWS Account with S3 access
- EMR service access
- IAM user with programmatic access
- Pre-created EMR IAM roles

## Step 1: Install Docker

### macOS
```bash
# Using Homebrew
brew install docker docker-compose

# Or download Docker Desktop
# https://www.docker.com/products/docker-desktop
```

### Verify Installation
```bash
docker --version
docker-compose --version
```

## Step 2: AWS Configuration

### Create S3 Bucket
```bash
aws s3 mb s3://your-etl-bucket --region us-east-1
```

### Create Required Bucket Directories
```bash
aws s3api put-object --bucket your-etl-bucket --key raw/
aws s3api put-object --bucket your-etl-bucket --key processed/
aws s3api put-object --bucket your-etl-bucket --key quality-reports/
aws s3api put-object --bucket your-etl-bucket --key logs/
aws s3api put-object --bucket your-etl-bucket --key spark-jobs/
```

### Verify EMR IAM Roles

```bash
# Check if default roles exist
aws iam get-role --role-name EMR_DefaultRole
aws iam get-role --role-name EMR_EC2_DefaultRole

# If they don't exist, create them:
aws iam create-default-roles
```

## Step 3: Configure Project

### Clone/Setup Project
```bash
cd /Users/adityasalabh/Desktop/EMR_DE/Project
```

### Create .env File
```bash
cp .env.example .env
```

### Edit .env with Your Values
```bash
# Edit the .env file
nano .env
```

Replace these values:
```
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_actual_access_key
AWS_SECRET_ACCESS_KEY=your_actual_secret_key
S3_BUCKET=your-etl-bucket
EMR_CLUSTER_NAME=etl-cluster
```

### Verify AWS Credentials
```bash
# Test AWS credentials
aws s3 ls

# Should list your buckets without errors
```

## Step 4: Start Services

### Make Scripts Executable
```bash
chmod +x scripts/*.sh
```

### Start All Services
```bash
bash scripts/start.sh
```

This will:
1. Build Docker image
2. Start PostgreSQL
3. Start Redis
4. Start Airflow Webserver, Scheduler, and Worker
5. Initialize Airflow database
6. Create admin user

### Verify Services Are Running
```bash
docker-compose -f docker/docker-compose.yml ps

# Output should show:
# STATUS: Up (X) seconds
```

## Step 5: Access Airflow UI

### Open Airflow Web Console
```
URL: http://localhost:8080
Username: admin
Password: admin
```

### Verify DAG Loaded
1. Check if `etl_pipeline_s3_emr` DAG appears in DAG list
2. Click on it to view the pipeline

## Step 6: Deploy Spark Jobs to S3

```bash
bash scripts/deploy_spark_jobs.sh
```

Verify deployment:
```bash
aws s3 ls s3://your-etl-bucket/spark-jobs/

# Should show:
# etl_ingest_job.py
# data_quality_job.py
# spark_base.py
```

## Step 7: Create Sample Data (Optional)

### Create Sample CSV File
```bash
cat > sample_data.csv << 'EOF'
id,name,age,city
1,Alice,25,New York
2,Bob,30,San Francisco
3,Charlie,35,Boston
4,David,28,Seattle
5,Eve,32,Portland
EOF
```

### Upload to S3
```bash
aws s3 cp sample_data.csv s3://your-etl-bucket/raw/sample_data.csv
```

## Step 8: Trigger Pipeline

### Manual Trigger
1. Go to Airflow UI (http://localhost:8080)
2. Find DAG: `etl_pipeline_s3_emr`
3. Click the play icon to trigger
4. Click on the DAG run to view details

### Monitor Execution
- Watch task progress in Airflow UI
- Check EMR console in AWS for cluster details
- View logs for each task

### Check Results
```bash
# After DAG completes, check processed data
aws s3 ls s3://your-etl-bucket/processed/

# Download results
aws s3 cp s3://your-etl-bucket/processed/ ./results/ --recursive
```

## Troubleshooting

### Services Won't Start

**Check Docker resources:**
```bash
docker stats

# If high CPU/Memory, restart Docker daemon
```

**Check port availability:**
```bash
# Airflow uses port 8080
lsof -i :8080

# If in use, kill process or change port in docker-compose.yml
```

### Airflow DAG Not Visible

```bash
# Restart scheduler
docker-compose -f docker/docker-compose.yml restart airflow-scheduler

# Check logs
docker-compose -f docker/docker-compose.yml logs airflow-scheduler
```

### AWS Credentials Error

```bash
# Verify credentials are set
echo $AWS_ACCESS_KEY_ID
echo $AWS_SECRET_ACCESS_KEY

# Test AWS access
aws sts get-caller-identity

# Should return your account info
```

### EMR Cluster Creation Fails

```bash
# Check EMR roles
aws iam get-role --role-name EMR_DefaultRole

# Create if missing
aws iam create-default-roles

# Check IAM permissions for your user
aws iam get-user --user-name your-username
```

### S3 Permission Denied

```bash
# Check bucket policy
aws s3api get-bucket-policy --bucket your-etl-bucket

# Check your IAM permissions
aws iam get-user-policy --user-name your-username --policy-name your-policy-name
```

## Next Steps

### 1. Test Spark Locally
```bash
pip install pyspark==3.5.0
python scripts/test_local_spark.py
```

### 2. Monitor in Production
- Set up CloudWatch alarms
- Configure email notifications
- Set up logs retention

### 3. Scale Up
- Increase EMR instance count in config
- Modify Spark executor settings
- Optimize data formats (Parquet)

### 4. Add More Jobs
- Create new Spark jobs in `pyspark/jobs/`
- Add DAG tasks for new jobs
- Deploy to S3

## Cleanup

### Stop All Services
```bash
bash scripts/stop.sh
```

### Remove Docker Volumes (Warning: Deletes Data)
```bash
docker-compose -f docker/docker-compose.yml down -v
```

### Delete S3 Data
```bash
# List contents
aws s3 ls s3://your-etl-bucket/ --recursive

# Delete all objects
aws s3 rm s3://your-etl-bucket --recursive

# Delete bucket
aws s3 rb s3://your-etl-bucket
```

## Performance Tuning

### Increase Parallelism
Edit `airflow/config/config.py`:
```python
DEFAULT_ARGS = {
    ...
    "pool": "default_pool",  # Change pool name
}
```

### Optimize Spark Settings
Edit EMR config in DAG:
```python
"--executor-memory", "4g",
"--executor-cores", "4",
"--num-executors", "10"
```

### Use Larger EMR Cluster
Edit EMR configuration:
```json
{
  "instance_count": 5,
  "master_instance_type": "m5.2xlarge",
  "slave_instance_type": "m5.2xlarge"
}
```

## Production Checklist

- [ ] AWS credentials securely stored
- [ ] S3 versioning enabled
- [ ] EMR auto-scaling configured
- [ ] CloudWatch monitoring set up
- [ ] SNS notifications configured
- [ ] VPC security groups updated
- [ ] SSL certificate for Airflow UI
- [ ] Database backup strategy
- [ ] Disaster recovery plan
- [ ] Cost optimization review

## Documentation

- [Airflow Docs](https://airflow.apache.org/docs/)
- [Spark Docs](https://spark.apache.org/docs/latest/)
- [AWS EMR Docs](https://docs.aws.amazon.com/emr/)
- [AWS S3 Docs](https://docs.aws.amazon.com/s3/)

## Support

For issues, check:
1. Airflow logs: `bash scripts/logs.sh`
2. Docker logs: `docker-compose logs -f`
3. AWS console for EMR/S3 status
4. README.md in project root
