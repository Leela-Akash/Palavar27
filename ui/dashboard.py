"""Dashboard - Professional Cloud Security Platform Overview."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, 
    QListWidget, QListWidgetItem, QScrollArea, QFrame, QProgressBar
)
from PySide6.QtCore import Qt, Signal
import config


class ExecutiveMetricCard(QWidget):
    """Large executive metric card - ScoutSuite style with click interaction."""
    
    clicked = Signal(str)  # card_key
    
    def __init__(self, card_key: str, title: str, value: str = "--", color: str = None):
        super().__init__()
        self.card_key = card_key
        self.title = title
        self.value_text = value
        self.color = color or config.COLOR_PRIMARY
        self.setup_ui()
    
    def setup_ui(self):
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
            }}
            QWidget:hover {{
                border-color: {config.COLOR_PRIMARY};
                background-color: {config.COLOR_CARD_HOVER};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        layout.setSpacing(config.SPACING_SM)
        
        # Title
        title_label = QLabel(self.title)
        title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 1px;
        """)
        layout.addWidget(title_label)
        
        # Value (BIG NUMBER)
        self.value_label = QLabel(self.value_text)
        self.value_label.setStyleSheet(f"""
            color: {self.color};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HERO}pt;
            font-weight: 700;
        """)
        layout.addWidget(self.value_label)
        
        layout.addStretch()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.card_key)
        super().mousePressEvent(event)
    
    def update_value(self, value: str, color: str = None):
        self.value_label.setText(value)
        if color:
            self.color = color
            self.value_label.setStyleSheet(f"""
                color: {self.color};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_HERO}pt;
                font-weight: 700;
            """)


class RiskDistributionBar(QWidget):
    """Horizontal risk distribution bar - AWS Security Hub style."""
    
    def __init__(self):
        super().__init__()
        self.critical = 0
        self.high = 0
        self.medium = 0
        self.low = 0
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(config.SPACING_MD)
        
        # Legend
        legend_layout = QHBoxLayout()
        legend_layout.setSpacing(config.SPACING_LG)
        
        severities = [
            ("Critical", config.COLOR_CRITICAL, self.critical),
            ("High", "#ff6b6b", self.high),
            ("Medium", config.COLOR_WARNING, self.medium),
            ("Low", "#4dabf7", self.low)
        ]
        
        self.legend_labels = {}
        for name, color, count in severities:
            item_layout = QHBoxLayout()
            item_layout.setSpacing(config.SPACING_SM)
            
            # Color dot
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {color}; font-size: 16pt;")
            item_layout.addWidget(dot)
            
            # Label
            label = QLabel(f"{name}: {count}")
            label.setStyleSheet(f"""
                color: {config.COLOR_TEXT};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
            """)
            self.legend_labels[name] = label
            item_layout.addWidget(label)
            
            legend_layout.addLayout(item_layout)
        
        legend_layout.addStretch()
        layout.addLayout(legend_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(24)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: {config.COLOR_BACKGROUND};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: 4px;
            }}
            QProgressBar::chunk {{
                background-color: {config.COLOR_PRIMARY};
                border-radius: 3px;
            }}
        """)
        layout.addWidget(self.progress_bar)
    
    def update_distribution(self, critical: int, high: int, medium: int, low: int):
        self.critical = critical
        self.high = high
        self.medium = medium
        self.low = low
        
        total = critical + high + medium + low
        if total > 0:
            self.progress_bar.setValue(int((critical + high) / total * 100))
        
        # Update legend
        self.legend_labels["Critical"].setText(f"Critical: {critical}")
        self.legend_labels["High"].setText(f"High: {high}")
        self.legend_labels["Medium"].setText(f"Medium: {medium}")
        self.legend_labels["Low"].setText(f"Low: {low}")


class DashboardPage(QWidget):
    """Professional Cloud Security Dashboard - ScoutSuite/Prowler Style with Guided Workflow."""
    
    navigate_to_cloud_setup = Signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.metric_cards = {}
        self.activities = []
        self.has_scan_data = False
        self.setup_ui()
    
    def setup_ui(self):
        # Main scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND};")
        
        container = QWidget()
        scroll.setWidget(container)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
        # Content layout
        self.content_layout = QVBoxLayout(container)
        self.content_layout.setContentsMargins(config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL)
        self.content_layout.setSpacing(config.SPACING_XXL)
        
        # Check if first launch
        from core.scan_history import ScanHistory
        history_stats = ScanHistory.get_stats()
        
        if history_stats.get('is_first_launch', False):
            self.show_onboarding()
        else:
            self.show_dashboard()
    
    def show_onboarding(self):
        """Show onboarding card for first-time users."""
        from components.onboarding_card import OnboardingCard
        
        # Center the onboarding card
        self.content_layout.addStretch()
        
        onboarding = OnboardingCard()
        onboarding.setMaximumWidth(700)
        onboarding.connect_cloud_clicked.connect(self.navigate_to_cloud_setup.emit)
        
        center_layout = QHBoxLayout()
        center_layout.addStretch()
        center_layout.addWidget(onboarding)
        center_layout.addStretch()
        
        self.content_layout.addLayout(center_layout)
        self.content_layout.addStretch()
    
    def show_dashboard(self):
        """Show full dashboard with metrics."""
        # Get scan history stats first
        from core.scan_history import ScanHistory
        history_stats = ScanHistory.get_stats()
        
        # Hero section
        hero_label = QLabel("Security Overview")
        hero_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_TITLE}pt;
            font-weight: 600;
        """)
        self.content_layout.addWidget(hero_label)
        
        # Executive metrics (4 cards in a row)
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(config.SPACING_LG)
        
        metrics = [
            ("security_score", "Security Score", "--", config.COLOR_PRIMARY),
            ("risk_level", "Risk Level", "--", config.COLOR_WARNING),
            ("total_findings", "Total Findings", "--", config.COLOR_ACCENT),
            ("attack_paths", "Attack Paths", "--", config.COLOR_CRITICAL)
        ]
        
        for key, title, value, color in metrics:
            card = ExecutiveMetricCard(key, title, value, color)
            card.clicked.connect(self.on_card_clicked)
            self.metric_cards[key] = card
            metrics_layout.addWidget(card)
        
        self.content_layout.addLayout(metrics_layout)
        
        # Progress Tracker
        from components.progress_tracker import ProgressTracker
        self.progress_tracker = ProgressTracker()
        self.content_layout.addWidget(self.progress_tracker)
        
        # Update progress based on scan history
        self.progress_tracker.update_progress(
            cloud_connected=history_stats['total_scans'] > 0,
            scan_completed=history_stats['total_scans'] > 0,
            findings_reviewed=False,
            issues_fixed=False
        )
        
        # Quick Actions Card
        actions_card = self.create_card("Quick Actions")
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(config.SPACING_MD)
        
        from components.glow_button import GlowButton
        
        scan_btn = GlowButton("🚀 Run Scan")
        scan_btn.clicked.connect(lambda: self.navigate_to_cloud_setup.emit())
        actions_layout.addWidget(scan_btn)
        
        critical_btn = GlowButton("🔥 Review Critical Issues", primary=False)
        critical_btn.clicked.connect(self.review_critical_issues)
        actions_layout.addWidget(critical_btn)
        
        export_btn = GlowButton("📄 Export Report", primary=False)
        export_btn.clicked.connect(self.export_report)
        actions_layout.addWidget(export_btn)
        
        actions_card.layout().addLayout(actions_layout)
        self.content_layout.addWidget(actions_card)
        
        # Risk Distribution Section
        risk_card = self.create_card("Risk Distribution")
        self.risk_distribution = RiskDistributionBar()
        risk_card_layout = QVBoxLayout()
        risk_card_layout.addWidget(self.risk_distribution)
        risk_card.layout().addLayout(risk_card_layout)
        self.content_layout.addWidget(risk_card)
        
        # Two-column layout
        grid_layout = QHBoxLayout()
        grid_layout.setSpacing(config.SPACING_LG)
        
        # Recent Activity Feed
        activity_card = self.create_card("Recent Activity")
        self.activity_list = QListWidget()
        self.activity_list.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
                font-family: {config.FONT_MONO};
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
            QListWidget::item {{
                color: {config.COLOR_TEXT_DIM};
                padding: {config.SPACING_SM}px;
                border-bottom: 1px solid {config.COLOR_BORDER};
            }}
            QListWidget::item:hover {{
                background-color: {config.COLOR_BACKGROUND};
                color: {config.COLOR_TEXT};
            }}
        """)
        
        # Initial activities
        self.add_activity("✨ CloudStrike initialized")
        self.add_activity("🛡️ Ready to scan cloud infrastructure")
        
        activity_card_layout = QVBoxLayout()
        activity_card_layout.addWidget(self.activity_list)
        activity_card.layout().addLayout(activity_card_layout)
        grid_layout.addWidget(activity_card, 2)
        
        # Quick Stats
        stats_card = self.create_card("Scan History")
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(config.SPACING_MD)
        
        last_row, self.last_scan_value = self.create_stat_row("Last Scan", history_stats['last_scan'])
        total_row, self.total_scans_value = self.create_stat_row("Total Scans", str(history_stats['total_scans']))
        avg_row, self.avg_score_value = self.create_stat_row("Avg Score", str(history_stats.get('avg_score', '--')))

        stats_layout.addWidget(last_row)
        stats_layout.addWidget(total_row)
        stats_layout.addWidget(avg_row)
        stats_layout.addStretch()
        
        stats_card.layout().addLayout(stats_layout)
        grid_layout.addWidget(stats_card, 1)
        
        self.content_layout.addLayout(grid_layout)
        self.content_layout.addStretch()
        
        self.has_scan_data = history_stats['total_scans'] > 0
    
    def review_critical_issues(self):
        """Navigate to findings page filtered by critical."""
        main_window = self.window()
        if hasattr(main_window, 'navigate_to'):
            main_window.navigate_to(4)
    
    def export_report(self):
        """Navigate to findings page for export."""
        main_window = self.window()
        if hasattr(main_window, 'navigate_to'):
            main_window.navigate_to(4)
    
    def on_card_clicked(self, card_key: str):
        """Handle metric card click - emit signal to main window."""
        # Signal will be connected in main_window to open drawer
        if hasattr(self.parent(), 'parent') and hasattr(self.parent().parent(), 'open_card_drawer'):
            self.parent().parent().open_card_drawer(card_key, self.has_scan_data)
    
    def create_card(self, title: str) -> QWidget:
        """Create a professional card container."""
        card = QWidget()
        card.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: {config.CARD_BORDER_RADIUS}px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(config.SPACING_LG, config.SPACING_LG, config.SPACING_LG, config.SPACING_LG)
        layout.setSpacing(config.SPACING_MD)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        layout.addWidget(title_label)
        
        return card
    
    def create_stat_row(self, label: str, value: str) -> tuple:
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)

        label_widget = QLabel(label)
        label_widget.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
        """)
        row_layout.addWidget(label_widget)

        row_layout.addStretch()

        value_widget = QLabel(value)
        value_widget.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_MONO};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            font-weight: 600;
        """)
        row_layout.addWidget(value_widget)

        return row, value_widget

    
    def update_stats(self, result: dict):
        """Update dashboard with scan results."""
        from core.scan_history import ScanHistory
        
        risk = result.get('risk', {})
        findings = result.get('findings', [])
        attacks = result.get('attacks', [])
        
        security_score = risk.get('security_score', 0)
        risk_level = risk.get('risk_level', 'Unknown')
        
        # Score color
        if security_score >= 80:
            score_color = config.COLOR_SUCCESS
        elif security_score >= 60:
            score_color = config.COLOR_WARNING
        else:
            score_color = config.COLOR_CRITICAL
        
        # Risk color
        risk_colors = {
            "Low": config.COLOR_SUCCESS,
            "Medium": config.COLOR_WARNING,
            "High": config.COLOR_CRITICAL,
            "Critical": config.COLOR_CRITICAL
        }
        risk_color = risk_colors.get(risk_level, config.COLOR_TEXT)
        
        # Update metrics
        self.metric_cards["security_score"].update_value(f"{security_score}/100", score_color)
        self.metric_cards["risk_level"].update_value(risk_level, risk_color)
        self.metric_cards["total_findings"].update_value(str(len(findings)), config.COLOR_ACCENT)
        self.metric_cards["attack_paths"].update_value(str(len(attacks)), config.COLOR_CRITICAL)
        
        # Update risk distribution
        critical = sum(1 for f in findings if f.get('severity') == 'Critical')
        high = sum(1 for f in findings if f.get('severity') == 'High')
        medium = sum(1 for f in findings if f.get('severity') == 'Medium')
        low = sum(1 for f in findings if f.get('severity') == 'Low')
        self.risk_distribution.update_distribution(critical, high, medium, low)
        
        # Update history
        history_stats = ScanHistory.get_stats()
        self.last_scan_value.setText(history_stats['last_scan'])
        self.total_scans_value.setText(str(history_stats['total_scans']))
        self.avg_score_value.setText(str(history_stats.get('avg_score', '--')))

        # Add activities
        self.add_activity(f"🔍 Scan completed - {len(findings)} findings")
        self.add_activity(f"📊 Security score: {security_score}/100")
        self.add_activity(f"⚔️ {len(attacks)} attack paths identified")
    
    def add_activity(self, message: str):
        """Add activity to feed."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        activity = f"[{timestamp}] {message}"
        
        item = QListWidgetItem(activity)
        self.activity_list.insertItem(0, item)
        self.activities.insert(0, activity)
        
        # Keep last 15
        while self.activity_list.count() > 15:
            self.activity_list.takeItem(self.activity_list.count() - 1)
        while len(self.activities) > 15:
            self.activities.pop()
