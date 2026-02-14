"""Findings Page - Professional Security Operations Dashboard."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, 
    QFrame, QTableWidget, QTableWidgetItem, QPushButton, QTextEdit,
    QApplication, QHeaderView, QProgressBar
)
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QRect
from PySide6.QtGui import QFont
import config


class ExecutiveSummaryCard(QWidget):
    """Large executive metric card."""
    
    def __init__(self, title: str, value: str = "--", subtitle: str = "", color: str = None):
        super().__init__()
        self.title_text = title
        self.value_text = value
        self.subtitle_text = subtitle
        self.color = color or config.COLOR_PRIMARY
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
        layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        layout.setSpacing(config.SPACING_SM)
        
        # Title
        title = QLabel(self.title_text.upper())
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-weight: 600;
            letter-spacing: 1px;
        """)
        layout.addWidget(title)
        
        # Value (BIG)
        self.value_label = QLabel(self.value_text)
        self.value_label.setStyleSheet(f"""
            color: {self.color};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HERO}pt;
            font-weight: 700;
        """)
        layout.addWidget(self.value_label)
        
        # Subtitle
        subtitle = QLabel(self.subtitle_text)
        subtitle.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
        """)
        layout.addWidget(subtitle)
        
        layout.addStretch()
    
    def update_value(self, value: str, color: str = None):
        self.value_label.setText(value)
        if color:
            self.value_label.setStyleSheet(f"""
                color: {color};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_HERO}pt;
                font-weight: 700;
            """)


class SeverityBar(QWidget):
    """Horizontal severity distribution bar with clickable chips."""
    
    severity_clicked = Signal(str)
    
    def __init__(self):
        super().__init__()
        self.critical = 0
        self.high = 0
        self.medium = 0
        self.low = 0
        self.active_filter = None
        self.setup_ui()
    
    def setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(config.SPACING_LG)
        
        severities = [
            ("Critical", config.COLOR_CRITICAL),
            ("High", "#ff6b6b"),
            ("Medium", config.COLOR_WARNING),
            ("Low", "#4dabf7")
        ]
        
        self.chips = {}
        for name, color in severities:
            chip = QPushButton()
            chip.setCursor(Qt.PointingHandCursor)
            chip.setProperty("severity", name)
            chip.clicked.connect(lambda checked, n=name: self.on_chip_clicked(n))
            
            chip_layout = QVBoxLayout(chip)
            chip_layout.setContentsMargins(config.SPACING_MD, config.SPACING_SM, config.SPACING_MD, config.SPACING_SM)
            chip_layout.setSpacing(4)
            
            count_label = QLabel("0")
            count_label.setStyleSheet(f"""
                color: {color};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_TITLE}pt;
                font-weight: 700;
            """)
            count_label.setAlignment(Qt.AlignCenter)
            chip_layout.addWidget(count_label)
            
            name_label = QLabel(name)
            name_label.setStyleSheet(f"""
                color: {config.COLOR_TEXT_DIM};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_SMALL}pt;
            """)
            name_label.setAlignment(Qt.AlignCenter)
            chip_layout.addWidget(name_label)
            
            self.chips[name] = (chip, count_label)
            self.update_chip_style(name, color, False)
            layout.addWidget(chip)
        
        layout.addStretch()
    
    def update_distribution(self, critical: int, high: int, medium: int, low: int):
        self.chips["Critical"][1].setText(str(critical))
        self.chips["High"][1].setText(str(high))
        self.chips["Medium"][1].setText(str(medium))
        self.chips["Low"][1].setText(str(low))
    
    def on_chip_clicked(self, severity: str):
        if self.active_filter == severity:
            self.active_filter = None
        else:
            self.active_filter = severity
        
        colors = {"Critical": config.COLOR_CRITICAL, "High": "#ff6b6b", "Medium": config.COLOR_WARNING, "Low": "#4dabf7"}
        for name, color in colors.items():
            self.update_chip_style(name, color, name == self.active_filter)
        
        self.severity_clicked.emit(self.active_filter or "")
    
    def update_chip_style(self, name: str, color: str, active: bool):
        chip = self.chips[name][0]
        chip.setStyleSheet(f"""
            QPushButton {{
                background-color: {color + '25' if active else 'transparent'};
                border: 2px solid {color if active else config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
            }}
            QPushButton:hover {{
                background-color: {color}15;
                border-color: {color};
            }}
        """)


class FindingsTable(QTableWidget):
    """Professional findings table with expandable rows."""
    
    row_clicked = Signal(dict)
    
    def __init__(self):
        super().__init__()
        self.findings_data = []
        self.expanded_rows = set()
        self.remediation_data = []
        self.setup_ui()
    
    def setup_ui(self):
        self.setColumnCount(5)
        self.setHorizontalHeaderLabels(["Severity", "Service", "Finding", "Risk", "Fix"])
        
        # Table styling
        self.setStyleSheet(f"""
            QTableWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
                gridline-color: {config.COLOR_BORDER};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
            }}
            QTableWidget::item {{
                padding: {config.SPACING_MD}px;
                color: {config.COLOR_TEXT};
            }}
            QTableWidget::item:selected {{
                background-color: {config.COLOR_PRIMARY}15;
                color: {config.COLOR_PRIMARY};
            }}
            QTableWidget::item:hover {{
                background-color: {config.COLOR_CARD_HOVER};
            }}
            QHeaderView::section {{
                background-color: {config.COLOR_BACKGROUND};
                color: {config.COLOR_TEXT_DIM};
                padding: {config.SPACING_MD}px;
                border: none;
                border-bottom: 2px solid {config.COLOR_BORDER};
                font-weight: 600;
                text-transform: uppercase;
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
        """)
        
        # Column widths
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setSelectionMode(QTableWidget.SingleSelection)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        
        self.cellClicked.connect(self.on_row_clicked)
    
    def load_findings(self, findings: list, remediation: list = None):
        self.findings_data = findings
        self.remediation_data = remediation or []
        self.expanded_rows.clear()
        self.render_table()
    def render_table(self):
        self.setRowCount(0)
        
        for idx, finding in enumerate(self.findings_data):
            row = self.rowCount()
            self.insertRow(row)
            
            # Main row
            severity = finding.get('severity', 'Unknown')
            severity_item = QTableWidgetItem(f"{'▼' if idx in self.expanded_rows else '▶'} {severity.upper()}")
            severity_colors = {
                'Critical': config.COLOR_CRITICAL,
                'High': '#ff6b6b',
                'Medium': config.COLOR_WARNING,
                'Low': '#4dabf7'
            }
            color = severity_colors.get(severity, config.COLOR_TEXT)
            severity_item.setForeground(Qt.GlobalColor(color))
            font = QFont(config.FONT_FAMILY, config.FONT_SIZE_NORMAL)
            font.setBold(True)
            severity_item.setFont(font)
            severity_item.setData(Qt.UserRole, idx)
            self.setItem(row, 0, severity_item)
            
            service_item = QTableWidgetItem(finding.get('cloud', 'Unknown'))
            service_item.setData(Qt.UserRole, idx)
            self.setItem(row, 1, service_item)
            
            title = finding.get('title', 'Unknown')
            finding_item = QTableWidgetItem(title)
            finding_item.setData(Qt.UserRole, idx)
            self.setItem(row, 2, finding_item)
            
            risk_item = QTableWidgetItem(finding.get('impact', 'Unknown'))
            risk_item.setData(Qt.UserRole, idx)
            self.setItem(row, 3, risk_item)
            
            fix_item = QTableWidgetItem("✓ YES")
            fix_item.setForeground(Qt.GlobalColor(config.COLOR_SUCCESS))
            fix_item.setData(Qt.UserRole, idx)
            self.setItem(row, 4, fix_item)
            
            # Expanded details row
            if idx in self.expanded_rows:
                detail_row = self.rowCount()
                self.insertRow(detail_row)
                self.setRowHeight(detail_row, 200)
                
                detail_widget = self.create_detail_widget(finding)
                self.setCellWidget(detail_row, 0, detail_widget)
                self.setSpan(detail_row, 0, 1, 5)
    
    def create_detail_widget(self, finding: dict) -> QWidget:
        widget = QWidget()
        widget.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND}; padding: {config.SPACING_MD}px;")
        
        layout = QVBoxLayout(widget)
        layout.setSpacing(config.SPACING_SM)
        
        # Description
        desc = QLabel(finding.get('description', 'No description'))
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {config.COLOR_TEXT}; font-size: {config.FONT_SIZE_NORMAL}pt;")
        layout.addWidget(desc)
        
        # Remediation
        remediation = next((r for r in self.remediation_data if finding['cloud'] == r['cloud'] and finding['title'].lower() in r['title'].lower()), None)
        
        if remediation:
            rem_layout = QHBoxLayout()
            rem_layout.setSpacing(config.SPACING_MD)
            
            # CLI
            cli_script = remediation.get('cli_script', '')
            if cli_script:
                cli_container = QWidget()
                cli_layout = QVBoxLayout(cli_container)
                cli_layout.setSpacing(4)
                
                cli_label = QLabel("CLI Fix:")
                cli_label.setStyleSheet(f"color: {config.COLOR_PRIMARY}; font-weight: 600;")
                cli_layout.addWidget(cli_label)
                
                cli_text = QLabel(cli_script[:100] + "..." if len(cli_script) > 100 else cli_script)
                cli_text.setStyleSheet(f"color: {config.COLOR_TEXT_DIM}; font-family: {config.FONT_MONO}; font-size: {config.FONT_SIZE_SMALL}pt;")
                cli_layout.addWidget(cli_text)
                
                cli_btn = QPushButton("📋 Copy CLI")
                cli_btn.clicked.connect(lambda: self.copy_to_clipboard(cli_script))
                cli_btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {config.COLOR_PRIMARY}15;
                        color: {config.COLOR_PRIMARY};
                        border: 1px solid {config.COLOR_PRIMARY};
                        border-radius: 4px;
                        padding: 4px 12px;
                    }}
                    QPushButton:hover {{ background-color: {config.COLOR_PRIMARY}25; }}
                """)
                cli_layout.addWidget(cli_btn)
                
                rem_layout.addWidget(cli_container)
            
            # Terraform
            tf_script = remediation.get('terraform', '')
            if tf_script:
                tf_container = QWidget()
                tf_layout = QVBoxLayout(tf_container)
                tf_layout.setSpacing(4)
                
                tf_label = QLabel("Terraform Fix:")
                tf_label.setStyleSheet(f"color: {config.COLOR_ACCENT}; font-weight: 600;")
                tf_layout.addWidget(tf_label)
                
                tf_text = QLabel(tf_script[:100] + "..." if len(tf_script) > 100 else tf_script)
                tf_text.setStyleSheet(f"color: {config.COLOR_TEXT_DIM}; font-family: {config.FONT_MONO}; font-size: {config.FONT_SIZE_SMALL}pt;")
                tf_layout.addWidget(tf_text)
                
                tf_btn = QPushButton("📋 Copy Terraform")
                tf_btn.clicked.connect(lambda: self.copy_to_clipboard(tf_script))
                tf_btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {config.COLOR_ACCENT}15;
                        color: {config.COLOR_ACCENT};
                        border: 1px solid {config.COLOR_ACCENT};
                        border-radius: 4px;
                        padding: 4px 12px;
                    }}
                    QPushButton:hover {{ background-color: {config.COLOR_ACCENT}25; }}
                """)
                tf_layout.addWidget(tf_btn)
                
                rem_layout.addWidget(tf_container)
            
            layout.addLayout(rem_layout)
        
        return widget
    
    def copy_to_clipboard(self, text: str):
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        from components.toast import show_toast
        show_toast(self.window(), "Copied to clipboard!")
    
    def on_row_clicked(self, row: int, column: int):
        item = self.item(row, 0)
        if not item:
            return
        
        idx = item.data(Qt.UserRole)
        if idx is None:
            return
        
        if idx in self.expanded_rows:
            self.expanded_rows.remove(idx)
        else:
            self.expanded_rows.add(idx)
        
        self.render_table()


class DetailsPanel(QWidget):
    """Slide-out details panel - right side."""
    
    close_requested = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_finding = None
        self.current_remediation = None
        self.setup_ui()
        self.hide()
    
    def setup_ui(self):
        self.setFixedWidth(500)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border-left: 2px solid {config.COLOR_BORDER};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        layout.setSpacing(config.SPACING_LG)
        
        # Header
        header_layout = QHBoxLayout()
        
        self.title_label = QLabel("Finding Details")
        self.title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.clicked.connect(self.close_requested.emit)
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
        
        layout.addLayout(header_layout)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: transparent;")
        
        scroll_content = QWidget()
        self.content_layout = QVBoxLayout(scroll_content)
        self.content_layout.setSpacing(config.SPACING_LG)
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
    
    def show_finding(self, finding: dict, remediation: dict = None):
        self.current_finding = finding
        self.current_remediation = remediation
        
        # Clear existing content
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Severity badge
        severity = finding.get('severity', 'Unknown')
        severity_label = QLabel(severity.upper())
        severity_colors = {
            'Critical': config.COLOR_CRITICAL,
            'High': '#ff6b6b',
            'Medium': config.COLOR_WARNING,
            'Low': '#4dabf7'
        }
        color = severity_colors.get(severity, config.COLOR_TEXT)
        severity_label.setStyleSheet(f"""
            color: {color};
            background-color: {color}22;
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 4px;
        """)
        self.content_layout.addWidget(severity_label, alignment=Qt.AlignLeft)
        
        # Title
        title = QLabel(finding.get('title', 'Unknown'))
        title.setWordWrap(True)
        title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        self.content_layout.addWidget(title)
        
        # Description section
        self.add_section("Description", finding.get('description', 'No description available'))
        
        # Impact section
        self.add_section("Why This Is Dangerous", finding.get('impact', 'Security risk'))
        
        # CLI Fix
        if remediation:
            cli_script = remediation.get('cli_script', '')
            if cli_script:
                self.add_code_section("CLI Fix", cli_script, config.COLOR_PRIMARY)
        
        # Terraform Fix
        if remediation:
            tf_script = remediation.get('terraform', '')
            if tf_script:
                self.add_code_section("Terraform Fix", tf_script, config.COLOR_ACCENT)
        
        self.content_layout.addStretch()
        self.show()
    
    def add_section(self, title: str, content: str):
        section_title = QLabel(title)
        section_title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_MEDIUM}pt;
            font-weight: 600;
            margin-top: {config.SPACING_MD}px;
        """)
        self.content_layout.addWidget(section_title)
        
        section_content = QLabel(content)
        section_content.setWordWrap(True)
        section_content.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            line-height: 1.6;
        """)
        self.content_layout.addWidget(section_content)
    
    def add_code_section(self, title: str, code: str, color: str):
        section_title = QLabel(title)
        section_title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_MEDIUM}pt;
            font-weight: 600;
            margin-top: {config.SPACING_MD}px;
        """)
        self.content_layout.addWidget(section_title)
        
        code_edit = QTextEdit()
        code_edit.setPlainText(code)
        code_edit.setReadOnly(True)
        code_edit.setMaximumHeight(120)
        code_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: {config.COLOR_BACKGROUND};
                color: {color};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: 4px;
                padding: {config.SPACING_SM}px;
                font-family: {config.FONT_MONO};
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
        """)
        self.content_layout.addWidget(code_edit)
        
        copy_btn = QPushButton(f"📋 Copy {title}")
        copy_btn.clicked.connect(lambda: self.copy_to_clipboard(code))
        copy_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {color}15;
                color: {color};
                border: 1px solid {color};
                border-radius: 4px;
                padding: {config.SPACING_SM}px {config.SPACING_MD}px;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
            QPushButton:hover {{
                background-color: {color}25;
            }}
        """)
        self.content_layout.addWidget(copy_btn, alignment=Qt.AlignLeft)
    
    def copy_to_clipboard(self, text: str):
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        from components.toast import show_toast
        show_toast(self.parent(), "Copied to clipboard!")


class ReportPage(QWidget):
    """Professional Security Operations Dashboard - Findings Page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.findings = []
        self.current_result = {}
        self.setup_ui()
    
    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Main content area
        self.content_widget = QWidget()
        self.main_content_layout = QVBoxLayout(self.content_widget)
        self.main_content_layout.setContentsMargins(config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL)
        self.main_content_layout.setSpacing(config.SPACING_XXL)
        
        main_layout.addWidget(self.content_widget)
        
        # Details panel (hidden by default)
        self.details_panel = DetailsPanel(self)
        self.details_panel.close_requested.connect(self.details_panel.hide)
        main_layout.addWidget(self.details_panel)
        
        # Show empty state initially
        self.show_empty_state()
    
    def show_empty_state(self):
        """Show empty state when no findings exist."""
        from components.empty_state import EmptyState
        
        # Clear layout
        while self.main_content_layout.count():
            item = self.main_content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        empty = EmptyState(
            "📋",
            "No Security Findings Yet",
            "Run a security scan to discover vulnerabilities and misconfigurations in your cloud infrastructure.\n\nFindings will include severity levels, descriptions, and remediation steps.",
            "🚀 Launch Security Scan"
        )
        empty.action_clicked.connect(self.navigate_to_cloud_setup)
        
        self.main_content_layout.addStretch()
        self.main_content_layout.addWidget(empty)
        self.main_content_layout.addStretch()
    
    def show_findings_dashboard(self):
        """Show full findings dashboard."""
        from components.glow_button import GlowButton
        
        # Clear layout
        while self.main_content_layout.count():
            item = self.main_content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Export buttons (top right)
        export_layout = QHBoxLayout()
        export_layout.addStretch()
        
        self.export_json_btn = GlowButton("Export JSON")
        self.export_json_btn.setToolTip("Export report as JSON (Ctrl+E)")
        self.export_json_btn.clicked.connect(self.export_json)
        export_layout.addWidget(self.export_json_btn)
        
        self.export_pdf_btn = GlowButton("Export PDF", primary=False)
        self.export_pdf_btn.setToolTip("Export report as PDF (coming soon)")
        self.export_pdf_btn.clicked.connect(self.export_pdf)
        export_layout.addWidget(self.export_pdf_btn)
        
        self.main_content_layout.addLayout(export_layout)
        
        # Executive Summary (4 cards)
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(config.SPACING_LG)
        
        self.score_card = ExecutiveSummaryCard("Security Score", "--", "Cloud security posture")
        self.risk_card = ExecutiveSummaryCard("Risk Level", "--", "Current threat level")
        self.findings_card = ExecutiveSummaryCard("Total Findings", "--", "Security issues")
        self.attacks_card = ExecutiveSummaryCard("Attack Paths", "--", "Exploitation vectors")
        
        summary_layout.addWidget(self.score_card)
        summary_layout.addWidget(self.risk_card)
        summary_layout.addWidget(self.findings_card)
        summary_layout.addWidget(self.attacks_card)
        
        self.main_content_layout.addLayout(summary_layout)
        
        # Risk Distribution
        risk_dist_card = QWidget()
        risk_dist_card.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
            }}
        """)
        risk_dist_layout = QVBoxLayout(risk_dist_card)
        risk_dist_layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        
        risk_title = QLabel("RISK DISTRIBUTION")
        risk_title.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-weight: 600;
            letter-spacing: 1px;
        """)
        risk_dist_layout.addWidget(risk_title)
        
        self.severity_bar = SeverityBar()
        self.severity_bar.severity_clicked.connect(self.on_severity_filter)
        risk_dist_layout.addWidget(self.severity_bar)
        
        self.main_content_layout.addWidget(risk_dist_card)
        
        # Findings Table
        table_title = QLabel("FINDINGS")
        table_title.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        self.main_content_layout.addWidget(table_title)
        
        self.findings_table = FindingsTable()
        self.findings_table.row_clicked.connect(self.on_finding_clicked)
        self.main_content_layout.addWidget(self.findings_table)
    
    def navigate_to_cloud_setup(self):
        """Navigate to cloud setup page and focus on scan."""
        main_window = self.window()
        if hasattr(main_window, 'navigate_to'):
            main_window.navigate_to(1)
    
    def update_findings(self, result: dict):
        self.current_result = result
        self.findings = result.get('findings', [])
        
        if not self.findings:
            self.show_empty_state()
            return
        
        # Show dashboard with findings
        self.show_findings_dashboard()
        
        risk = result.get('risk', {})
        attacks = result.get('attacks', [])
        remediation = result.get('remediation', [])
        
        # Update executive summary
        security_score = risk.get('security_score', 0)
        risk_level = risk.get('risk_level', 'Unknown')
        
        score_color = config.COLOR_SUCCESS if security_score >= 80 else config.COLOR_WARNING if security_score >= 60 else config.COLOR_CRITICAL
        risk_color = config.COLOR_SUCCESS if risk_level == 'Low' else config.COLOR_WARNING if risk_level == 'Medium' else config.COLOR_CRITICAL
        
        self.score_card.update_value(f"{security_score}/100", score_color)
        self.risk_card.update_value(risk_level.upper(), risk_color)
        self.findings_card.update_value(str(len(self.findings)), config.COLOR_ACCENT)
        self.attacks_card.update_value(str(len(attacks)), config.COLOR_CRITICAL)
        
        # Update severity distribution
        critical = sum(1 for f in self.findings if f.get('severity') == 'Critical')
        high = sum(1 for f in self.findings if f.get('severity') == 'High')
        medium = sum(1 for f in self.findings if f.get('severity') == 'Medium')
        low = sum(1 for f in self.findings if f.get('severity') == 'Low')
        self.severity_bar.update_distribution(critical, high, medium, low)
        
        # Load findings table
        self.findings_table.load_findings(self.findings, remediation)
        
        # Store remediation for later
        self.remediation_data = remediation
    
    def on_severity_filter(self, severity: str):
        """Filter findings by severity."""
        if not severity:
            self.findings_table.load_findings(self.findings, self.remediation_data)
        else:
            filtered = [f for f in self.findings if f.get('severity') == severity]
            self.findings_table.load_findings(filtered, self.remediation_data)
    
    def on_finding_clicked(self, finding: dict):
        # Find matching remediation
        remediation = None
        for rem in self.remediation_data:
            if finding['cloud'] == rem['cloud'] and finding['title'].lower() in rem['title'].lower():
                remediation = rem
                break
        
        self.details_panel.show_finding(finding, remediation)
    
    def export_json(self):
        if not self.current_result:
            from components.toast import show_toast
            show_toast(self, "No scan results to export")
            return
        
        from PySide6.QtWidgets import QFileDialog
        from datetime import datetime
        import json
        
        default_name = f"cloudstrike_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        file_path, _ = QFileDialog.getSaveFileName(self, "Save JSON Report", default_name, "JSON Files (*.json)")
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(self.current_result, f, indent=4)
                from components.toast import show_toast
                show_toast(self, f"Report saved: {file_path}")
            except Exception as e:
                from components.toast import show_toast
                show_toast(self, f"Export failed: {str(e)}")
    
    def export_pdf(self):
        if not self.current_result:
            from components.toast import show_toast
            show_toast(self, "No scan results to export")
            return
        
        from PySide6.QtWidgets import QFileDialog
        from datetime import datetime
        from utils.pdf_generator import PDFReportGenerator
        
        default_name = f"cloudstrike_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        file_path, _ = QFileDialog.getSaveFileName(self, "Save PDF Report", default_name, "PDF Files (*.pdf)")
        
        if file_path:
            try:
                generator = PDFReportGenerator(file_path)
                success = generator.generate_report(self.current_result)
                
                if success:
                    from components.toast import show_toast
                    show_toast(self, f"PDF report saved: {file_path}")
                else:
                    from components.toast import show_toast
                    show_toast(self, "Failed to generate PDF report")
            except Exception as e:
                from components.toast import show_toast
                show_toast(self, f"Export failed: {str(e)}")
