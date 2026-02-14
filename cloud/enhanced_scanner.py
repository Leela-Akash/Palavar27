"""Enhanced misconfiguration detection engine."""
import logging
from typing import List, Dict
import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class EnhancedMisconfigurationScanner:
    """Advanced security misconfiguration detection."""
    
    @staticmethod
    def check_aws_security_groups(session) -> List[Dict]:
        """Check for insecure security group rules (open ports)."""
        findings = []
        
        try:
            ec2 = session.client('ec2')
            security_groups = ec2.describe_security_groups()
            
            dangerous_ports = {
                22: 'SSH',
                3389: 'RDP',
                3306: 'MySQL',
                5432: 'PostgreSQL',
                27017: 'MongoDB',
                6379: 'Redis',
                9200: 'Elasticsearch'
            }
            
            for sg in security_groups.get('SecurityGroups', []):
                sg_id = sg['GroupId']
                sg_name = sg.get('GroupName', 'Unknown')
                
                for rule in sg.get('IpPermissions', []):
                    from_port = rule.get('FromPort')
                    to_port = rule.get('ToPort')
                    
                    for ip_range in rule.get('IpRanges', []):
                        cidr = ip_range.get('CidrIp')
                        
                        if cidr == '0.0.0.0/0':
                            if from_port in dangerous_ports or to_port in dangerous_ports:
                                port = from_port or to_port
                                service = dangerous_ports.get(port, f'Port {port}')
                                
                                findings.append({
                                    'title': f'Open {service} Port to Internet',
                                    'severity': 'Critical',
                                    'cloud': 'AWS',
                                    'resource': f'{sg_name} ({sg_id})',
                                    'description': f'Security group allows {service} (port {port}) access from anywhere (0.0.0.0/0).',
                                    'impact': f'Attackers can attempt to brute-force {service} credentials or exploit vulnerabilities.',
                                    'remediation': f'Restrict access to specific IP ranges: aws ec2 revoke-security-group-ingress --group-id {sg_id} --protocol tcp --port {port} --cidr 0.0.0.0/0'
                                })
        
        except Exception as e:
            logger.error(f"Failed to check security groups: {e}")
        
        return findings
    
    @staticmethod
    def check_aws_rds_encryption(session) -> List[Dict]:
        """Check for unencrypted RDS databases."""
        findings = []
        
        try:
            rds = session.client('rds')
            databases = rds.describe_db_instances()
            
            for db in databases.get('DBInstances', []):
                db_id = db.get('DBInstanceIdentifier')
                
                if not db.get('StorageEncrypted'):
                    findings.append({
                        'title': f'Unencrypted RDS Database',
                        'severity': 'High',
                        'cloud': 'AWS',
                        'resource': db_id,
                        'description': f'RDS instance "{db_id}" does not have encryption at rest enabled.',
                        'impact': 'Database contents stored in plaintext, violating compliance requirements (HIPAA, PCI-DSS).',
                        'remediation': f'Create encrypted snapshot and restore to new encrypted instance. Cannot enable encryption on existing instance.'
                    })
                
                if db.get('PubliclyAccessible'):
                    findings.append({
                        'title': f'Publicly Accessible RDS Database',
                        'severity': 'Critical',
                        'cloud': 'AWS',
                        'resource': db_id,
                        'description': f'RDS instance "{db_id}" is publicly accessible from the internet.',
                        'impact': 'Database exposed to internet attacks, potential data breach.',
                        'remediation': f'Modify instance to disable public access: aws rds modify-db-instance --db-instance-identifier {db_id} --no-publicly-accessible'
                    })
        
        except Exception as e:
            logger.error(f"Failed to check RDS encryption: {e}")
        
        return findings
    
    @staticmethod
    def check_aws_ec2_instances(session) -> List[Dict]:
        """Check EC2 instance security configurations."""
        findings = []
        
        try:
            ec2 = session.client('ec2')
            instances = ec2.describe_instances()
            
            for reservation in instances.get('Reservations', []):
                for instance in reservation.get('Instances', []):
                    instance_id = instance.get('InstanceId')
                    state = instance.get('State', {}).get('Name')
                    
                    if state != 'running':
                        continue
                    
                    # Check for public IP
                    if instance.get('PublicIpAddress'):
                        findings.append({
                            'title': f'EC2 Instance with Public IP',
                            'severity': 'Medium',
                            'cloud': 'AWS',
                            'resource': instance_id,
                            'description': f'EC2 instance "{instance_id}" has a public IP address.',
                            'impact': 'Instance directly exposed to internet, increasing attack surface.',
                            'remediation': 'Use NAT Gateway or VPN for outbound connectivity instead of public IPs.'
                        })
                    
                    # Check for IMDSv1
                    metadata_options = instance.get('MetadataOptions', {})
                    if metadata_options.get('HttpTokens') != 'required':
                        findings.append({
                            'title': f'EC2 IMDSv1 Enabled',
                            'severity': 'High',
                            'cloud': 'AWS',
                            'resource': instance_id,
                            'description': f'EC2 instance "{instance_id}" allows IMDSv1 (insecure metadata service).',
                            'impact': 'SSRF attacks can steal IAM credentials from metadata service.',
                            'remediation': f'Require IMDSv2: aws ec2 modify-instance-metadata-options --instance-id {instance_id} --http-tokens required'
                        })
        
        except Exception as e:
            logger.error(f"Failed to check EC2 instances: {e}")
        
        return findings
    
    @staticmethod
    def check_aws_ebs_encryption(session) -> List[Dict]:
        """Check for unencrypted EBS volumes."""
        findings = []
        
        try:
            ec2 = session.client('ec2')
            volumes = ec2.describe_volumes()
            
            for volume in volumes.get('Volumes', []):
                volume_id = volume.get('VolumeId')
                
                if not volume.get('Encrypted'):
                    findings.append({
                        'title': f'Unencrypted EBS Volume',
                        'severity': 'High',
                        'cloud': 'AWS',
                        'resource': volume_id,
                        'description': f'EBS volume "{volume_id}" is not encrypted.',
                        'impact': 'Data at rest not protected, compliance violation.',
                        'remediation': f'Create encrypted snapshot and restore: aws ec2 create-snapshot --volume-id {volume_id} --encrypted'
                    })
        
        except Exception as e:
            logger.error(f"Failed to check EBS volumes: {e}")
        
        return findings
    
    @staticmethod
    def check_aws_iam_password_policy(session) -> List[Dict]:
        """Check IAM password policy strength."""
        findings = []
        
        try:
            iam = session.client('iam')
            
            try:
                policy = iam.get_account_password_policy()
                pwd_policy = policy.get('PasswordPolicy', {})
                
                if pwd_policy.get('MinimumPasswordLength', 0) < 14:
                    findings.append({
                        'title': 'Weak IAM Password Policy',
                        'severity': 'Medium',
                        'cloud': 'AWS',
                        'resource': 'IAM Password Policy',
                        'description': 'IAM password policy requires less than 14 characters.',
                        'impact': 'Weak passwords susceptible to brute-force attacks.',
                        'remediation': 'Update password policy: aws iam update-account-password-policy --minimum-password-length 14'
                    })
                
                if not pwd_policy.get('RequireSymbols') or not pwd_policy.get('RequireNumbers'):
                    findings.append({
                        'title': 'IAM Password Complexity Not Enforced',
                        'severity': 'Medium',
                        'cloud': 'AWS',
                        'resource': 'IAM Password Policy',
                        'description': 'IAM password policy does not require symbols and numbers.',
                        'impact': 'Passwords may be easily guessable.',
                        'remediation': 'Enable complexity requirements: aws iam update-account-password-policy --require-symbols --require-numbers'
                    })
            
            except ClientError:
                findings.append({
                    'title': 'No IAM Password Policy',
                    'severity': 'High',
                    'cloud': 'AWS',
                    'resource': 'IAM',
                    'description': 'No IAM password policy is configured.',
                    'impact': 'Users can set weak passwords.',
                    'remediation': 'Create password policy: aws iam update-account-password-policy --minimum-password-length 14 --require-symbols --require-numbers'
                })
        
        except Exception as e:
            logger.error(f"Failed to check IAM password policy: {e}")
        
        return findings
    
    @staticmethod
    def scan_aws_enhanced(session) -> List[Dict]:
        """Run all enhanced AWS security checks."""
        findings = []
        
        findings.extend(EnhancedMisconfigurationScanner.check_aws_security_groups(session))
        findings.extend(EnhancedMisconfigurationScanner.check_aws_rds_encryption(session))
        findings.extend(EnhancedMisconfigurationScanner.check_aws_ec2_instances(session))
        findings.extend(EnhancedMisconfigurationScanner.check_aws_ebs_encryption(session))
        findings.extend(EnhancedMisconfigurationScanner.check_aws_iam_password_policy(session))
        
        return findings
