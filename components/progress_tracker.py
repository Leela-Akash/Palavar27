"""Progress Tracker - Workflow completion state widget."""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtCore import Qt
import config


class ProgressTracker(QWidget):
    """Visual workflow progress tracker."""
    
    def __init__(self):
        super().__init__()
        self.steps = [
            ("Connect Cloud", False),
            ("Run Scan", False),
            ("Review Findings", False),
            ("Fix Issues", False)
        ]
        self.setup_ui()
    
    def setup_ui(self):
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
                padding: {config.SPACING_MD}px;
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setSpacing(config.SPACING_LG)
        
        self.step_widgets = []
        for idx, (step_name, completed) in enumerate(self.steps):
            step_widget = self.create_step(idx + 1, step_name, completed)
            self.step_widgets.append(step_widget)
            layout.addWidget(step_widget)
            
            # Add connector line
            if idx < len(self.steps) - 1:
                line = QLabel("→")
                line.setStyleSheet(f"color: {config.COLOR_BORDER}; font-size: 16pt;")
                layout.addWidget(line)
    
    def create_step(self, num: int, name: str, completed: bool) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignCenter)
        
        # Circle with number or checkmark
        icon = QLabel("✓" if completed else str(num))
        icon.setAlignment(Qt.AlignCenter)
        icon.setFixedSize(32, 32)
        icon.setStyleSheet(f"""
            QLabel {{
                background-color: {config.COLOR_SUCCESS if completed else config.COLOR_BACKGROUND};
                color: {config.COLOR_TEXT if completed else config.COLOR_TEXT_DIM};
                border: 2px solid {config.COLOR_SUCCESS if completed else config.COLOR_BORDER};
                border-radius: 16px;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
                font-weight: 700;
            }}
        """)
        layout.addWidget(icon)
        
        # Step name
        label = QLabel(name)
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(f"""
            color: {config.COLOR_TEXT if completed else config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-weight: {600 if completed else 400};
        """)
        layout.addWidget(label)
        
        return widget
    
    def update_progress(self, cloud_connected: bool, scan_completed: bool, findings_reviewed: bool, issues_fixed: bool):
        """Update progress state."""
        self.steps = [
            ("Connect Cloud", cloud_connected),
            ("Run Scan", scan_completed),
            ("Review Findings", findings_reviewed),
            ("Fix Issues", issues_fixed)
        ]
        
        # Rebuild UI
        layout = self.layout()
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.step_widgets = []
        for idx, (step_name, completed) in enumerate(self.steps):
            step_widget = self.create_step(idx + 1, step_name, completed)
            self.step_widgets.append(step_widget)
            layout.addWidget(step_widget)
            
            if idx < len(self.steps) - 1:
                line = QLabel("→")
                line.setStyleSheet(f"color: {config.COLOR_BORDER}; font-size: 16pt;")
                layout.addWidget(line)
