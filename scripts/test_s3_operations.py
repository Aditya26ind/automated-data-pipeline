"""
Example script to test S3 operations
"""
import sys
sys.path.insert(0, '/opt/aws')

from aws.s3.s3_manager import S3Manager

# Initialize S3 manager
s3 = S3Manager(region_name="us-east-1")

# Example operations
bucket = "your-etl-bucket"

# List objects
objects = s3.list_objects(bucket, prefix="raw/")
print(f"Found objects: {objects}")

# Check if bucket exists
exists = s3.bucket_exists(bucket)
print(f"Bucket exists: {exists}")

# Upload a file
# s3.upload_file("local_file.csv", bucket, "raw/local_file.csv")

# Download a file
# s3.download_file(bucket, "raw/sample.csv", "local_sample.csv")

print("S3 operations test completed!")
