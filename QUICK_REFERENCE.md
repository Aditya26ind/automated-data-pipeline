# Quick Reference Card

## 🚀 Command Cheat Sheet

### Initial Setup
```bash
cd /Users/adityasalabh/Desktop/EMR_DE/Project
cp .env.example .env
nano .env  # Add AWS credentials
make up    # Start all services
make deploy  # Deploy Spark jobs
```

### Daily Operations
```bash
make ps          # Check service status
make logs        # View logs
make shell       # SSH into container
make restart     # Restart services
```

### Testing
```bash
make test-local-spark    # Test Spark locally
make test-s3             # Test S3 connectivity
make test-emr            # Test EMR operations
```

### Cleanup
```bash
make down        # Stop services
make clean       # Remove volumes and cache
```

---

## 📊 File Quick Reference

| Path | Purpose |
|------|---------|
| `airflow/dags/etl_pipeline_dag.py` | Main pipeline definition |
| `pyspark/jobs/etl_ingest_job.py` | Data ingestion logic |
| `pyspark/jobs/data_quality_job.py` | Data validation |
| `aws/s3/s3_manager.py` | S3 operations |
| `aws/emr/emr_manager.py` | EMR operations |
| `.env` | AWS credentials (DO NOT COMMIT) |
| `config/aws_config.json` | Project configuration |

---

## 🔑 Key Endpoints & Ports

| Service | URL | Credentials |
|---------|-----|-------------|
| Airflow Web UI | http://localhost:8080 | admin / admin |
| PostgreSQL | localhost:5432 | airflow / airflow |
| Redis | localhost:6379 | (no auth) |

---

## 📁 S3 Paths

```
s3://your-bucket/raw/             ← Input data
s3://your-bucket/processed/       ← Output data
s3://your-bucket/quality-reports/ ← QA results
s3://your-bucket/errors/          ← Error logs
s3://your-bucket/logs/            ← EMR logs
s3://your-bucket/spark-jobs/      ← Job scripts
```

---

## 🔧 Common Configuration Changes

### Increase EMR Cluster Size
Edit `airflow/dags/etl_pipeline_dag.py`:
```python
"InstanceCount": 5,  # Changed from 3
"MasterInstanceType": "m5.2xlarge",  # Larger instance
```

### Increase Spark Memory
Edit DAG EMRAddStepsOperator:
```python
"--executor-memory", "4g",   # Changed from 2g
"--executor-cores", "4",      # Changed from 2
```

### Change Schedule
Edit `airflow/dags/etl_pipeline_dag.py`:
```python
schedule_interval="0 2 * * *",  # Daily at 2 AM
# Options: "0 */6 * * *" (every 6 hours), "@hourly", etc.
```

---

## 🐛 Debugging Commands

```bash
# View webserver logs
docker logs -f $(docker ps -q -f label=com.docker.compose.service=airflow-webserver)

# Check Airflow database
docker-compose exec airflow-webserver sqlite3 /opt/airflow/airflow.db

# Test AWS credentials
aws sts get-caller-identity

# Check S3 bucket
aws s3 ls s3://your-bucket --recursive

# Check EMR cluster status
aws emr list-clusters --active

# SSH into running container
docker-compose exec airflow-webserver bash

# View Docker resource usage
docker stats

# Rebuild Docker image
docker-compose build --no-cache
```

---

## 📋 Troubleshooting Quick Guide

| Issue | Solution |
|-------|----------|
| Port 8080 in use | Kill process or change port in docker-compose.yml |
| AWS credentials error | Check .env file, run `aws sts get-caller-identity` |
| DAG not appearing | Restart scheduler: `make restart` |
| Spark job fails | Check EMR logs in S3, verify S3 paths |
| Out of memory | Increase executor memory in DAG config |
| S3 permission denied | Verify IAM policy, check bucket permissions |

---

## 📚 Documentation Map

```
README.md           ← Start here! Full overview
    ↓
SETUP.md            ← Step-by-step installation
    ↓
ARCHITECTURE.md     ← System design & scaling
    ↓
PROJECT_SUMMARY.md  ← This project's features
    ↓
Code files          ← Implementation details
```

---

## 🔄 Typical Workflow

```
1. Update .env with AWS credentials
2. Run: make up
3. Access Airflow: http://localhost:8080
4. Run: make deploy (deploy Spark jobs)
5. Add test data to S3: aws s3 cp file.csv s3://bucket/raw/
6. In Airflow UI: Trigger DAG
7. Monitor execution in Web UI
8. Check results in S3: aws s3 ls s3://bucket/processed/
9. View logs: make logs
```

---

## 🚀 Deployment to Production

1. **Verify**: All tests pass locally
2. **Configure**: Update config for production AWS account
3. **Deploy**: 
   ```bash
   docker-compose -f docker/docker-compose.yml up -d
   ```
4. **Monitor**: Set up CloudWatch alarms
5. **Backup**: Configure database backups
6. **Scale**: Increase resources as needed

---

## 💡 Pro Tips

✅ Use Parquet format instead of CSV (5-10x smaller)  
✅ Partition data by date for better performance  
✅ Cache RDD/DataFrames for frequently reused data  
✅ Monitor EMR costs with AWS Budgets  
✅ Use Spot instances for non-critical jobs  
✅ Enable S3 versioning for data recovery  
✅ Set up CloudTrail for audit logging  
✅ Implement data quality checks in every pipeline  
✅ Document custom Spark jobs well  
✅ Test locally before deploying to EMR  

---

## 📞 Where to Find Help

- **Airflow Logs**: `make logs`
- **AWS Console**: https://console.aws.amazon.com
- **Documentation**: See README.md, SETUP.md
- **Airflow Docs**: https://airflow.apache.org/docs/
- **Spark Docs**: https://spark.apache.org/docs/

---

**Last Updated**: 2024-01-20  
**Version**: 1.0.0  
**Status**: ✅ Production Ready
