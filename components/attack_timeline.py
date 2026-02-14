"""Attack Path Timeline Widget with MITRE ATT&CK mapping."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, QFrame
from PySide6.QtCore import Qt
import config


class AttackTimelineWidget(QWidget):
    """Timeline view of attack path with MITRE ATT&CK tactics."""
    
    def __init__(self, attack: dict):
        super().__init__()
        self.attack = attack
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(config.SPACING_LG)
        
        # Attack title
        title = QLabel(self.attack.get('name', 'Unknown Attack'))
        title.setWordWrap(True)
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        layout.addWidget(title)
        
        # Impact badge
        impact = self.attack.get('impact', 'Unknown')
        impact_label = QLabel(f"Impact: {impact}")
        impact_label.setStyleSheet(f"""
            color: {config.COLOR_CRITICAL};
            background-color: {config.COLOR_CRITICAL}22;
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 4px;
        """)
        layout.addWidget(impact_label, alignment=Qt.AlignLeft)
        
        # Timeline steps
        steps = self.attack.get('steps', [])
        mitre_tactics = ['Reconnaissance', 'Initial Access', 'Execution', 'Persistence', 'Privilege Escalation', 'Defense Evasion', 'Credential Access', 'Discovery', 'Lateral Movement', 'Collection', 'Exfiltration', 'Impact']
        
        for idx, step in enumerate(steps):
            step_widget = self.create_step_widget(idx + 1, step, mitre_tactics[idx % len(mitre_tactics)])
            layout.addWidget(step_widget)
        
        layout.addStretch()
    
    def create_step_widget(self, step_num: int, step_text: str, mitre_tactic: str) -> QWidget:
        widget = QWidget()
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border-left: 3px solid {config.COLOR_PRIMARY};
                border-radius: 4px;
            }}
        """)
        
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(config.SPACING_MD, config.SPACING_MD, config.SPACING_MD, config.SPACING_MD)
        layout.setSpacing(config.SPACING_SM)
        
        # Step header
        header_layout = QHBoxLayout()
        
        step_label = QLabel(f"Step {step_num}")
        step_label.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_MEDIUM}pt;
            font-weight: 700;
        """)
        header_layout.addWidget(step_label)
        
        header_layout.addStretch()
        
        # MITRE ATT&CK badge
        mitre_badge = QLabel(f"🎯 {mitre_tactic}")
        mitre_badge.setStyleSheet(f"""
            color: {config.COLOR_ACCENT};
            background-color: {config.COLOR_ACCENT}15;
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            padding: 2px 8px;
            border-radius: 3px;
        """)
        header_layout.addWidget(mitre_badge)
        
        layout.addLayout(header_layout)
        
        # Step description
        desc = QLabel(step_text)
        desc.setWordWrap(True)
        desc.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
        """)
        layout.addWidget(desc)
        
        return widget
