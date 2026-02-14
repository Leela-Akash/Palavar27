"""Help dialog with keyboard shortcuts and tips."""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget, QScrollArea, QFrame
from PySide6.QtCore import Qt
import config


class HelpDialog(QDialog):
    """Help dialog showing keyboard shortcuts and tips."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("CloudStrike Help")
        self.setModal(True)
        self.setFixedSize(700, 600)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {config.COLOR_BACKGROUND};
            }}
        """)
        
        # Header
        header = QWidget()
        header.setStyleSheet(f"background-color: {config.COLOR_CARD}; border-bottom: 1px solid {config.COLOR_BORDER};")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(config.SPACING_XXL, config.SPACING_LG, config.SPACING_XXL, config.SPACING_LG)
        
        title = QLabel("⚡ CloudStrike Help")
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.clicked.connect(self.accept)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {config.COLOR_TEXT_DIM};
                border: none;
                font-size: 18pt;
            }}
            QPushButton:hover {{
                color: {config.COLOR_TEXT};
                background-color: {config.COLOR_BACKGROUND};
                border-radius: 4px;
            }}
        """)
        header_layout.addWidget(close_btn)
        
        layout.addWidget(header)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: transparent;")
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL)
        content_layout.setSpacing(config.SPACING_XL)
        
        # Keyboard Shortcuts section
        content_layout.addWidget(self.create_section_title("⌨️ Keyboard Shortcuts"))
        
        shortcuts = [
            ("Ctrl+1", "Navigate to Dashboard"),
            ("Ctrl+2", "Navigate to Cloud Setup"),
            ("Ctrl+3", "Navigate to Attack Paths"),
            ("Ctrl+4", "Navigate to Findings"),
            ("Ctrl+S", "Launch Security Scan"),
            ("Ctrl+E", "Export Report (JSON)"),
            ("F1", "Show/Hide Help"),
        ]
        
        for key, description in shortcuts:
            content_layout.addWidget(self.create_shortcut_row(key, description))
        
        # Quick Tips section
        content_layout.addWidget(self.create_section_title("💡 Quick Tips"))
        
        tips = [
            "Click on dashboard metric cards to see contextual information",
            "Use the right drawer for quick actions without leaving your current page",
            "Empty states provide direct links to start scanning",
            "Click on any finding in the table to see detailed remediation steps",
            "Export reports in JSON format for integration with other tools",
        ]
        
        for tip in tips:
            content_layout.addWidget(self.create_tip_row(tip))
        
        # Workflow section
        content_layout.addWidget(self.create_section_title("🔄 Typical Workflow"))
        
        workflow_steps = [
            "1. Connect your cloud account (AWS, Azure, or GCP)",
            "2. Launch a security scan to discover vulnerabilities",
            "3. Review attack paths to understand exploitation risks",
            "4. Examine detailed findings with severity levels",
            "5. Copy remediation scripts (CLI or Terraform)",
            "6. Export reports for compliance documentation",
        ]
        
        for step in workflow_steps:
            step_label = QLabel(step)
            step_label.setWordWrap(True)
            step_label.setStyleSheet(f"""
                color: {config.COLOR_TEXT};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
                padding: {config.SPACING_SM}px;
            """)
            content_layout.addWidget(step_label)
        
        content_layout.addStretch()
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
    
    def create_section_title(self, text: str) -> QLabel:
        """Create a section title label."""
        label = QLabel(text)
        label.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
            margin-top: {config.SPACING_MD}px;
        """)
        return label
    
    def create_shortcut_row(self, key: str, description: str) -> QWidget:
        """Create a keyboard shortcut row."""
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(config.SPACING_LG)
        
        # Key badge
        key_label = QLabel(key)
        key_label.setFixedWidth(120)
        key_label.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            background-color: {config.COLOR_CARD};
            font-family: {config.FONT_MONO};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            font-weight: 600;
            padding: {config.SPACING_SM}px {config.SPACING_MD}px;
            border: 1px solid {config.COLOR_BORDER};
            border-radius: 4px;
        """)
        row_layout.addWidget(key_label)
        
        # Description
        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
        """)
        row_layout.addWidget(desc_label)
        row_layout.addStretch()
        
        return row
    
    def create_tip_row(self, tip: str) -> QWidget:
        """Create a tip row."""
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(config.SPACING_MD)
        
        bullet = QLabel("•")
        bullet.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            font-size: {config.FONT_SIZE_HEADER}pt;
        """)
        row_layout.addWidget(bullet)
        
        tip_label = QLabel(tip)
        tip_label.setWordWrap(True)
        tip_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
        """)
        row_layout.addWidget(tip_label)
        
        return row
