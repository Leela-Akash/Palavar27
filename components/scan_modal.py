"""Scan progress modal dialog."""
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar, QTextEdit, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
import config


class ScanModal(QDialog):
    """Modal dialog showing scan progress."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Security Scan in Progress")
        self.setModal(True)
        self.setFixedSize(700, 500)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL)
        layout.setSpacing(config.SPACING_LG)
        
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {config.COLOR_BACKGROUND};
            }}
        """)
        
        # Title
        title = QLabel("🔍 Scanning Cloud Infrastructure")
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        layout.addWidget(title)
        
        # Status
        self.status_label = QLabel("Initializing scan...")
        self.status_label.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
        """)
        layout.addWidget(self.status_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(28)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid {config.COLOR_BORDER};
                border-radius: 4px;
                background-color: {config.COLOR_CARD};
                text-align: center;
                color: {config.COLOR_TEXT};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
            }}
            QProgressBar::chunk {{
                background-color: {config.COLOR_PRIMARY};
                border-radius: 3px;
            }}
        """)
        layout.addWidget(self.progress_bar)
        
        # Terminal output
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setStyleSheet(f"""
            QTextEdit {{
                background-color: {config.COLOR_CARD};
                color: {config.COLOR_PRIMARY};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
                padding: {config.SPACING_MD}px;
                font-family: {config.FONT_MONO};
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
        """)
        layout.addWidget(self.terminal)
        
        # Close button (initially hidden)
        self.close_btn = QPushButton("View Results →")
        self.close_btn.setFixedHeight(44)
        self.close_btn.setCursor(Qt.PointingHandCursor)
        self.close_btn.clicked.connect(self.accept)
        self.close_btn.setStyleSheet(f"""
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
        self.close_btn.hide()
        layout.addWidget(self.close_btn)
    
    def append_log(self, message: str):
        """Append log message."""
        self.terminal.append(message)
        self.terminal.moveCursor(QTextCursor.End)
    
    def update_progress(self, value: int, status: str):
        """Update progress."""
        self.progress_bar.setValue(value)
        self.status_label.setText(status)
        
        if value >= 100:
            self.close_btn.show()
