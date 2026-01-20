"""
Utility module for ETL operations
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates data quality and integrity"""
    
    @staticmethod
    def validate_required_columns(df, required_columns: List[str]) -> bool:
        """Check if DataFrame has all required columns"""
        missing = set(required_columns) - set(df.columns)
        if missing:
            logger.error(f"Missing required columns: {missing}")
            return False
        return True
    
    @staticmethod
    def validate_non_null_columns(df, columns: List[str]) -> bool:
        """Check if specified columns have no null values"""
        for col in columns:
            null_count = df.filter(df[col].isNull()).count()
            if null_count > 0:
                logger.warning(f"Column '{col}' has {null_count} null values")
                return False
        return True
    
    @staticmethod
    def validate_data_types(df, type_mapping: Dict[str, str]) -> bool:
        """Validate column data types"""
        schema_dict = {f.name: str(f.dataType) for f in df.schema.fields}
        for col, expected_type in type_mapping.items():
            if col not in schema_dict:
                logger.error(f"Column '{col}' not found")
                return False
            if schema_dict[col] != expected_type:
                logger.error(f"Column '{col}' type mismatch: {schema_dict[col]} vs {expected_type}")
                return False
        return True


class DataTransformer:
    """Common data transformation operations"""
    
    @staticmethod
    def add_audit_columns(df, source: str = "unknown"):
        """Add audit tracking columns"""
        from pyspark.sql.functions import current_timestamp, lit
        
        return df \
            .withColumn("load_timestamp", current_timestamp()) \
            .withColumn("source", lit(source)) \
            .withColumn("version", lit("1.0"))
    
    @staticmethod
    def standardize_column_names(df):
        """Convert column names to lowercase and replace spaces with underscores"""
        from pyspark.sql.functions import col
        
        for old_name in df.columns:
            new_name = old_name.lower().replace(" ", "_").replace("-", "_")
            df = df.withColumnRenamed(old_name, new_name)
        return df
    
    @staticmethod
    def remove_duplicates(df, subset: Optional[List[str]] = None):
        """Remove duplicate rows"""
        if subset:
            return df.dropDuplicates(subset)
        return df.dropDuplicates()


class FileUtils:
    """File and path utilities"""
    
    @staticmethod
    def get_s3_path(bucket: str, prefix: str, filename: str) -> str:
        """Construct S3 path"""
        return f"s3a://{bucket}/{prefix.rstrip('/')}/{filename.lstrip('/')}"
    
    @staticmethod
    def add_timestamp_to_filename(filename: str) -> str:
        """Add timestamp to filename"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        name, ext = filename.rsplit(".", 1) if "." in filename else (filename, "")
        if ext:
            return f"{name}_{timestamp}.{ext}"
        return f"{name}_{timestamp}"
    
    @staticmethod
    def create_partition_path(base_path: str, partition_cols: Dict[str, str]) -> str:
        """Create partitioned path for S3"""
        partitions = "/".join([f"{k}={v}" for k, v in partition_cols.items()])
        return f"{base_path.rstrip('/')}/{partitions}"


class MetricsCollector:
    """Collects job execution metrics"""
    
    def __init__(self, job_name: str):
        self.job_name = job_name
        self.metrics = {
            "job_name": job_name,
            "start_time": datetime.now().isoformat(),
            "rows_processed": 0,
            "rows_failed": 0,
            "duration_seconds": 0
        }
    
    def record_rows(self, processed: int, failed: int = 0):
        """Record rows processed"""
        self.metrics["rows_processed"] = processed
        self.metrics["rows_failed"] = failed
    
    def finalize(self):
        """Complete metrics collection"""
        start = datetime.fromisoformat(self.metrics["start_time"])
        self.metrics["end_time"] = datetime.now().isoformat()
        self.metrics["duration_seconds"] = (datetime.now() - start).total_seconds()
        return self.metrics
    
    def to_json(self) -> str:
        """Convert metrics to JSON"""
        return json.dumps(self.metrics, indent=2)
    
    def log(self):
        """Log metrics"""
        logger.info(f"Job Metrics: {self.to_json()}")
