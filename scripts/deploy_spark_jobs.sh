#!/bin/bash

# Deploy Spark jobs to S3
echo "Deploying Spark jobs to S3..."

BUCKET=${S3_BUCKET:-"your-etl-bucket"}
AWS_REGION=${AWS_REGION:-"us-east-1"}

# Create spark-jobs directory in S3
aws s3 cp pyspark/spark_base.py s3://$BUCKET/spark-jobs/ --region $AWS_REGION
aws s3 cp pyspark/jobs/etl_ingest_job.py s3://$BUCKET/spark-jobs/ --region $AWS_REGION
aws s3 cp pyspark/jobs/data_quality_job.py s3://$BUCKET/spark-jobs/ --region $AWS_REGION

echo "Spark jobs deployed successfully!"
