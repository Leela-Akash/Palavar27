"""Onboarding welcome card for first-time users."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, Signal
import config


class OnboardingCard(QWidget):
    """Welcome card shown on first launch."""
    
    connect_cloud_clicked = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(config.SPACING_XXL * 2, config.SPACING_XXL * 2, config.SPACING_XXL * 2, config.SPACING_XXL * 2)
        layout.setSpacing(config.SPACING_XL)
        layout.setAlignment(Qt.AlignCenter)
        
        # Welcome emoji
        emoji = QLabel("👋")
        emoji.setStyleSheet("font-size: 64pt;")
        emoji.setAlignment(Qt.AlignCenter)
        layout.addWidget(emoji)
        
        # Title
        title = QLabel("Welcome to CloudStrike")
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HERO}pt;
            font-weight: 700;
        """)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Let's secure your cloud in 3 simple steps")
        subtitle.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
        """)
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(config.SPACING_LG)
        
        # Steps
        steps_widget = QWidget()
        steps_layout = QVBoxLayout(steps_widget)
        steps_layout.setSpacing(config.SPACING_MD)
        
        steps = [
            "1. Connect Cloud Account",
            "2. Run Security Scan",
            "3. Review Risks & Fix Issues"
       ]
        
        for step in steps:
            step_label = QLabel(step)
            step_label.setStyleSheet(f"""
                color: {config.COLOR_TEXT};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_MEDIUM}pt;
                padding: {config.SPACING_SM}px;
            """)
            steps_layout.addWidget(step_label)
        
        layout.addWidget(steps_widget)
        
        layout.addSpacing(config.SPACING_LG)
        
        # Primary button
        connect_btn = QPushButton("🚀 Connect Cloud Account")
        connect_btn.setFixedHeight(50)
        connect_btn.setCursor(Qt.PointingHandCursor)
        connect_btn.clicked.connect(self.connect_cloud_clicked.emit)
        connect_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_PRIMARY};
                color: {config.COLOR_BACKGROUND};
                border: none;
                border-radius: {config.CARD_BORDER_RADIUS}px;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_MEDIUM}pt;
                font-weight: 700;
                padding: 0 {config.SPACING_XXL}px;
            }}
            QPushButton:hover {{
                background-color: {config.COLOR_PRIMARY}dd;
            }}
            QPushButton:pressed {{
                background-color: {config.COLOR_PRIMARY}bb;
            }}
        """)
        layout.addWidget(connect_btn, alignment=Qt.AlignCenter)
