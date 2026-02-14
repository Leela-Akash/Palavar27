"""Privilege escalation path detection and modeling."""
import logging
from typing import List, Dict, Set

logger = logging.getLogger(__name__)


class PrivilegeEscalationModeler:
    """Detects and models privilege escalation paths in cloud environments."""
    
    @staticmethod
    def analyze_aws_escalation_paths(session, findings: List[Dict]) -> List[Dict]:
        """Analyze AWS IAM for privilege escalation paths."""
        escalation_paths = []
        
        try:
            iam = session.client('iam')
            
            # Get all users and their permissions
            users = iam.list_users()
            
            for user in users.get('Users', [])[:15]:
                username = user['UserName']
                
                # Check for dangerous permission combinations
                escalation_vectors = PrivilegeEscalationModeler._check_aws_escalation_vectors(
                    iam, username
                )
                
                if escalation_vectors:
                    escalation_paths.append({
                        'title': f'Privilege Escalation Path: {username}',
                        'severity': 'Critical',
                        'cloud': 'AWS',
                        'resource': username,
                        'user': username,
                        'vectors': escalation_vectors,
                        'steps': PrivilegeEscalationModeler._generate_escalation_steps(escalation_vectors),
                        'impact': f'User "{username}" can escalate from current permissions to administrator access.',
                        'description': f'Detected {len(escalation_vectors)} privilege escalation vector(s) for user "{username}".',
                        'remediation': f'Remove dangerous permission combinations from {username}. Apply principle of least privilege.'
                    })
        
        except Exception as e:
            logger.error(f"Failed to analyze escalation paths: {e}")
        
        return escalation_paths
    
    @staticmethod
    def _check_aws_escalation_vectors(iam, username: str) -> List[Dict]:
        """Check for specific AWS privilege escalation vectors."""
        vectors = []
        user_permissions = set()
        
        try:
            # Get attached policies
            attached = iam.list_attached_user_policies(UserName=username)
            for policy in attached.get('AttachedPolicies', []):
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
                            user_permissions.update(actions)
                except:
                    pass
            
            # Check for escalation vectors
            
            # Vector 1: CreateAccessKey + AttachUserPolicy
            if 'iam:CreateAccessKey' in user_permissions and 'iam:AttachUserPolicy' in user_permissions:
                vectors.append({
                    'name': 'CreateAccessKey + AttachUserPolicy',
                    'technique': 'Create access key for self, attach admin policy',
                    'permissions': ['iam:CreateAccessKey', 'iam:AttachUserPolicy'],
                    'risk': 'Critical'
                })
            
            # Vector 2: CreatePolicyVersion
            if 'iam:CreatePolicyVersion' in user_permissions:
                vectors.append({
                    'name': 'CreatePolicyVersion',
                    'technique': 'Modify existing policy to grant admin access',
                    'permissions': ['iam:CreatePolicyVersion'],
                    'risk': 'Critical'
                })
            
            # Vector 3: PassRole + CreateFunction
            if 'iam:PassRole' in user_permissions and 'lambda:CreateFunction' in user_permissions:
                vectors.append({
                    'name': 'PassRole + Lambda',
                    'technique': 'Create Lambda with privileged role, execute code',
                    'permissions': ['iam:PassRole', 'lambda:CreateFunction'],
                    'risk': 'High'
                })
            
            # Vector 4: UpdateAssumeRolePolicy
            if 'iam:UpdateAssumeRolePolicy' in user_permissions:
                vectors.append({
                    'name': 'UpdateAssumeRolePolicy',
                    'technique': 'Modify role trust policy to assume privileged role',
                    'permissions': ['iam:UpdateAssumeRolePolicy'],
                    'risk': 'Critical'
                })
            
            # Vector 5: PutUserPolicy
            if 'iam:PutUserPolicy' in user_permissions:
                vectors.append({
                    'name': 'PutUserPolicy',
                    'technique': 'Create inline policy with admin permissions',
                    'permissions': ['iam:PutUserPolicy'],
                    'risk': 'Critical'
                })
            
            # Vector 6: AddUserToGroup (if admin group exists)
            if 'iam:AddUserToGroup' in user_permissions:
                vectors.append({
                    'name': 'AddUserToGroup',
                    'technique': 'Add self to administrator group',
                    'permissions': ['iam:AddUserToGroup'],
                    'risk': 'High'
                })
            
            # Vector 7: SetDefaultPolicyVersion
            if 'iam:SetDefaultPolicyVersion' in user_permissions:
                vectors.append({
                    'name': 'SetDefaultPolicyVersion',
                    'technique': 'Activate previous policy version with higher privileges',
                    'permissions': ['iam:SetDefaultPolicyVersion'],
                    'risk': 'High'
                })
            
            # Vector 8: EC2 + PassRole (privilege escalation via EC2)
            if 'iam:PassRole' in user_permissions and 'ec2:RunInstances' in user_permissions:
                vectors.append({
                    'name': 'PassRole + EC2',
                    'technique': 'Launch EC2 with privileged role, access metadata',
                    'permissions': ['iam:PassRole', 'ec2:RunInstances'],
                    'risk': 'High'
                })
        
        except Exception as e:
            logger.debug(f"Error checking escalation vectors for {username}: {e}")
        
        return vectors
    
    @staticmethod
    def _generate_escalation_steps(vectors: List[Dict]) -> List[str]:
        """Generate step-by-step escalation instructions."""
        if not vectors:
            return []
        
        # Use the first (most critical) vector
        vector = vectors[0]
        name = vector['name']
        
        escalation_steps = {
            'CreateAccessKey + AttachUserPolicy': [
                'Enumerate current user permissions',
                'Create new access key for current user',
                'Attach AdministratorAccess policy to current user',
                'Use new access key with admin privileges',
                'Maintain persistent admin access'
            ],
            'CreatePolicyVersion': [
                'Identify managed policy attached to user',
                'Create new policy version with admin permissions',
                'Set new version as default',
                'Gain administrator access',
                'Cover tracks by reverting policy version'
            ],
            'PassRole + Lambda': [
                'Identify privileged IAM role',
                'Create Lambda function with privileged role',
                'Execute Lambda to access AWS services',
                'Exfiltrate credentials from Lambda environment',
                'Use stolen credentials for persistent access'
            ],
            'UpdateAssumeRolePolicy': [
                'Enumerate existing IAM roles',
                'Identify high-privilege role',
                'Update role trust policy to allow self',
                'Assume privileged role',
                'Execute actions with elevated permissions'
            ],
            'PutUserPolicy': [
                'Create inline policy document with admin permissions',
                'Attach inline policy to current user',
                'Verify admin access granted',
                'Execute privileged operations',
                'Optionally remove policy to hide activity'
            ],
            'AddUserToGroup': [
                'Enumerate IAM groups',
                'Identify administrator group',
                'Add current user to admin group',
                'Inherit group permissions',
                'Gain full account access'
            ],
            'SetDefaultPolicyVersion': [
                'List policy versions for attached policies',
                'Identify previous version with higher privileges',
                'Set privileged version as default',
                'Gain elevated permissions',
                'Revert to hide escalation'
            ],
            'PassRole + EC2': [
                'Identify privileged IAM role',
                'Launch EC2 instance with privileged role',
                'SSH into instance',
                'Query metadata service for role credentials',
                'Use stolen credentials outside EC2'
            ]
        }
        
        return escalation_steps.get(name, [
            'Exploit permission combination',
            'Escalate to higher privileges',
            'Gain administrator access',
            'Maintain persistent access'
        ])
    
    @staticmethod
    def generate_escalation_graph(escalation_paths: List[Dict]) -> Dict:
        """Generate graph data for privilege escalation visualization."""
        nodes = []
        edges = []
        
        for path in escalation_paths:
            user = path.get('user', 'Unknown')
            vectors = path.get('vectors', [])
            
            # User node
            nodes.append({
                'id': user,
                'label': user,
                'type': 'user',
                'privilege': 'low'
            })
            
            # Admin node
            admin_node = f'{user}_admin'
            nodes.append({
                'id': admin_node,
                'label': 'Administrator',
                'type': 'role',
                'privilege': 'high'
            })
            
            # Escalation edge
            for vector in vectors:
                edges.append({
                    'from': user,
                    'to': admin_node,
                    'label': vector['name'],
                    'risk': vector['risk']
                })
        
        return {
            'nodes': nodes,
            'edges': edges
        }
    
    @staticmethod
    def model_privilege_escalation(session, findings: List[Dict]) -> Dict:
        """Main entry point for privilege escalation modeling."""
        escalation_paths = []
        
        # AWS escalation analysis
        try:
            escalation_paths.extend(
                PrivilegeEscalationModeler.analyze_aws_escalation_paths(session, findings)
            )
        except:
            pass
        
        # Generate visualization graph
        graph = PrivilegeEscalationModeler.generate_escalation_graph(escalation_paths)
        
        return {
            'escalation_paths': escalation_paths,
            'graph': graph,
            'total_paths': len(escalation_paths)
        }
