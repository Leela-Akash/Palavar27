"""Compliance framework auto-mapping engine."""
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class ComplianceMapper:
    """Maps security findings to compliance framework controls."""
    
    # Compliance framework mappings
    COMPLIANCE_MAPPINGS = {
        'SOC2': {
            'CC6.1': {
                'name': 'Logical and Physical Access Controls',
                'keywords': ['cloudtrail', 'logging', 'audit', 'access'],
                'controls': ['CloudTrail enabled', 'Access logging', 'Audit trails']
            },
            'CC6.6': {
                'name': 'Logical Access - Authentication',
                'keywords': ['mfa', 'password', 'authentication', 'credentials'],
                'controls': ['MFA enforcement', 'Strong passwords', 'Multi-factor authentication']
            },
            'CC6.7': {
                'name': 'Logical Access - Restriction',
                'keywords': ['iam', 'permission', 'role', 'policy', 'privilege'],
                'controls': ['Least privilege', 'Role-based access', 'Permission boundaries']
            },
            'CC7.2': {
                'name': 'System Monitoring',
                'keywords': ['monitoring', 'alert', 'detection', 'logging'],
                'controls': ['Security monitoring', 'Intrusion detection', 'Log analysis']
            },
            'CC6.8': {
                'name': 'Data Encryption',
                'keywords': ['encrypt', 'tls', 'ssl', 'https'],
                'controls': ['Encryption at rest', 'Encryption in transit', 'TLS/SSL']
            }
        },
        'HIPAA': {
            '164.308(a)(1)': {
                'name': 'Security Management Process',
                'keywords': ['risk', 'vulnerability', 'security', 'assessment'],
                'controls': ['Risk analysis', 'Risk management', 'Security assessments']
            },
            '164.308(a)(3)': {
                'name': 'Workforce Security',
                'keywords': ['access', 'authorization', 'user', 'employee'],
                'controls': ['Access authorization', 'Workforce clearance', 'Termination procedures']
            },
            '164.308(a)(4)': {
                'name': 'Information Access Management',
                'keywords': ['access', 'permission', 'authorization', 'role'],
                'controls': ['Access controls', 'Unique user identification', 'Emergency access']
            },
            '164.312(a)(1)': {
                'name': 'Access Control',
                'keywords': ['access', 'authentication', 'authorization', 'unique'],
                'controls': ['Unique user IDs', 'Emergency access', 'Automatic logoff']
            },
            '164.312(a)(2)(iv)': {
                'name': 'Encryption and Decryption',
                'keywords': ['encrypt', 'decrypt', 'cipher', 'tls'],
                'controls': ['Data encryption', 'Encryption mechanisms', 'Cryptographic controls']
            },
            '164.312(b)': {
                'name': 'Audit Controls',
                'keywords': ['audit', 'log', 'monitoring', 'trail'],
                'controls': ['Audit logging', 'Activity monitoring', 'Audit trails']
            }
        },
        'PCI-DSS': {
            '1.1': {
                'name': 'Firewall Configuration Standards',
                'keywords': ['firewall', 'security group', 'network', 'port'],
                'controls': ['Firewall rules', 'Network segmentation', 'Port restrictions']
            },
            '2.1': {
                'name': 'Default Passwords',
                'keywords': ['password', 'default', 'credential', 'authentication'],
                'controls': ['Change default passwords', 'Strong authentication', 'Password policies']
            },
            '2.2': {
                'name': 'Configuration Standards',
                'keywords': ['configuration', 'hardening', 'baseline', 'standard'],
                'controls': ['System hardening', 'Configuration baselines', 'Security standards']
            },
            '3.4': {
                'name': 'Cryptography',
                'keywords': ['encrypt', 'crypto', 'cipher', 'key'],
                'controls': ['Strong cryptography', 'Encryption keys', 'Data protection']
            },
            '8.1': {
                'name': 'User Identification',
                'keywords': ['user', 'identification', 'unique', 'id'],
                'controls': ['Unique user IDs', 'User identification', 'Account management']
            },
            '8.2': {
                'name': 'User Authentication',
                'keywords': ['authentication', 'mfa', 'password', 'multi-factor'],
                'controls': ['Multi-factor authentication', 'Strong passwords', 'Authentication controls']
            },
            '10.1': {
                'name': 'Audit Trails',
                'keywords': ['audit', 'log', 'trail', 'monitoring'],
                'controls': ['Audit logging', 'Log retention', 'Activity monitoring']
            }
        },
        'CIS': {
            '1.1': {
                'name': 'Maintain Inventory',
                'keywords': ['inventory', 'asset', 'resource', 'discovery'],
                'controls': ['Asset inventory', 'Resource tracking', 'Configuration management']
            },
            '1.4': {
                'name': 'Secure Configuration',
                'keywords': ['configuration', 'baseline', 'hardening', 'secure'],
                'controls': ['Secure configurations', 'Hardening standards', 'Configuration baselines']
            },
            '3.3': {
                'name': 'Data Protection',
                'keywords': ['encrypt', 'data', 'protection', 'sensitive'],
                'controls': ['Data encryption', 'Data classification', 'Data protection']
            },
            '4.1': {
                'name': 'Secure Configuration for Network Devices',
                'keywords': ['network', 'firewall', 'security group', 'port'],
                'controls': ['Network security', 'Firewall rules', 'Network segmentation']
            },
            '5.1': {
                'name': 'Account Management',
                'keywords': ['account', 'user', 'access', 'privilege'],
                'controls': ['Account lifecycle', 'Access management', 'Privilege management']
            },
            '6.2': {
                'name': 'Audit Log Management',
                'keywords': ['audit', 'log', 'logging', 'monitoring'],
                'controls': ['Centralized logging', 'Log retention', 'Log analysis']
            },
            '16.1': {
                'name': 'Account Monitoring',
                'keywords': ['monitoring', 'detection', 'alert', 'anomaly'],
                'controls': ['Security monitoring', 'Anomaly detection', 'Alert management']
            }
        }
    }
    
    @staticmethod
    def map_findings_to_compliance(findings: List[Dict]) -> Dict:
        """Map security findings to compliance frameworks."""
        compliance_results = {
            'SOC2': {'controls': {}, 'coverage': 0, 'violations': []},
            'HIPAA': {'controls': {}, 'coverage': 0, 'violations': []},
            'PCI-DSS': {'controls': {}, 'coverage': 0, 'violations': []},
            'CIS': {'controls': {}, 'coverage': 0, 'violations': []}
        }
        
        for framework, mappings in ComplianceMapper.COMPLIANCE_MAPPINGS.items():
            for control_id, control_info in mappings.items():
                control_name = control_info['name']
                keywords = control_info['keywords']
                
                # Check if any findings relate to this control
                related_findings = []
                for finding in findings:
                    finding_text = (
                        finding.get('title', '') + ' ' +
                        finding.get('description', '') + ' ' +
                        finding.get('remediation', '')
                    ).lower()
                    
                    if any(keyword in finding_text for keyword in keywords):
                        related_findings.append(finding)
                
                # Determine control status
                if related_findings:
                    status = 'non-compliant'
                    compliance_results[framework]['violations'].append({
                        'control_id': control_id,
                        'control_name': control_name,
                        'findings': related_findings,
                        'severity': max(
                            (ComplianceMapper._severity_to_score(f.get('severity', 'Low'))
                             for f in related_findings),
                            default=0
                        )
                    })
                else:
                    status = 'compliant'
                
                compliance_results[framework]['controls'][control_id] = {
                    'name': control_name,
                    'status': status,
                    'findings_count': len(related_findings)
                }
            
            # Calculate coverage percentage
            total_controls = len(mappings)
            compliant_controls = sum(
                1 for c in compliance_results[framework]['controls'].values()
                if c['status'] == 'compliant'
            )
            compliance_results[framework]['coverage'] = int(
                (compliant_controls / total_controls * 100) if total_controls > 0 else 0
            )
        
        return compliance_results
    
    @staticmethod
    def _severity_to_score(severity: str) -> int:
        """Convert severity to numeric score."""
        severity_map = {
            'Critical': 4,
            'High': 3,
            'Medium': 2,
            'Low': 1,
            'Info': 0
        }
        return severity_map.get(severity, 0)
    
    @staticmethod
    def generate_compliance_report(compliance_results: Dict) -> str:
        """Generate human-readable compliance report."""
        report = []
        report.append("=" * 60)
        report.append("COMPLIANCE FRAMEWORK ASSESSMENT")
        report.append("=" * 60)
        report.append("")
        
        for framework, results in compliance_results.items():
            coverage = results['coverage']
            violations = results['violations']
            
            report.append(f"\n{framework}")
            report.append("-" * 60)
            report.append(f"Compliance Coverage: {coverage}%")
            report.append(f"Total Violations: {len(violations)}")
            report.append("")
            
            if violations:
                report.append("Non-Compliant Controls:")
                for violation in violations[:5]:  # Show top 5
                    report.append(f"  • {violation['control_id']}: {violation['control_name']}")
                    report.append(f"    Findings: {violation['findings_count']}")
                if len(violations) > 5:
                    report.append(f"  ... and {len(violations) - 5} more")
            else:
                report.append("✓ All controls compliant")
            
            report.append("")
        
        return "\n".join(report)
    
    @staticmethod
    def get_framework_summary(compliance_results: Dict) -> Dict:
        """Get summary statistics for all frameworks."""
        summary = {}
        
        for framework, results in compliance_results.items():
            summary[framework] = {
                'coverage': results['coverage'],
                'total_controls': len(results['controls']),
                'compliant_controls': sum(
                    1 for c in results['controls'].values()
                    if c['status'] == 'compliant'
                ),
                'violations': len(results['violations']),
                'critical_violations': sum(
                    1 for v in results['violations']
                    if v['severity'] >= 3
                )
            }
        
        return summary
