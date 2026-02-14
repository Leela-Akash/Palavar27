"""Advanced IAM security analyzer."""
import logging
from typing import List, Dict
from datetime import datetime, timezone
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class AdvancedIAMAnalyzer:
    """Advanced IAM security analysis and privilege detection."""
    
    @staticmethod
    def detect_shadow_admins(session) -> List[Dict]:
        """Detect users with admin-like permissions without explicit admin role."""
        findings = []
        
        try:
            iam = session.client('iam')
            users = iam.list_users()
            
            admin_actions = ['*', 'iam:*', 'ec2:*', 's3:*', 'rds:*']
            
            for user in users.get('Users', [])[:20]:  # Limit to 20 users
                username = user['UserName']
                is_explicit_admin = False
                has_admin_permissions = False
                
                # Check attached policies
                try:
                    attached = iam.list_attached_user_policies(UserName=username)
                    for policy in attached.get('AttachedPolicies', []):
                        policy_name = policy['PolicyName']
                        if 'Administrator' in policy_name:
                            is_explicit_admin = True
                            break
                        
                        # Check policy document for admin actions
                        try:
                            policy_arn = policy['PolicyArn']
                            policy_version = iam.get_policy(PolicyArn=policy_arn)
                            version_id = policy_version['Policy']['DefaultVersionId']
                            policy_doc = iam.get_policy_version(PolicyArn=policy_arn, VersionId=version_id)
                            
                            statements = policy_doc.get('PolicyVersion', {}).get('Document', {}).get('Statement', [])
                            for stmt in statements:
                                if stmt.get('Effect') == 'Allow':
                                    actions = stmt.get('Action', [])
                                    if isinstance(actions, str):
                                        actions = [actions]
                                    
                                    for action in actions:
                                        if action in admin_actions:
                                            has_admin_permissions = True
                                            break
                        except:
                            pass
                    
                    # Shadow admin detected
                    if has_admin_permissions and not is_explicit_admin:
                        findings.append({
                            'title': f'Shadow Admin Detected: {username}',
                            'severity': 'Critical',
                            'cloud': 'AWS',
                            'resource': username,
                            'description': f'User "{username}" has administrator-level permissions without explicit admin role.',
                            'impact': 'Hidden privileged access that may bypass security monitoring and auditing.',
                            'remediation': f'Review permissions for {username} and apply principle of least privilege.'
                        })
                
                except Exception as e:
                    logger.debug(f"Could not analyze user {username}: {e}")
        
        except Exception as e:
            logger.error(f"Failed to detect shadow admins: {e}")
        
        return findings
    
    @staticmethod
    def detect_unused_credentials(session) -> List[Dict]:
        """Detect IAM users with credentials unused for 90+ days."""
        findings = []
        
        try:
            iam = session.client('iam')
            users = iam.list_users()
            
            now = datetime.now(timezone.utc)
            inactive_threshold_days = 90
            
            for user in users.get('Users', [])[:20]:
                username = user['UserName']
                
                try:
                    # Check access keys
                    access_keys = iam.list_access_keys(UserName=username)
                    for key in access_keys.get('AccessKeyMetadata', []):
                        key_id = key['AccessKeyId']
                        
                        # Get last used info
                        try:
                            last_used = iam.get_access_key_last_used(AccessKeyId=key_id)
                            last_used_date = last_used.get('AccessKeyLastUsed', {}).get('LastUsedDate')
                            
                            if last_used_date:
                                days_inactive = (now - last_used_date).days
                                
                                if days_inactive > inactive_threshold_days:
                                    findings.append({
                                        'title': f'Unused Access Key: {username}',
                                        'severity': 'Medium',
                                        'cloud': 'AWS',
                                        'resource': f'{username} ({key_id})',
                                        'description': f'Access key for user "{username}" has not been used in {days_inactive} days.',
                                        'impact': 'Dormant credentials increase attack surface if compromised.',
                                        'remediation': f'Deactivate unused key: aws iam update-access-key --user-name {username} --access-key-id {key_id} --status Inactive'
                                    })
                            else:
                                # Never used
                                create_date = key.get('CreateDate')
                                if create_date:
                                    days_since_creation = (now - create_date).days
                                    if days_since_creation > 30:
                                        findings.append({
                                            'title': f'Never-Used Access Key: {username}',
                                            'severity': 'Low',
                                            'cloud': 'AWS',
                                            'resource': f'{username} ({key_id})',
                                            'description': f'Access key for "{username}" created {days_since_creation} days ago but never used.',
                                            'impact': 'Unnecessary credentials that could be compromised.',
                                            'remediation': f'Delete unused key: aws iam delete-access-key --user-name {username} --access-key-id {key_id}'
                                        })
                        except:
                            pass
                
                except Exception as e:
                    logger.debug(f"Could not check credentials for {username}: {e}")
        
        except Exception as e:
            logger.error(f"Failed to detect unused credentials: {e}")
        
        return findings
    
    @staticmethod
    def check_mfa_enforcement(session) -> List[Dict]:
        """Check for users without MFA enabled."""
        findings = []
        
        try:
            iam = session.client('iam')
            users = iam.list_users()
            
            users_without_mfa = []
            
            for user in users.get('Users', [])[:20]:
                username = user['UserName']
                
                try:
                    mfa_devices = iam.list_mfa_devices(UserName=username)
                    
                    if not mfa_devices.get('MFADevices'):
                        # Check if user has console access
                        try:
                            login_profile = iam.get_login_profile(UserName=username)
                            if login_profile:
                                users_without_mfa.append(username)
                        except ClientError:
                            # No console access, skip
                            pass
                
                except Exception as e:
                    logger.debug(f"Could not check MFA for {username}: {e}")
            
            if users_without_mfa:
                findings.append({
                    'title': f'Users Without MFA: {len(users_without_mfa)} found',
                    'severity': 'High',
                    'cloud': 'AWS',
                    'resource': ', '.join(users_without_mfa[:5]) + ('...' if len(users_without_mfa) > 5 else ''),
                    'description': f'{len(users_without_mfa)} IAM users have console access without MFA enabled.',
                    'impact': 'Account takeover risk if passwords are compromised.',
                    'remediation': 'Enforce MFA for all users with console access. Enable virtual MFA or hardware tokens.'
                })
        
        except Exception as e:
            logger.error(f"Failed to check MFA enforcement: {e}")
        
        return findings
    
    @staticmethod
    def check_root_account_usage(session) -> List[Dict]:
        """Check for root account usage."""
        findings = []
        
        try:
            iam = session.client('iam')
            
            # Check root account access keys
            try:
                summary = iam.get_account_summary()
                root_access_keys = summary.get('SummaryMap', {}).get('AccountAccessKeysPresent', 0)
                
                if root_access_keys > 0:
                    findings.append({
                        'title': 'Root Account Access Keys Exist',
                        'severity': 'Critical',
                        'cloud': 'AWS',
                        'resource': 'Root Account',
                        'description': 'Root account has active access keys.',
                        'impact': 'Root account compromise grants full account access with no restrictions.',
                        'remediation': 'Delete root access keys immediately and use IAM users instead.'
                    })
            except:
                pass
            
            # Check root MFA
            try:
                summary = iam.get_account_summary()
                root_mfa = summary.get('SummaryMap', {}).get('AccountMFAEnabled', 0)
                
                if root_mfa == 0:
                    findings.append({
                        'title': 'Root Account MFA Not Enabled',
                        'severity': 'Critical',
                        'cloud': 'AWS',
                        'resource': 'Root Account',
                        'description': 'Root account does not have MFA enabled.',
                        'impact': 'Root account vulnerable to password-based attacks.',
                        'remediation': 'Enable MFA for root account immediately via AWS Console.'
                    })
            except:
                pass
        
        except Exception as e:
            logger.error(f"Failed to check root account: {e}")
        
        return findings
    
    @staticmethod
    def check_cross_account_access(session) -> List[Dict]:
        """Check for risky cross-account access configurations."""
        findings = []
        
        try:
            iam = session.client('iam')
            roles = iam.list_roles()
            
            for role in roles.get('Roles', [])[:20]:
                role_name = role['RoleName']
                assume_policy = role.get('AssumeRolePolicyDocument', {})
                
                for statement in assume_policy.get('Statement', []):
                    if statement.get('Effect') == 'Allow':
                        principal = statement.get('Principal', {})
                        
                        # Check for wildcard principals
                        if principal.get('AWS') == '*':
                            findings.append({
                                'title': f'Overly Permissive Cross-Account Role: {role_name}',
                                'severity': 'Critical',
                                'cloud': 'AWS',
                                'resource': role_name,
                                'description': f'IAM role "{role_name}" can be assumed by any AWS account.',
                                'impact': 'Any AWS account can assume this role and access resources.',
                                'remediation': f'Restrict assume role policy to specific trusted accounts only.'
                            })
        
        except Exception as e:
            logger.error(f"Failed to check cross-account access: {e}")
        
        return findings
    
    @staticmethod
    def scan_iam_advanced(session) -> List[Dict]:
        """Run all advanced IAM security checks."""
        findings = []
        
        findings.extend(AdvancedIAMAnalyzer.detect_shadow_admins(session))
        findings.extend(AdvancedIAMAnalyzer.detect_unused_credentials(session))
        findings.extend(AdvancedIAMAnalyzer.check_mfa_enforcement(session))
        findings.extend(AdvancedIAMAnalyzer.check_root_account_usage(session))
        findings.extend(AdvancedIAMAnalyzer.check_cross_account_access(session))
        
        return findings
