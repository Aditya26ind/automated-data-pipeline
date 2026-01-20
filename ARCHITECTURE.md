# Architecture Document

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                      Data Pipeline Architecture                 │
└─────────────────────────────────────────────────────────────────┘

                    ┌─────────────────────┐
                    │   Apache Airflow    │
                    │   (Orchestration)   │
                    └────────────┬────────┘
                                 │
                 ┌───────────────┼───────────────┐
                 ▼               ▼               ▼
            ┌────────┐      ┌────────┐      ┌────────┐
            │ Create │      │ Add    │      │ Monitor
            │ Cluster│      │ Steps  │      │Cluster │
            └────┬───┘      └────┬───┘      └───┬────┘
                 │               │              │
                 └───────────────┼──────────────┘
                                 ▼
                    ┌─────────────────────┐
                    │   AWS EMR Cluster   │
                    │   (Spark Engine)    │
                    └────────────┬────────┘
                                 │
                 ┌───────────────┼───────────────┐
                 ▼               ▼               ▼
            ┌──────────────┐ ┌────────┐ ┌────────────┐
            │ETL Ingest    │ │Quality │ │Data        │
            │Job           │ │Check   │ │Transform   │
            └──────────────┘ └────────┘ └────────────┘
                 │               │              │
                 └───────────────┼──────────────┘
                                 ▼
                    ┌─────────────────────┐
                    │   AWS S3 Storage    │
                    │  (Data Lake)        │
                    └─────────────────────┘
                      │        │        │
           ┌──────────┴────┬───┴───┬────┴────────┐
           ▼               ▼       ▼             ▼
        ┌──────┐        ┌─────┐  ┌──────┐   ┌───────────┐
        │ Raw  │        │Proc.│  │Error │   │Quality    │
        │ Data │        │Data │  │ Logs │   │ Reports   │
        └──────┘        └─────┘  └──────┘   └───────────┘
```

## Component Breakdown

### 1. Orchestration Layer (Airflow)

**Components:**
- **Webserver**: UI for DAG management and monitoring
- **Scheduler**: Schedules and triggers DAGs
- **Worker (Celery)**: Executes tasks
- **Metadata Store (PostgreSQL)**: Stores DAG metadata and execution history
- **Message Broker (Redis)**: Task queue for Celery

**Responsibilities:**
- DAG scheduling and execution
- Task dependency management
- Monitoring and alerting
- Logging and auditing

### 2. Processing Layer (AWS EMR + Spark)

**Components:**
- **Master Node**: Coordinates job execution
- **Worker Nodes**: Execute Spark tasks
- **HDFS**: Distributed storage for intermediate data

**Spark Jobs:**
- **ETL Ingest**: Data ingestion and basic transformation
- **Data Quality**: Validation and quality checks
- **Custom Jobs**: User-defined transformations (extensible)

### 3. Storage Layer (AWS S3)

**Bucket Structure:**
```
s3://etl-bucket/
├── raw/                    # Source data (CSV, JSON, etc.)
├── processed/              # Processed data (Parquet)
├── quality-reports/        # Quality validation results
├── errors/                 # Failed records and error logs
├── logs/                   # EMR cluster logs
├── spark-jobs/            # Spark job scripts
└── archive/               # Historical data
```

### 4. Monitoring & Logging

**Logging Strategy:**
- **Airflow Logs**: In Docker volume `/opt/airflow/logs/`
- **Spark Logs**: In S3 `logs/` directory
- **Application Logs**: In stdout/stderr captured by Docker
- **EMR Logs**: In S3 EMR cluster logs path

**Monitoring Tools:**
- Airflow UI for DAG execution
- AWS CloudWatch for EMR metrics
- S3 CloudTrail for access logs

## Data Flow

### Pipeline Execution Flow

```
1. Scheduler Trigger
   ├─ DAG: etl_pipeline_s3_emr starts
   └─ Execution Date: Set by schedule

2. Create EMR Cluster
   ├─ Launch instances
   ├─ Install Spark/Hadoop
   └─ Wait for ready state

3. ETL Ingest Job
   ├─ Read: s3://bucket/raw/
   ├─ Transform: Clean, deduplicate, add timestamp
   └─ Write: s3://bucket/processed/ (Parquet)

4. Data Quality Check
   ├─ Read: s3://bucket/processed/
   ├─ Validate: Nulls, schema, row counts
   └─ Report: s3://bucket/quality-reports/

5. Cleanup
   ├─ Terminate EMR cluster
   └─ Generate execution metrics

6. Notification
   ├─ Success: Send completion email
   └─ Failure: Send error alert with logs
```

## Scalability Considerations

### Horizontal Scaling
- **EMR Instances**: Increase `instance_count` in config
- **Spark Executors**: Increase `--num-executors` parameter
- **Airflow Workers**: Add more Celery workers

### Vertical Scaling
- **Instance Types**: Upgrade to larger EC2 instance types
- **Spark Memory**: Increase `--executor-memory` and `--driver-memory`
- **Database**: Upgrade RDS instance for metadata store

### Data Volume Scaling
- **Partitioning**: Partition S3 data by date/region
- **Format Optimization**: Use Parquet with snappy compression
- **Caching**: Cache frequently accessed data in memory

## High Availability Setup

### For Production Deployment

```
┌─────────────────────────────────────────────┐
│       Load Balancer (ALB/NLB)              │
└────────────────┬────────────────────────────┘
                 │
    ┌────────────┼────────────┐
    ▼            ▼            ▼
┌─────────┐ ┌─────────┐ ┌─────────┐
│Airflow  │ │Airflow  │ │Airflow  │
│Web 1    │ │Web 2    │ │Web 3    │
└────┬────┘ └────┬────┘ └────┬────┘
     │           │           │
     └───────────┼───────────┘
                 ▼
         ┌──────────────────┐
         │  RDS Aurora      │
         │  (Multi-AZ)      │
         └──────────────────┘
```

## Security Architecture

### Authentication & Authorization
- IAM roles for AWS service access
- Airflow RBAC for UI access
- SSL/TLS for data in transit

### Data Protection
- S3 encryption at rest (SSE-S3 or SSE-KMS)
- VPC endpoints for S3 access (avoid internet)
- Database encryption enabled

### Access Control
- Security groups restrict EMR cluster access
- VPC flow logs for network monitoring
- CloudTrail for API audit logs

## Disaster Recovery

### Backup Strategy
- Database backups: Daily automated snapshots
- S3 versioning: Enable for all buckets
- Terraform state: Version controlled

### Recovery Procedures
- RTO (Recovery Time Objective): < 4 hours
- RPO (Recovery Point Objective): < 1 day
- Tested monthly failover procedures

## Cost Optimization

### EMR Costs
- Use Spot instances for non-critical jobs
- Schedule cluster creation only when needed
- Auto-scaling based on workload

### S3 Costs
- Lifecycle policies: Archive old data to Glacier
- Intelligent-Tiering: Automatic cost optimization
- Data transfer: Use VPC endpoints to reduce costs

### Compute Costs
- Right-size instance types
- Use reserved instances for baseline load
- Implement job batching to reduce overhead

## Performance Tuning Parameters

### Spark Configuration
```python
{
    "executor_memory": "2g",        # Per executor
    "executor_cores": 2,            # CPU cores
    "num_executors": 4,             # Total executors
    "driver_memory": "2g",          # Driver process
    "default_parallelism": 24       # Task partitions
}
```

### EMR Configuration
```json
{
    "instance_count": 3,
    "master_instance_type": "m5.xlarge",
    "slave_instance_type": "m5.xlarge"
}
```

## Monitoring & Alerting

### Key Metrics
- DAG success/failure rate
- Task execution duration
- EMR cluster creation time
- Spark job duration and resource usage
- Data quality metrics
- Pipeline SLA compliance

### Alert Thresholds
- DAG failure: Immediate alert
- High latency: > 2x average duration
- Data quality: < 95% validation pass rate
- EMR cost: Budget threshold exceeded
