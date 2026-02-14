"""Multi-cloud asset inventory - discovers all resources across AWS, Azure, and GCP."""
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


class AssetInventory:
    """Discovers and catalogs cloud assets across multiple providers."""
    
    @staticmethod
    def discover_aws_assets(credentials: dict) -> Dict[str, List]:
        """Discover AWS assets."""
        try:
            import boto3
            
            assets = {
                'compute': [],
                'storage': [],
                'databases': [],
                'networks': [],
                'serverless': []
            }
            
            # EC2 Instances
            try:
                ec2 = boto3.client('ec2',
                    aws_access_key_id=credentials.get('access_key'),
                    aws_secret_access_key=credentials.get('secret_key'),
                    region_name=credentials.get('region', 'us-east-1'))
                
                instances = ec2.describe_instances()
                for reservation in instances.get('Reservations', []):
                    for instance in reservation.get('Instances', []):
                        assets['compute'].append({
                            'type': 'EC2 Instance',
                            'id': instance.get('InstanceId'),
                            'state': instance.get('State', {}).get('Name'),
                            'instance_type': instance.get('InstanceType'),
                            'public_ip': instance.get('PublicIpAddress'),
                            'private_ip': instance.get('PrivateIpAddress')
                        })
            except Exception as e:
                logger.warning(f"Failed to discover EC2 instances: {e}")
            
            # S3 Buckets (already discovered in scanner)
            try:
                s3 = boto3.client('s3',
                    aws_access_key_id=credentials.get('access_key'),
                    aws_secret_access_key=credentials.get('secret_key'))
                
                buckets = s3.list_buckets()
                for bucket in buckets.get('Buckets', []):
                    assets['storage'].append({
                        'type': 'S3 Bucket',
                        'name': bucket['Name'],
                        'created': str(bucket.get('CreationDate'))
                    })
            except Exception as e:
                logger.warning(f"Failed to discover S3 buckets: {e}")
            
            # RDS Databases
            try:
                rds = boto3.client('rds',
                    aws_access_key_id=credentials.get('access_key'),
                    aws_secret_access_key=credentials.get('secret_key'),
                    region_name=credentials.get('region', 'us-east-1'))
                
                databases = rds.describe_db_instances()
                for db in databases.get('DBInstances', []):
                    assets['databases'].append({
                        'type': 'RDS Instance',
                        'id': db.get('DBInstanceIdentifier'),
                        'engine': db.get('Engine'),
                        'status': db.get('DBInstanceStatus'),
                        'public': db.get('PubliclyAccessible')
                    })
            except Exception as e:
                logger.warning(f"Failed to discover RDS instances: {e}")
            
            # VPCs
            try:
                vpcs = ec2.describe_vpcs()
                for vpc in vpcs.get('Vpcs', []):
                    assets['networks'].append({
                        'type': 'VPC',
                        'id': vpc.get('VpcId'),
                        'cidr': vpc.get('CidrBlock'),
                        'default': vpc.get('IsDefault')
                    })
            except Exception as e:
                logger.warning(f"Failed to discover VPCs: {e}")
            
            # Lambda Functions
            try:
                lambda_client = boto3.client('lambda',
                    aws_access_key_id=credentials.get('access_key'),
                    aws_secret_access_key=credentials.get('secret_key'),
                    region_name=credentials.get('region', 'us-east-1'))
                
                functions = lambda_client.list_functions()
                for func in functions.get('Functions', []):
                    assets['serverless'].append({
                        'type': 'Lambda Function',
                        'name': func.get('FunctionName'),
                        'runtime': func.get('Runtime'),
                        'memory': func.get('MemorySize')
                    })
            except Exception as e:
                logger.warning(f"Failed to discover Lambda functions: {e}")
            
            logger.info(f"AWS asset discovery: {sum(len(v) for v in assets.values())} total assets")
            return assets
            
        except Exception as e:
            logger.error(f"AWS asset discovery failed: {e}")
            return {}
    
    @staticmethod
    def discover_azure_assets(credentials: dict) -> Dict[str, List]:
        """Discover Azure assets."""
        try:
            from azure.identity import ClientSecretCredential
            from azure.mgmt.compute import ComputeManagementClient
            from azure.mgmt.storage import StorageManagementClient
            from azure.mgmt.sql import SqlManagementClient
            from azure.mgmt.network import NetworkManagementClient
            
            assets = {
                'compute': [],
                'storage': [],
                'databases': [],
                'networks': [],
                'serverless': []
            }
            
            credential = ClientSecretCredential(
                tenant_id=credentials.get('tenant_id'),
                client_id=credentials.get('client_id'),
                client_secret=credentials.get('client_secret')
            )
            
            # Get subscription ID (use first available)
            from azure.mgmt.resource import SubscriptionClient
            subscription_client = SubscriptionClient(credential)
            subscriptions = list(subscription_client.subscriptions.list())
            if not subscriptions:
                return assets
            subscription_id = subscriptions[0].subscription_id
            
            # Virtual Machines
            try:
                compute_client = ComputeManagementClient(credential, subscription_id)
                vms = compute_client.virtual_machines.list_all()
                for vm in vms:
                    assets['compute'].append({
                        'type': 'Virtual Machine',
                        'name': vm.name,
                        'location': vm.location,
                        'vm_size': vm.hardware_profile.vm_size if vm.hardware_profile else None
                    })
            except Exception as e:
                logger.warning(f"Failed to discover Azure VMs: {e}")
            
            # Storage Accounts (already discovered in scanner)
            try:
                storage_client = StorageManagementClient(credential, subscription_id)
                accounts = storage_client.storage_accounts.list()
                for account in accounts:
                    assets['storage'].append({
                        'type': 'Storage Account',
                        'name': account.name,
                        'location': account.location,
                        'sku': account.sku.name if account.sku else None
                    })
            except Exception as e:
                logger.warning(f"Failed to discover Azure storage: {e}")
            
            # SQL Databases
            try:
                sql_client = SqlManagementClient(credential, subscription_id)
                servers = sql_client.servers.list()
                for server in servers:
                    assets['databases'].append({
                        'type': 'SQL Server',
                        'name': server.name,
                        'location': server.location,
                        'version': server.version
                    })
            except Exception as e:
                logger.warning(f"Failed to discover Azure SQL: {e}")
            
            # Virtual Networks
            try:
                network_client = NetworkManagementClient(credential, subscription_id)
                vnets = network_client.virtual_networks.list_all()
                for vnet in vnets:
                    assets['networks'].append({
                        'type': 'Virtual Network',
                        'name': vnet.name,
                        'location': vnet.location,
                        'address_space': vnet.address_space.address_prefixes if vnet.address_space else []
                    })
            except Exception as e:
                logger.warning(f"Failed to discover Azure VNets: {e}")
            
            logger.info(f"Azure asset discovery: {sum(len(v) for v in assets.values())} total assets")
            return assets
            
        except Exception as e:
            logger.error(f"Azure asset discovery failed: {e}")
            return {}
    
    @staticmethod
    def discover_gcp_assets(credentials: dict) -> Dict[str, List]:
        """Discover GCP assets."""
        try:
            from google.cloud import storage, compute_v1
            import os
            
            assets = {
                'compute': [],
                'storage': [],
                'databases': [],
                'networks': [],
                'serverless': []
            }
            
            # Set credentials
            service_account_path = credentials.get('service_account_path')
            if service_account_path and os.path.exists(service_account_path):
                os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = service_account_path
            
            project_id = credentials.get('project_id')
            
            # Compute Instances
            try:
                instances_client = compute_v1.InstancesClient()
                aggregated_list = instances_client.aggregated_list(project=project_id)
                for zone, response in aggregated_list:
                    if response.instances:
                        for instance in response.instances:
                            assets['compute'].append({
                                'type': 'Compute Instance',
                                'name': instance.name,
                                'zone': zone,
                                'machine_type': instance.machine_type.split('/')[-1] if instance.machine_type else None,
                                'status': instance.status
                            })
            except Exception as e:
                logger.warning(f"Failed to discover GCP instances: {e}")
            
            # GCS Buckets (already discovered in scanner)
            try:
                storage_client = storage.Client(project=project_id)
                buckets = storage_client.list_buckets()
                for bucket in buckets:
                    assets['storage'].append({
                        'type': 'GCS Bucket',
                        'name': bucket.name,
                        'location': bucket.location,
                        'storage_class': bucket.storage_class
                    })
            except Exception as e:
                logger.warning(f"Failed to discover GCS buckets: {e}")
            
            # VPC Networks
            try:
                networks_client = compute_v1.NetworksClient()
                networks = networks_client.list(project=project_id)
                for network in networks:
                    assets['networks'].append({
                        'type': 'VPC Network',
                        'name': network.name,
                        'auto_create_subnetworks': network.auto_create_subnetworks
                    })
            except Exception as e:
                logger.warning(f"Failed to discover GCP networks: {e}")
            
            logger.info(f"GCP asset discovery: {sum(len(v) for v in assets.values())} total assets")
            return assets
            
        except Exception as e:
            logger.error(f"GCP asset discovery failed: {e}")
            return {}
    
    @staticmethod
    def discover_all_assets(credentials: dict) -> Dict[str, Dict]:
        """Discover assets across all configured cloud providers."""
        all_assets = {}
        
        if credentials.get('aws', {}).get('access_key'):
            all_assets['AWS'] = AssetInventory.discover_aws_assets(credentials['aws'])
        
        if credentials.get('azure', {}).get('tenant_id'):
            all_assets['Azure'] = AssetInventory.discover_azure_assets(credentials['azure'])
        
        if credentials.get('gcp', {}).get('project_id'):
            all_assets['GCP'] = AssetInventory.discover_gcp_assets(credentials['gcp'])
        
        return all_assets
