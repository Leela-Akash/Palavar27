"""Security score breakdown widget for investigation."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
from PySide6.QtCore import Qt
import config


class ScoreBreakdownWidget(QWidget):
    """Shows detailed security score breakdown by category."""
    
    def __init__(self, findings: list, parent=None):
        super().__init__(parent)
        self.findings = findings
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(config.SPACING_LG)
        
        # Calculate category scores
        categories = self.calculate_category_scores()
        
        # Add category rows
        for category, score in categories.items():
            layout.addWidget(self.create_category_row(category, score))
        
        # Explanation
        layout.addSpacing(config.SPACING_LG)
        
        explanation = QLabel("Score is calculated from all detected cloud misconfigurations and attack paths.")
        explanation.setWordWrap(True)
        explanation.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-style: italic;
            padding: {config.SPACING_MD}px;
            background-color: {config.COLOR_BACKGROUND};
            border-radius: 4px;
        """)
        layout.addWidget(explanation)
        
        layout.addStretch()
    
    def calculate_category_scores(self) -> dict:
        """Calculate scores by security category."""
        # Map finding types to categories
        iam_issues = sum(1 for f in self.findings if 'iam' in f.get('title', '').lower() or 'role' in f.get('title', '').lower())
        logging_issues = sum(1 for f in self.findings if 'cloudtrail' in f.get('title', '').lower() or 'log' in f.get('title', '').lower())
        network_issues = sum(1 for f in self.findings if 'public' in f.get('title', '').lower() or 'network' in f.get('title', '').lower())
        storage_issues = sum(1 for f in self.findings if 's3' in f.get('title', '').lower() or 'bucket' in f.get('title', '').lower() or 'storage' in f.get('title', '').lower())
        
        # Calculate scores (100 - penalty per issue)
        return {
            'IAM Security': max(0, 100 - (iam_issues * 20)),
            'Logging & Monitoring': max(0, 100 - (logging_issues * 30)),
            'Network Exposure': max(0, 100 - (network_issues * 25)),
            'Storage Security': max(0, 100 - (storage_issues * 20))
        }
    
    def create_category_row(self, category: str, score: int) -> QWidget:
        """Create a category score row."""
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(config.SPACING_MD)
        
        # Category name
        name_label = QLabel(category)
        name_label.setFixedWidth(180)
        name_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            font-weight: 500;
        """)
        row_layout.addWidget(name_label)
        
        # Progress bar
        progress = QProgressBar()
        progress.setFixedHeight(20)
        progress.setValue(score)
        progress.setTextVisible(False)
        
        # Color based on score
        if score >= 80:
            color = config.COLOR_SUCCESS
        elif score >= 60:
            color = config.COLOR_WARNING
        else:
            color = config.COLOR_CRITICAL
        
        progress.setStyleSheet(f"""
            QProgressBar {{
                border: 1px solid {config.COLOR_BORDER};
                border-radius: 4px;
                background-color: {config.COLOR_BACKGROUND};
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 3px;
            }}
        """)
        row_layout.addWidget(progress)
        
        # Score value
        score_label = QLabel(f"{score}/100")
        score_label.setFixedWidth(60)
        score_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        score_label.setStyleSheet(f"""
            color: {color};
            font-family: {config.FONT_MONO};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            font-weight: 700;
        """)
        row_layout.addWidget(score_label)
        
        return row
