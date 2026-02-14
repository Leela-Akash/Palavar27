"""Empty state component with icon, message, and action."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, Signal
import config


class EmptyState(QWidget):
    """Empty state widget with icon, message, and optional action button."""
    
    action_clicked = Signal()
    
    def __init__(self, icon: str, title: str, message: str, action_text: str = None, parent=None):
        super().__init__(parent)
        self.icon = icon
        self.title = title
        self.message = message
        self.action_text = action_text
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(config.SPACING_LG)
        
        # Icon
        icon_label = QLabel(self.icon)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 64pt;")
        layout.addWidget(icon_label)
        
        # Title
        title_label = QLabel(self.title)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setWordWrap(True)
        title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        layout.addWidget(title_label)
        
        # Message
        message_label = QLabel(self.message)
        message_label.setAlignment(Qt.AlignCenter)
        message_label.setWordWrap(True)
        message_label.setMaximumWidth(500)
        message_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            line-height: 1.6;
        """)
        layout.addWidget(message_label)
        
        # Action button (optional)
        if self.action_text:
            layout.addSpacing(config.SPACING_MD)
            
            action_btn = QPushButton(self.action_text)
            action_btn.setFixedHeight(48)
            action_btn.setFixedWidth(250)
            action_btn.setCursor(Qt.PointingHandCursor)
            action_btn.clicked.connect(self.action_clicked.emit)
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
            layout.addWidget(action_btn, alignment=Qt.AlignCenter)
