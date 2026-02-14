"""Right-side drawer panel for contextual information and actions."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QFrame
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QRect
import config


class RightDrawer(QWidget):
    """Slide-out drawer from right side."""
    
    close_requested = Signal()
    action_clicked = Signal(str)  # action_name
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_open = False
        self.setup_ui()
        self.hide()
    
    def setup_ui(self):
        self.setFixedWidth(int(self.parent().width() * 0.35) if self.parent() else 500)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border-left: 2px solid {config.COLOR_BORDER};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND}; padding: {config.SPACING_LG}px;")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        
        header_top = QWidget()
        header_top_layout = QHBoxLayout(header_top)
        header_top_layout.setContentsMargins(0, 0, 0, 0)
        
        self.title_label = QLabel("Details")
        self.title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        header_top_layout.addWidget(self.title_label)
        
        header_top_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.clicked.connect(self.close_drawer)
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
                background-color: {config.COLOR_CARD};
                border-radius: 4px;
            }}
        """)
        header_top_layout.addWidget(close_btn)
        
        header_layout.addWidget(header_top)
        layout.addWidget(header)
        
        # Content scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: transparent;")
        
        scroll_content = QWidget()
        scroll_content.setObjectName("drawer_content")
        self.content_layout = QVBoxLayout(scroll_content)
        self.content_layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        self.content_layout.setSpacing(config.SPACING_LG)
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
    
    def set_content(self, title: str, message: str, action_text: str = None, action_name: str = None):
        """Set drawer content."""
        # Clear existing content
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.title_label.setText(title)
        
        # Message
        msg_label = QLabel(message)
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            line-height: 1.6;
        """)
        self.content_layout.addWidget(msg_label)
        
        # Action button
        if action_text and action_name:
            self.content_layout.addSpacing(config.SPACING_LG)
            
            action_btn = QPushButton(action_text)
            action_btn.setFixedHeight(44)
            action_btn.setCursor(Qt.PointingHandCursor)
            action_btn.clicked.connect(lambda: self.action_clicked.emit(action_name))
            action_btn.setStyleSheet(f"""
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
            self.content_layout.addWidget(action_btn)
        
        self.content_layout.addStretch()
    
    def open_drawer(self):
        """Open drawer with animation."""
        self.show()
        self.is_open = True
    
    def close_drawer(self):
        """Close drawer."""
        self.hide()
        self.is_open = False
        self.close_requested.emit()
