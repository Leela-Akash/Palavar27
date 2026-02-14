"""Results summary modal dialog."""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QWidget, QGridLayout
from PySide6.QtCore import Qt, Signal
import config


class ResultsSummaryModal(QDialog):
    """Modal showing scan results summary with navigation options."""
    
    view_attacks_clicked = Signal()
    view_findings_clicked = Signal()
    
    def __init__(self, result: dict, parent=None):
        super().__init__(parent)
        self.result = result
        self.setWindowTitle("Scan Complete")
        self.setModal(True)
        self.setFixedSize(600, 450)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL)
        layout.setSpacing(config.SPACING_XL)
        
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {config.COLOR_BACKGROUND};
            }}
        """)
        
        # Success icon and title
        header_layout = QVBoxLayout()
        header_layout.setSpacing(config.SPACING_MD)
        
        icon = QLabel("✅")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet("font-size: 48pt;")
        header_layout.addWidget(icon)
        
        title = QLabel("Security Scan Complete!")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        header_layout.addWidget(title)
        
        subtitle = QLabel("Your cloud infrastructure has been analyzed")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
        """)
        header_layout.addWidget(subtitle)
        
        layout.addLayout(header_layout)
        
        # Summary metrics
        risk = self.result.get('risk', {})
        findings = self.result.get('findings', [])
        attacks = self.result.get('attacks', [])
        
        security_score = risk.get('security_score', 0)
        risk_level = risk.get('risk_level', 'Unknown')
        
        # Score color
        if security_score >= 80:
            score_color = config.COLOR_SUCCESS
        elif security_score >= 60:
            score_color = config.COLOR_WARNING
        else:
            score_color = config.COLOR_CRITICAL
        
        # Metrics grid
        metrics_card = QWidget()
        metrics_card.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
            }}
        """)
        metrics_layout = QGridLayout(metrics_card)
        metrics_layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        metrics_layout.setSpacing(config.SPACING_LG)
        
        # Security Score
        score_widget = self.create_metric("Security Score", f"{security_score}/100", score_color)
        metrics_layout.addWidget(score_widget, 0, 0)
        
        # Risk Level
        risk_colors = {
            "Low": config.COLOR_SUCCESS,
            "Medium": config.COLOR_WARNING,
            "High": config.COLOR_CRITICAL,
            "Critical": config.COLOR_CRITICAL
        }
        risk_color = risk_colors.get(risk_level, config.COLOR_TEXT)
        risk_widget = self.create_metric("Risk Level", risk_level, risk_color)
        metrics_layout.addWidget(risk_widget, 0, 1)
        
        # Findings
        findings_widget = self.create_metric("Findings", str(len(findings)), config.COLOR_ACCENT)
        metrics_layout.addWidget(findings_widget, 1, 0)
        
        # Attack Paths
        attacks_widget = self.create_metric("Attack Paths", str(len(attacks)), config.COLOR_CRITICAL)
        metrics_layout.addWidget(attacks_widget, 1, 1)
        
        layout.addWidget(metrics_card)
        
        # Action buttons
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(config.SPACING_MD)
        
        # Primary action
        if len(attacks) > 0:
            primary_btn = QPushButton(f"⚔️  View {len(attacks)} Attack Path{'s' if len(attacks) != 1 else ''}")
            primary_btn.clicked.connect(self.on_view_attacks)
        else:
            primary_btn = QPushButton(f"📋  View {len(findings)} Finding{'s' if len(findings) != 1 else ''}")
            primary_btn.clicked.connect(self.on_view_findings)
        
        primary_btn.setFixedHeight(48)
        primary_btn.setCursor(Qt.PointingHandCursor)
        primary_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_PRIMARY};
                color: {config.COLOR_BACKGROUND};
                border: none;
                border-radius: {config.CARD_BORDER_RADIUS}px;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {config.COLOR_PRIMARY}dd;
            }}
        """)
        buttons_layout.addWidget(primary_btn)
        
        # Secondary action
        secondary_btn = QPushButton("🏠  Return to Dashboard")
        secondary_btn.clicked.connect(self.accept)
        secondary_btn.setFixedHeight(44)
        secondary_btn.setCursor(Qt.PointingHandCursor)
        secondary_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {config.COLOR_TEXT};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
            }}
            QPushButton:hover {{
                background-color: {config.COLOR_CARD};
                border-color: {config.COLOR_PRIMARY};
            }}
        """)
        buttons_layout.addWidget(secondary_btn)
        
        layout.addLayout(buttons_layout)
    
    def create_metric(self, label: str, value: str, color: str) -> QWidget:
        """Create a metric display widget."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(config.SPACING_SM)
        
        value_label = QLabel(value)
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setStyleSheet(f"""
            color: {color};
            font-family: {config.FONT_FAMILY};
            font-size: 24pt;
            font-weight: 700;
        """)
        layout.addWidget(value_label)
        
        label_widget = QLabel(label)
        label_widget.setAlignment(Qt.AlignCenter)
        label_widget.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
        """)
        layout.addWidget(label_widget)
        
        return widget
    
    def on_view_attacks(self):
        """Handle view attacks button click."""
        self.view_attacks_clicked.emit()
        self.accept()
    
    def on_view_findings(self):
        """Handle view findings button click."""
        self.view_findings_clicked.emit()
        self.accept()
