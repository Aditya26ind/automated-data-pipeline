"""
Common utilities for PySpark jobs
"""
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class SparkJobBase:
    """Base class for Spark jobs"""
    
    def __init__(self, app_name: str):
        """Initialize Spark session"""
        self.app_name = app_name
        self.spark = self._create_spark_session()
    
    def _create_spark_session(self) -> SparkSession:
        """Create Spark session"""
        return SparkSession.builder \
            .appName(self.app_name) \
            .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem") \
            .config("spark.hadoop.fs.s3a.aws.credentials.provider", 
                   "com.amazonaws.auth.DefaultAWSCredentialsProviderChain") \
            .getOrCreate()
    
    def read_csv(self, path: str, schema: Optional[StructType] = None) -> any:
        """
        Read CSV file from S3 or local
        
        Args:
            path: File path (s3a://, /local/path, etc.)
            schema: Optional schema
            
        Returns:
            DataFrame
        """
        try:
            df = self.spark.read.csv(path, header=True, schema=schema)
            logger.info(f"Read {df.count()} rows from {path}")
            return df
        except Exception as e:
            logger.error(f"Error reading CSV from {path}: {e}")
            raise
    
    def read_parquet(self, path: str) -> any:
        """
        Read Parquet file from S3 or local
        
        Args:
            path: File path
            
        Returns:
            DataFrame
        """
        try:
            df = self.spark.read.parquet(path)
            logger.info(f"Read {df.count()} rows from {path}")
            return df
        except Exception as e:
            logger.error(f"Error reading Parquet from {path}: {e}")
            raise
    
    def write_parquet(self, df: any, path: str, mode: str = "overwrite"):
        """
        Write DataFrame to Parquet
        
        Args:
            df: DataFrame to write
            path: Output path
            mode: Write mode (overwrite, append, ignore, error)
        """
        try:
            df.write.mode(mode).parquet(path)
            logger.info(f"Wrote {df.count()} rows to {path}")
        except Exception as e:
            logger.error(f"Error writing Parquet to {path}: {e}")
            raise
    
    def write_csv(self, df: any, path: str, mode: str = "overwrite"):
        """
        Write DataFrame to CSV
        
        Args:
            df: DataFrame to write
            path: Output path
            mode: Write mode
        """
        try:
            df.coalesce(1).write.mode(mode).csv(path, header=True)
            logger.info(f"Wrote {df.count()} rows to {path}")
        except Exception as e:
            logger.error(f"Error writing CSV to {path}: {e}")
            raise
    
    def stop(self):
        """Stop Spark session"""
        self.spark.stop()
        logger.info("Spark session stopped")
