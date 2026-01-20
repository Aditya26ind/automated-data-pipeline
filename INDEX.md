# 📚 Project Index & Navigation Guide

## 🎯 Start Here

1. **First Time?** → Read [`README.md`](README.md)
2. **Installing?** → Follow [`SETUP.md`](SETUP.md)
3. **Architecture?** → See [`ARCHITECTURE.md`](ARCHITECTURE.md)
4. **Quick Help?** → Check [`QUICK_REFERENCE.md`](QUICK_REFERENCE.md)

---

## 📖 Documentation Files

| File | Purpose | Read Time |
|------|---------|-----------|
| [`README.md`](README.md) | Complete project guide, features, troubleshooting | 20 min |
| [`SETUP.md`](SETUP.md) | Step-by-step installation and setup instructions | 15 min |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | System design, scalability, security, DR | 20 min |
| [`PROJECT_SUMMARY.md`](PROJECT_SUMMARY.md) | Features overview and tech stack details | 10 min |
| [`QUICK_REFERENCE.md`](QUICK_REFERENCE.md) | Command cheat sheet and common tasks | 5 min |
| [`VALIDATION.md`](VALIDATION.md) | Verification checklist for completion | 10 min |
| [`TREE.txt`](TREE.txt) | Visual project structure | 3 min |

---

## 🔧 Core Application Files

### Airflow Orchestration
| Path | Purpose | Lines |
|------|---------|-------|
| [`airflow/dags/etl_pipeline_dag.py`](airflow/dags/etl_pipeline_dag.py) | Main ETL pipeline definition | 150+ |
| [`airflow/config/config.py`](airflow/config/config.py) | Airflow configuration settings | 70+ |

### PySpark Jobs
| Path | Purpose | Lines |
|------|---------|-------|
| [`pyspark/spark_base.py`](pyspark/spark_base.py) | Base class for Spark jobs | 130+ |
| [`pyspark/utils.py`](pyspark/utils.py) | Utilities (validation, transform, metrics) | 200+ |
| [`pyspark/jobs/etl_ingest_job.py`](pyspark/jobs/etl_ingest_job.py) | Data ingestion and transformation | 100+ |
| [`pyspark/jobs/data_quality_job.py`](pyspark/jobs/data_quality_job.py) | Data quality validation | 100+ |

### AWS Integration
| Path | Purpose | Lines |
|------|---------|-------|
| [`aws/s3/s3_manager.py`](aws/s3/s3_manager.py) | S3 file operations (upload, download, list) | 150+ |
| [`aws/emr/emr_manager.py`](aws/emr/emr_manager.py) | EMR cluster management (create, submit, monitor) | 200+ |

### Configuration
| Path | Purpose | Lines |
|------|---------|-------|
| [`config/config_loader.py`](config/config_loader.py) | JSON configuration loader | 80+ |
| [`config/aws_config.json`](config/aws_config.json) | AWS and EMR settings |  |

---

## 🐳 Deployment Files

| File | Purpose |
|------|---------|
| [`docker/Dockerfile`](docker/Dockerfile) | Airflow Docker image definition |
| [`docker/docker-compose.yml`](docker/docker-compose.yml) | Multi-container orchestration (Postgres, Redis, Airflow) |
| [`Makefile`](Makefile) | Common commands and shortcuts |
| [`requirements.txt`](requirements.txt) | Python dependencies (all versions) |
| [`.env.example`](.env.example) | Template for environment variables (AWS credentials) |

---

## 🛠️ Automation Scripts

| Script | Purpose | When to Use |
|--------|---------|------------|
| [`scripts/start.sh`](scripts/start.sh) | Start all Docker services | Initial setup |
| [`scripts/stop.sh`](scripts/stop.sh) | Stop all services | Cleanup |
| [`scripts/init_airflow.sh`](scripts/init_airflow.sh) | Initialize Airflow database | First time |
| [`scripts/deploy_spark_jobs.sh`](scripts/deploy_spark_jobs.sh) | Deploy jobs to S3 | After job creation |
| [`scripts/logs.sh`](scripts/logs.sh) | View service logs | Debugging |
| [`scripts/test_local_spark.py`](scripts/test_local_spark.py) | Test Spark locally | Development |
| [`scripts/test_s3_operations.py`](scripts/test_s3_operations.py) | Test S3 connectivity | Validation |
| [`scripts/test_emr_operations.py`](scripts/test_emr_operations.py) | Test EMR operations | Validation |

---

## 🚀 Common Tasks

### Getting Started (First Time)
```bash
1. Read: README.md (project overview)
2. Read: SETUP.md (installation)
3. Follow: Setup steps in SETUP.md
4. Run: make up
5. Access: http://localhost:8080
```

### Daily Operations
```bash
# Check status
make ps

# View logs
make logs

# Monitor DAG
# Open http://localhost:8080 in browser

# Trigger pipeline
# Click DAG → Trigger in Airflow UI
```

### Adding New Spark Job
```bash
1. Create: pyspark/jobs/my_job.py
2. Inherit: SparkJobBase
3. Deploy: make deploy
4. Update: DAG in airflow/dags/etl_pipeline_dag.py
```

### Troubleshooting
```bash
1. Check: QUICK_REFERENCE.md (troubleshooting section)
2. View: make logs
3. Read: README.md (common issues)
4. Test: make test-local-spark
```

---

## 📊 Directory Structure Quick Reference

```
Project/
├── Documentation/
│   ├── README.md              ← Start here!
│   ├── SETUP.md              ← Installation guide
│   ├── ARCHITECTURE.md        ← System design
│   └── QUICK_REFERENCE.md     ← Cheat sheet
│
├── airflow/                   ← Orchestration
│   ├── dags/
│   │   └── etl_pipeline_dag.py
│   ├── config/
│   │   └── config.py
│   └── plugins/
│
├── pyspark/                   ← Data Processing
│   ├── spark_base.py
│   ├── utils.py
│   └── jobs/
│       ├── etl_ingest_job.py
│       └── data_quality_job.py
│
├── aws/                       ← Cloud Integration
│   ├── s3/
│   │   └── s3_manager.py
│   └── emr/
│       └── emr_manager.py
│
├── docker/                    ← Containerization
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── scripts/                   ← Automation
│   ├── start.sh
│   ├── stop.sh
│   ├── deploy_spark_jobs.sh
│   └── test_*.py
│
├── config/                    ← Settings
│   ├── config_loader.py
│   └── aws_config.json
│
└── Root Files
    ├── Makefile              ← Use: make [command]
    ├── requirements.txt      ← Dependencies
    ├── .env.example          ← Config template
    └── .gitignore
```

---

## 🔑 Key Commands

```bash
# Setup & Start
make up                          # Start all services
make down                        # Stop all services
make restart                     # Restart services

# Deployment
make deploy                      # Deploy Spark jobs to S3

# Monitoring
make ps                          # Show container status
make logs                        # View service logs
make shell                       # SSH into container

# Testing
make test-local-spark            # Test Spark locally
make test-s3                     # Test S3 connectivity
make test-emr                    # Test EMR operations

# Cleanup
make clean                       # Remove volumes and cache

# Help
make help                        # Show all available commands
```

---

## 📚 Learning Path

### Beginner
1. Read `README.md` (project overview)
2. Follow `SETUP.md` (installation)
3. Access Airflow UI at http://localhost:8080
4. Trigger and monitor DAG
5. Check results in S3

### Intermediate
1. Review `ARCHITECTURE.md` (system design)
2. Study `etl_pipeline_dag.py` (DAG structure)
3. Review `etl_ingest_job.py` (Spark job)
4. Understand `s3_manager.py` (AWS integration)
5. Modify configuration in `.env`

### Advanced
1. Review `emr_manager.py` (EMR operations)
2. Study performance tuning in `ARCHITECTURE.md`
3. Create custom Spark jobs
4. Implement production deployment
5. Set up monitoring and alerting

---

## 🆘 Need Help?

### I'm stuck on...

**Installation**
→ See [`SETUP.md`](SETUP.md) → Prerequisites → Step-by-step guide

**Running the pipeline**
→ See [`QUICK_REFERENCE.md`](QUICK_REFERENCE.md) → Workflow

**Understanding architecture**
→ See [`ARCHITECTURE.md`](ARCHITECTURE.md) → System Architecture

**Debugging issues**
→ See [`QUICK_REFERENCE.md`](QUICK_REFERENCE.md) → Troubleshooting

**Adding new features**
→ See [`README.md`](README.md) → Workflow for Adding New Features

**Performance problems**
→ See [`ARCHITECTURE.md`](ARCHITECTURE.md) → Performance Tuning

---

## 📋 Checklist for Setup

- [ ] Read `README.md`
- [ ] Follow `SETUP.md` steps
- [ ] Copy `.env.example` to `.env`
- [ ] Add AWS credentials to `.env`
- [ ] Run `make up`
- [ ] Access Airflow at http://localhost:8080
- [ ] Run `make deploy`
- [ ] Upload test data to S3
- [ ] Trigger DAG in Airflow UI
- [ ] Verify results in S3

---

## 🎯 Project at a Glance

| Aspect | Details |
|--------|---------|
| **Purpose** | Automated ETL pipeline with Airflow, EMR, S3, PySpark |
| **Tech Stack** | Airflow 2.8.1, Spark 3.5.0, EMR 7.1.0, Python 3.11 |
| **Files** | 39 total (code + docs + config) |
| **Code** | 2,500+ lines |
| **Documentation** | 1,500+ lines across 6 guides |
| **Setup Time** | 5 minutes |
| **First DAG Run** | 10 minutes |
| **Status** | Production-ready ✅ |

---

## 🔗 Quick Links

- **Airflow UI**: http://localhost:8080 (admin/admin)
- **Docker Logs**: `make logs`
- **AWS Console**: https://console.aws.amazon.com
- **Airflow Docs**: https://airflow.apache.org/docs/
- **Spark Docs**: https://spark.apache.org/docs/
- **AWS EMR**: https://docs.aws.amazon.com/emr/

---

## 📞 Support Resources

1. **README.md** - Full documentation and troubleshooting
2. **SETUP.md** - Installation steps and common issues
3. **QUICK_REFERENCE.md** - Command cheat sheet
4. **ARCHITECTURE.md** - System design and scaling
5. **Make logs** - View real-time service logs
6. **Test scripts** - Validate connectivity

---

**Last Updated**: 2024-01-20  
**Version**: 1.0.0  
**Status**: ✅ Production Ready

Start with [`README.md`](README.md) →
