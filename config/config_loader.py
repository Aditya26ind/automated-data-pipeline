"""
Main configuration loader for the ETL pipeline
"""
import json
import os
from typing import Dict, Any
from pathlib import Path

class ConfigLoader:
    """Loads and manages project configuration"""
    
    def __init__(self, config_file: str = "config/aws_config.json"):
        """Load configuration from JSON file"""
        config_path = Path(config_file)
        
        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_file}")
        
        with open(config_path, 'r') as f:
            self.config = json.load(f)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports nested keys with dots)"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        
        return value
    
    def get_aws_region(self) -> str:
        """Get AWS region"""
        return os.environ.get("AWS_REGION") or self.get("aws_region")
    
    def get_s3_config(self) -> Dict[str, Any]:
        """Get S3 configuration"""
        return self.get("s3_config", {})
    
    def get_emr_config(self) -> Dict[str, Any]:
        """Get EMR configuration"""
        return self.get("emr_config", {})
    
    def get_spark_config(self) -> Dict[str, Any]:
        """Get Spark configuration"""
        return self.get("spark_config", {})
    
    def get_airflow_config(self) -> Dict[str, Any]:
        """Get Airflow configuration"""
        return self.get("airflow_config", {})


# Create global config instance
config = ConfigLoader()
