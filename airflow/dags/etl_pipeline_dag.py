"""
Main ETL DAG for S3 ingestion and EMR processing
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.dummy import DummyOperator
from airflow.providers.amazon.aws.operators.emr import (
    EMRCreateJobFlowOperator,
    EMRAddStepsOperator,
    EMRTerminateJobFlowOperator
)
from airflow.providers.amazon.aws.sensors.emr import EMRJobFlowSensor, EMRStepSensor
from airflow.providers.amazon.aws.transfers.s3_to_redshift import S3ToRedshiftOperator
from config.config import DEFAULT_ARGS, EMR_CLUSTER_NAME, S3_BUCKET, AWS_REGION

# DAG definition
dag = DAG(
    "etl_pipeline_s3_emr",
    default_args=DEFAULT_ARGS,
    description="ETL pipeline for S3 ingestion and EMR processing",
    schedule_interval="@daily",
    catchup=False,
    tags=["etl", "s3", "emr", "pyspark"]
)

# EMR cluster configuration
emr_config = {
    "Name": EMR_CLUSTER_NAME,
    "ReleaseLabel": "emr-7.1.0",
    "Applications": [
        {"Name": "Spark"},
        {"Name": "Hadoop"},
        {"Name": "Hive"}
    ],
    "Instances": {
        "MasterInstanceType": "m5.xlarge",
        "SlaveInstanceType": "m5.xlarge",
        "InstanceCount": 3
    },
    "LogUri": f"s3://{S3_BUCKET}/logs/",
    "ServiceRole": "EMR_DefaultRole",
    "JobFlowRole": "EMR_EC2_DefaultRole",
    "Steps": []
}

# Start task
start = DummyOperator(
    task_id="start",
    dag=dag
)

# Create EMR cluster
create_cluster = EMRCreateJobFlowOperator(
    task_id="create_emr_cluster",
    job_flow_overrides=emr_config,
    aws_conn_id="aws_default",
    region_name=AWS_REGION,
    dag=dag
)

# Wait for cluster to be ready
wait_for_cluster = EMRJobFlowSensor(
    task_id="wait_for_cluster",
    job_flow_id="{{ task_instance.xcom_pull(task_ids='create_emr_cluster', key='return_value') }}",
    aws_conn_id="aws_default",
    dag=dag
)

# Add ETL ingest step
etl_ingest_step = EMRAddStepsOperator(
    task_id="add_etl_ingest_step",
    job_flow_id="{{ task_instance.xcom_pull(task_ids='create_emr_cluster', key='return_value') }}",
    steps=[
        {
            "Name": "ETL-Ingest",
            "ActionOnFailure": "TERMINATE_CLUSTER",
            "HadoopJarStep": {
                "Jar": "command-runner.jar",
                "Args": [
                    "spark-submit",
                    "--deploy-mode", "cluster",
                    "--executor-memory", "2g",
                    "--executor-cores", "2",
                    f"s3://{S3_BUCKET}/spark-jobs/etl_ingest_job.py",
                    f"s3://{S3_BUCKET}/raw/",
                    f"s3://{S3_BUCKET}/processed/"
                ]
            }
        }
    ],
    aws_conn_id="aws_default",
    dag=dag
)

# Wait for ETL ingest step
wait_for_ingest = EMRStepSensor(
    task_id="wait_for_etl_ingest",
    job_flow_id="{{ task_instance.xcom_pull(task_ids='create_emr_cluster', key='return_value') }}",
    step_id="{{ task_instance.xcom_pull(task_ids='add_etl_ingest_step', key='return_value')[0] }}",
    aws_conn_id="aws_default",
    dag=dag
)

# Add data quality check step
quality_check_step = EMRAddStepsOperator(
    task_id="add_quality_check_step",
    job_flow_id="{{ task_instance.xcom_pull(task_ids='create_emr_cluster', key='return_value') }}",
    steps=[
        {
            "Name": "Data-Quality-Check",
            "ActionOnFailure": "TERMINATE_CLUSTER",
            "HadoopJarStep": {
                "Jar": "command-runner.jar",
                "Args": [
                    "spark-submit",
                    "--deploy-mode", "cluster",
                    "--executor-memory", "2g",
                    "--executor-cores", "2",
                    f"s3://{S3_BUCKET}/spark-jobs/data_quality_job.py",
                    f"s3://{S3_BUCKET}/processed/",
                    f"s3://{S3_BUCKET}/quality-reports/"
                ]
            }
        }
    ],
    aws_conn_id="aws_default",
    dag=dag
)

# Wait for quality check step
wait_for_quality_check = EMRStepSensor(
    task_id="wait_for_quality_check",
    job_flow_id="{{ task_instance.xcom_pull(task_ids='create_emr_cluster', key='return_value') }}",
    step_id="{{ task_instance.xcom_pull(task_ids='add_quality_check_step', key='return_value')[0] }}",
    aws_conn_id="aws_default",
    dag=dag
)

# Terminate cluster
terminate_cluster = EMRTerminateJobFlowOperator(
    task_id="terminate_emr_cluster",
    job_flow_id="{{ task_instance.xcom_pull(task_ids='create_emr_cluster', key='return_value') }}",
    aws_conn_id="aws_default",
    trigger_rule="all_done",
    dag=dag
)

# End task
end = DummyOperator(
    task_id="end",
    dag=dag
)

# Define task dependencies
start >> create_cluster >> wait_for_cluster >> etl_ingest_step >> \
    wait_for_ingest >> quality_check_step >> wait_for_quality_check >> \
    terminate_cluster >> end
