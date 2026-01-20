"""
AWS EMR utilities for cluster and step management
"""
import boto3
from botocore.exceptions import ClientError
from typing import Optional, Dict, List
import logging
import time

logger = logging.getLogger(__name__)


class EMRManager:
    """Manages EMR cluster operations for Spark jobs"""
    
    def __init__(self, region_name: str = "us-east-1"):
        """Initialize EMR client"""
        self.emr_client = boto3.client("emr", region_name=region_name)
        self.region_name = region_name
    
    def create_cluster(
        self,
        cluster_name: str,
        instance_count: int = 3,
        master_instance_type: str = "m5.xlarge",
        slave_instance_type: str = "m5.xlarge",
        log_uri: str = "",
        applications: Optional[List[str]] = None
    ) -> Optional[str]:
        """
        Create EMR cluster
        
        Args:
            cluster_name: Name of the cluster
            instance_count: Total number of instances
            master_instance_type: Instance type for master node
            slave_instance_type: Instance type for slave nodes
            log_uri: S3 URI for logs
            applications: List of applications to install
            
        Returns:
            Cluster ID if successful, None otherwise
        """
        if applications is None:
            applications = ["Spark", "Hadoop"]
        
        try:
            response = self.emr_client.run_job_flow(
                Name=cluster_name,
                ReleaseLabel="emr-7.1.0",
                Applications=[{"Name": app} for app in applications],
                Instances={
                    "MasterInstanceType": master_instance_type,
                    "SlaveInstanceType": slave_instance_type,
                    "InstanceCount": instance_count,
                },
                LogUri=log_uri,
                ServiceRole="EMR_DefaultRole",
                JobFlowRole="EMR_EC2_DefaultRole",
                Steps=[],
            )
            
            cluster_id = response["JobFlowId"]
            logger.info(f"Created EMR cluster {cluster_name} with ID {cluster_id}")
            return cluster_id
        except ClientError as e:
            logger.error(f"Error creating EMR cluster: {e}")
            return None
    
    def add_step(
        self,
        cluster_id: str,
        step_name: str,
        spark_submit_arguments: str
    ) -> Optional[str]:
        """
        Add Spark step to EMR cluster
        
        Args:
            cluster_id: EMR cluster ID
            step_name: Name of the step
            spark_submit_arguments: Arguments for spark-submit
            
        Returns:
            Step ID if successful, None otherwise
        """
        try:
            response = self.emr_client.add_job_flow_steps(
                JobFlowId=cluster_id,
                Steps=[
                    {
                        "Name": step_name,
                        "ActionOnFailure": "TERMINATE_CLUSTER",
                        "HadoopJarStep": {
                            "Jar": "command-runner.jar",
                            "Args": ["spark-submit"] + spark_submit_arguments.split(),
                        },
                    }
                ],
            )
            
            step_id = response["StepIds"][0]
            logger.info(f"Added step {step_name} with ID {step_id}")
            return step_id
        except ClientError as e:
            logger.error(f"Error adding step: {e}")
            return None
    
    def wait_for_cluster(
        self,
        cluster_id: str,
        max_wait_time: int = 3600
    ) -> bool:
        """
        Wait for EMR cluster to be ready
        
        Args:
            cluster_id: EMR cluster ID
            max_wait_time: Maximum wait time in seconds
            
        Returns:
            True if cluster is ready, False if timeout
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            try:
                response = self.emr_client.describe_cluster(ClusterId=cluster_id)
                state = response["Cluster"]["Status"]["State"]
                
                if state == "WAITING":
                    logger.info(f"Cluster {cluster_id} is ready")
                    return True
                elif state in ["TERMINATING", "TERMINATED"]:
                    logger.error(f"Cluster {cluster_id} is {state}")
                    return False
                
                logger.info(f"Cluster {cluster_id} state: {state}")
                time.sleep(30)
            except ClientError as e:
                logger.error(f"Error checking cluster status: {e}")
                return False
        
        logger.error(f"Timeout waiting for cluster {cluster_id}")
        return False
    
    def terminate_cluster(self, cluster_id: str) -> bool:
        """
        Terminate EMR cluster
        
        Args:
            cluster_id: EMR cluster ID
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.emr_client.terminate_job_flows(JobFlowIds=[cluster_id])
            logger.info(f"Terminated cluster {cluster_id}")
            return True
        except ClientError as e:
            logger.error(f"Error terminating cluster: {e}")
            return False
    
    def get_cluster_status(self, cluster_id: str) -> Optional[str]:
        """
        Get EMR cluster status
        
        Args:
            cluster_id: EMR cluster ID
            
        Returns:
            Cluster status or None if error
        """
        try:
            response = self.emr_client.describe_cluster(ClusterId=cluster_id)
            return response["Cluster"]["Status"]["State"]
        except ClientError as e:
            logger.error(f"Error getting cluster status: {e}")
            return None
