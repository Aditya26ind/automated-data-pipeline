"""
ETL job for data ingestion from S3 and basic transformations
"""
import sys
import logging
from pyspark.sql.functions import col, to_timestamp, current_timestamp
from spark_base import SparkJobBase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ETLIngestJob(SparkJobBase):
    """
    Ingests data from S3, performs basic transformations,
    and saves processed data back to S3
    """
    
    def __init__(self):
        super().__init__("ETL-Ingest-Job")
    
    def run(self, input_path: str, output_path: str):
        """
        Execute ETL pipeline
        
        Args:
            input_path: S3 input path (e.g., s3a://bucket/raw/)
            output_path: S3 output path (e.g., s3a://bucket/processed/)
        """
        try:
            logger.info(f"Starting ETL job: {input_path} -> {output_path}")
            
            # Read input data
            df = self.read_csv(input_path)
            logger.info(f"Input data schema: {df.schema}")
            
            # Basic transformations
            df_transformed = self.transform_data(df)
            
            # Write output
            self.write_parquet(df_transformed, output_path)
            
            logger.info("ETL job completed successfully")
            
        except Exception as e:
            logger.error(f"ETL job failed: {e}")
            raise
        finally:
            self.stop()
    
    def transform_data(self, df):
        """
        Apply transformations to data
        
        Args:
            df: Input DataFrame
            
        Returns:
            Transformed DataFrame
        """
        # Remove null values
        df = df.dropna(how="all")
        
        # Add processing timestamp
        df = df.withColumn("processed_at", current_timestamp())
        
        # Remove duplicates
        df = df.dropDuplicates()
        
        logger.info(f"Transformed {df.count()} rows")
        return df


if __name__ == "__main__":
    if len(sys.argv) != 3:
        logger.error("Usage: etl_ingest_job.py <input_path> <output_path>")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    
    job = ETLIngestJob()
    job.run(input_path, output_path)
