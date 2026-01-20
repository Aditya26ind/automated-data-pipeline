"""
Example script to test EMR operations
"""
import sys
sys.path.insert(0, '/opt/aws')

from aws.emr.emr_manager import EMRManager

# Initialize EMR manager
emr = EMRManager(region_name="us-east-1")

# Example: Create cluster
# cluster_id = emr.create_cluster(
#     cluster_name="test-cluster",
#     instance_count=3,
#     master_instance_type="m5.xlarge",
#     slave_instance_type="m5.xlarge",
#     log_uri="s3://your-bucket/logs/"
# )
# print(f"Created cluster: {cluster_id}")

# Example: Add step to existing cluster
# emr.add_step(
#     cluster_id="j-XXXXX",
#     step_name="test-step",
#     spark_submit_arguments="--deploy-mode cluster /path/to/job.py input output"
# )

# Example: Check cluster status
# status = emr.get_cluster_status("j-XXXXX")
# print(f"Cluster status: {status}")

# Example: Terminate cluster
# emr.terminate_cluster("j-XXXXX")

print("EMR operations test completed!")
