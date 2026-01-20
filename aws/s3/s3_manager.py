"""
AWS S3 utilities for handling file operations and data transfer
"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)


class S3Manager:
    """Manages S3 operations for ETL pipeline"""
    
    def __init__(self, region_name: str = "us-east-1"):
        """Initialize S3 client"""
        self.s3_client = boto3.client("s3", region_name=region_name)
        self.s3_resource = boto3.resource("s3", region_name=region_name)
    
    def upload_file(
        self,
        file_path: str,
        bucket: str,
        key: str
    ) -> bool:
        """
        Upload file to S3
        
        Args:
            file_path: Local file path
            bucket: S3 bucket name
            key: S3 object key
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.upload_file(file_path, bucket, key)
            logger.info(f"Uploaded {file_path} to s3://{bucket}/{key}")
            return True
        except ClientError as e:
            logger.error(f"Error uploading file: {e}")
            return False
    
    def download_file(
        self,
        bucket: str,
        key: str,
        file_path: str
    ) -> bool:
        """
        Download file from S3
        
        Args:
            bucket: S3 bucket name
            key: S3 object key
            file_path: Local file path to save
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.download_file(bucket, key, file_path)
            logger.info(f"Downloaded s3://{bucket}/{key} to {file_path}")
            return True
        except ClientError as e:
            logger.error(f"Error downloading file: {e}")
            return False
    
    def list_objects(
        self,
        bucket: str,
        prefix: str = ""
    ) -> List[str]:
        """
        List objects in S3 bucket with optional prefix
        
        Args:
            bucket: S3 bucket name
            prefix: S3 prefix filter
            
        Returns:
            List of object keys
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=bucket,
                Prefix=prefix
            )
            
            objects = []
            if "Contents" in response:
                objects = [obj["Key"] for obj in response["Contents"]]
            
            logger.info(f"Found {len(objects)} objects in s3://{bucket}/{prefix}")
            return objects
        except ClientError as e:
            logger.error(f"Error listing objects: {e}")
            return []
    
    def copy_object(
        self,
        source_bucket: str,
        source_key: str,
        dest_bucket: str,
        dest_key: str
    ) -> bool:
        """
        Copy object from one S3 location to another
        
        Args:
            source_bucket: Source bucket name
            source_key: Source object key
            dest_bucket: Destination bucket name
            dest_key: Destination object key
            
        Returns:
            True if successful, False otherwise
        """
        try:
            copy_source = {"Bucket": source_bucket, "Key": source_key}
            self.s3_client.copy_object(
                CopySource=copy_source,
                Bucket=dest_bucket,
                Key=dest_key
            )
            logger.info(
                f"Copied s3://{source_bucket}/{source_key} to "
                f"s3://{dest_bucket}/{dest_key}"
            )
            return True
        except ClientError as e:
            logger.error(f"Error copying object: {e}")
            return False
    
    def delete_object(self, bucket: str, key: str) -> bool:
        """
        Delete object from S3
        
        Args:
            bucket: S3 bucket name
            key: S3 object key
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.delete_object(Bucket=bucket, Key=key)
            logger.info(f"Deleted s3://{bucket}/{key}")
            return True
        except ClientError as e:
            logger.error(f"Error deleting object: {e}")
            return False
    
    def bucket_exists(self, bucket: str) -> bool:
        """
        Check if S3 bucket exists
        
        Args:
            bucket: S3 bucket name
            
        Returns:
            True if bucket exists, False otherwise
        """
        try:
            self.s3_resource.meta.client.head_bucket(Bucket=bucket)
            return True
        except ClientError:
            return False
