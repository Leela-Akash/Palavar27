"""Professional PDF report generator for CloudStrike."""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class PDFReportGenerator:
    """Generate beautiful PDF security reports."""
    
    # Color scheme matching CloudStrike theme
    COLOR_PRIMARY = colors.HexColor('#00ffd5')
    COLOR_ACCENT = colors.HexColor('#ff3c7e')
    COLOR_CRITICAL = colors.HexColor('#ff3c7e')
    COLOR_WARNING = colors.HexColor('#ffa500')
    COLOR_SUCCESS = colors.HexColor('#00ff88')
    
    def __init__(self, filename: str):
        self.filename = filename
        self.doc = SimpleDocTemplate(filename, pagesize=letter,
                                     rightMargin=0.75*inch, leftMargin=0.75*inch,
                                     topMargin=1*inch, bottomMargin=0.75*inch)
        self.story = []
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=self.COLOR_PRIMARY,
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=self.COLOR_PRIMARY,
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=self.COLOR_ACCENT,
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            spaceAfter=6,
            leading=14
        ))
    
    def generate_report(self, result: dict):
        """Generate complete PDF report."""
        try:
            self.add_cover_page(result)
            self.add_executive_summary(result)
            self.add_risk_distribution(result)
            self.add_findings_section(result)
            self.add_attack_paths(result)
            self.add_remediation_section(result)
            
            self.doc.build(self.story, onFirstPage=self.add_page_number, 
                          onLaterPages=self.add_page_number)
            
            logger.info(f"PDF report generated: {self.filename}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to generate PDF: {e}")
            return False
    
    def add_cover_page(self, result: dict):
        """Add professional cover page."""
        title = Paragraph("⚡ CloudStrike", self.styles['CustomTitle'])
        self.story.append(title)
        
        subtitle = Paragraph("Cloud Security Assessment Report", self.styles['CustomBody'])
        subtitle.alignment = TA_CENTER
        self.story.append(subtitle)
        self.story.append(Spacer(1, 0.5*inch))
        
        timestamp = datetime.now().strftime("%B %d, %Y at %H:%M")
        risk = result.get('risk', {})
        
        metadata = [
            ['Report Date:', timestamp],
            ['Security Score:', f"{risk.get('security_score', 0)}/100"],
            ['Risk Level:', risk.get('risk_level', 'Unknown')],
            ['Total Findings:', str(len(result.get('findings', [])))],
            ['Attack Paths:', str(len(result.get('attacks', [])))]
        ]
        
        table = Table(metadata, colWidths=[2*inch, 3*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TEXTCOLOR', (0, 0), (0, -1), self.COLOR_PRIMARY),
        ]))
        
        self.story.append(table)
        self.story.append(PageBreak())
    
    def add_executive_summary(self, result: dict):
        """Add executive summary section."""
        self.story.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        risk = result.get('risk', {})
        findings = result.get('findings', [])
        
        summary_text = risk.get('summary', 'Security assessment completed.')
        self.story.append(Paragraph(summary_text, self.styles['CustomBody']))
        self.story.append(Spacer(1, 0.2*inch))
        
        critical = sum(1 for f in findings if f.get('severity') == 'Critical')
        high = sum(1 for f in findings if f.get('severity') == 'High')
        medium = sum(1 for f in findings if f.get('severity') == 'Medium')
        low = sum(1 for f in findings if f.get('severity') == 'Low')
        
        metrics_data = [
            ['Severity', 'Count', 'Percentage'],
            ['Critical', str(critical), f"{(critical/len(findings)*100) if findings else 0:.1f}%"],
            ['High', str(high), f"{(high/len(findings)*100) if findings else 0:.1f}%"],
            ['Medium', str(medium), f"{(medium/len(findings)*100) if findings else 0:.1f}%"],
            ['Low', str(low), f"{(low/len(findings)*100) if findings else 0:.1f}%"],
        ]
        
        metrics_table = Table(metrics_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_PRIMARY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        self.story.append(metrics_table)
        self.story.append(Spacer(1, 0.3*inch))
    
    def add_risk_distribution(self, result: dict):
        """Add risk distribution visualization."""
        self.story.append(Paragraph("Risk Distribution", self.styles['SectionHeader']))
        
        findings = result.get('findings', [])
        cloud_counts = {}
        for finding in findings:
            cloud = finding.get('cloud', 'Unknown')
            cloud_counts[cloud] = cloud_counts.get(cloud, 0) + 1
        
        if cloud_counts:
            cloud_data = [['Cloud Provider', 'Findings']]
            for cloud, count in cloud_counts.items():
                cloud_data.append([cloud, str(count)])
            
            cloud_table = Table(cloud_data, colWidths=[3*inch, 2*inch])
            cloud_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_ACCENT),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ]))
            
            self.story.append(cloud_table)
        
        self.story.append(Spacer(1, 0.3*inch))
    
    def add_findings_section(self, result: dict):
        """Add detailed findings section."""
        self.story.append(Paragraph("Security Findings", self.styles['SectionHeader']))
        
        findings = result.get('findings', [])
        
        if not findings:
            self.story.append(Paragraph("No security findings detected.", self.styles['CustomBody']))
            return
        
        for idx, finding in enumerate(findings, 1):
            severity = finding.get('severity', 'Unknown')
            title = finding.get('title', 'Unknown Issue')
            
            finding_title = f"{idx}. [{severity}] {title}"
            self.story.append(Paragraph(finding_title, self.styles['SubSection']))
            
            details = [
                ['Cloud:', finding.get('cloud', 'Unknown')],
                ['Resource:', finding.get('resource', 'N/A')],
                ['Impact:', finding.get('impact', 'Unknown')],
            ]
            
            details_table = Table(details, colWidths=[1.5*inch, 4.5*inch])
            details_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            self.story.append(details_table)
            
            desc = finding.get('description', 'No description available.')
            self.story.append(Paragraph(f"<b>Description:</b> {desc}", self.styles['CustomBody']))
            
            self.story.append(Spacer(1, 0.2*inch))
    
    def add_attack_paths(self, result: dict):
        """Add attack paths section."""
        self.story.append(PageBreak())
        self.story.append(Paragraph("Attack Simulation Paths", self.styles['SectionHeader']))
        
        attacks = result.get('attacks', [])
        
        if not attacks:
            self.story.append(Paragraph("No attack paths generated.", self.styles['CustomBody']))
            return
        
        for idx, attack in enumerate(attacks, 1):
            attack_title = f"{idx}. {attack.get('title', 'Unknown Attack')}"
            self.story.append(Paragraph(attack_title, self.styles['SubSection']))
            
            steps = attack.get('steps', [])
            if steps:
                self.story.append(Paragraph("<b>Attack Chain:</b>", self.styles['CustomBody']))
                for step_idx, step in enumerate(steps, 1):
                    self.story.append(Paragraph(f"  {step_idx}. {step}", self.styles['CustomBody']))
            
            impact = attack.get('impact', 'Unknown impact')
            self.story.append(Paragraph(f"<b>Impact:</b> {impact}", self.styles['CustomBody']))
            
            self.story.append(Spacer(1, 0.2*inch))
    
    def add_remediation_section(self, result: dict):
        """Add remediation section."""
        self.story.append(PageBreak())
        self.story.append(Paragraph("Remediation Guidance", self.styles['SectionHeader']))
        
        remediation = result.get('remediation', [])
        
        if not remediation:
            self.story.append(Paragraph("No remediation steps available.", self.styles['CustomBody']))
            return
        
        for idx, rem in enumerate(remediation, 1):
            rem_title = f"{idx}. {rem.get('title', 'Fix')}"
            self.story.append(Paragraph(rem_title, self.styles['SubSection']))
            
            cli = rem.get('cli_script', '')
            if cli:
                self.story.append(Paragraph("<b>CLI Command:</b>", self.styles['CustomBody']))
                self.story.append(Paragraph(f"<font name='Courier' size=8>{cli}</font>", 
                                          self.styles['CustomBody']))
            
            self.story.append(Spacer(1, 0.15*inch))
    
    def add_page_number(self, canvas, doc):
        """Add page numbers and footer."""
        canvas.saveState()
        
        canvas.setStrokeColorRGB(0, 1, 0.84)
        canvas.setLineWidth(2)
        canvas.line(0.75*inch, 0.5*inch, letter[0] - 0.75*inch, 0.5*inch)
        
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        canvas.setFont('Helvetica', 9)
        canvas.setFillColorRGB(0.5, 0.5, 0.5)
        canvas.drawRightString(letter[0] - 0.75*inch, 0.35*inch, text)
        canvas.drawString(0.75*inch, 0.35*inch, "⚡ CloudStrike Security Report")
        
        canvas.restoreState()
