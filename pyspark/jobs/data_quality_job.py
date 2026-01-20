"""
Data quality check job for validating processed data
"""
import sys
import logging
from pyspark.sql.functions import col, count, when
from spark_base import SparkJobBase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataQualityJob(SparkJobBase):
    """
    Validates data quality on processed data
    """
    
    def __init__(self):
        super().__init__("Data-Quality-Job")
    
    def run(self, data_path: str, output_path: str):
        """
        Execute data quality checks
        
        Args:
            data_path: S3 path to data to validate
            output_path: S3 path to save quality report
        """
        try:
            logger.info(f"Starting data quality checks for: {data_path}")
            
            # Read data
            df = self.read_parquet(data_path)
            
            # Run quality checks
            quality_report = self.perform_quality_checks(df)
            
            # Save report
            self.spark.createDataFrame(quality_report).coalesce(1) \
                .write.mode("overwrite").json(output_path)
            
            logger.info(f"Quality report saved to {output_path}")
            
        except Exception as e:
            logger.error(f"Data quality job failed: {e}")
            raise
        finally:
            self.stop()
    
    def perform_quality_checks(self, df):
        """
        Perform various quality checks
        
        Args:
            df: DataFrame to check
            
        Returns:
            Dictionary with quality metrics
        """
        total_rows = df.count()
        
        # Check for nulls
        null_counts = {}
        for col_name in df.columns:
            null_count = df.filter(col(col_name).isNull()).count()
            null_counts[col_name] = {
                "null_count": int(null_count),
                "null_percentage": round((null_count / total_rows) * 100, 2)
            }
        
        # Check schema
        schema_info = {
            "column": col.name,
            "data_type": str(col.dataType)
        }
        
        report = {
            "total_rows": total_rows,
            "total_columns": len(df.columns),
            "null_analysis": null_counts,
            "schema": df.schema.simpleString()
        }
        
        logger.info(f"Quality Report: {report}")
        return [report]


if __name__ == "__main__":
    if len(sys.argv) != 3:
        logger.error("Usage: data_quality_job.py <data_path> <output_path>")
        sys.exit(1)
    
    data_path = sys.argv[1]
    output_path = sys.argv[2]
    
    job = DataQualityJob()
    job.run(data_path, output_path)
