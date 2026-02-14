"""Main application window - Professional Cloud Security Platform UI."""
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QFrame
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont
import config

from ui.dashboard import DashboardPage
from ui.cloud_setup_scan_page import CloudSetupScanPage
from ui.attack_page import AttackPage
from ui.report_page import ReportPage
from ui.asset_inventory_page import AssetInventoryPage


class MainWindow(QMainWindow):
    """CloudStrike - Professional Cloud Security Platform."""

    def __init__(self):
        super().__init__()
        self.last_scan_time = "Never"
        self.scan_status = "Ready"
        self.cloud_provider = "Not Connected"
        self.setup_ui()

    # ---------------- MAIN UI ---------------- #

    def setup_ui(self):
        self.setWindowTitle("CloudStrike - Cloud Security Platform")
        self.setMinimumSize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)

        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {config.COLOR_BACKGROUND};
            }}
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header_bar = self.create_header_bar()
        main_layout.addWidget(header_bar)

        # Content area
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        sidebar = self.create_sidebar()
        content_layout.addWidget(sidebar)

        self.pages = QStackedWidget()
        self.dashboard_page = DashboardPage()
        self.cloud_setup_scan_page = CloudSetupScanPage()
        self.asset_inventory_page = AssetInventoryPage()
        self.attack_page = AttackPage()
        self.report_page = ReportPage()

        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.cloud_setup_scan_page)
        self.pages.addWidget(self.asset_inventory_page)
        self.pages.addWidget(self.attack_page)
        self.pages.addWidget(self.report_page)

        self.cloud_setup_scan_page.scan_completed.connect(self.on_scan_complete)
        self.cloud_setup_scan_page.scan_started.connect(self.on_scan_started)
        
        # Connect dashboard navigation signal
        self.dashboard_page.navigate_to_cloud_setup.connect(lambda: self.navigate_to(1))

        content_layout.addWidget(self.pages)
        
        # Right drawer (globally available)
        from components.right_drawer import RightDrawer
        self.right_drawer = RightDrawer(self)
        self.right_drawer.action_clicked.connect(self.on_drawer_action)
        content_layout.addWidget(self.right_drawer)
        
        main_layout.addLayout(content_layout)
        
        # Setup keyboard shortcuts (Phase 5)
        from components.shortcuts import ShortcutManager
        self.shortcuts = ShortcutManager(self)
        self.shortcuts.navigate_dashboard.connect(lambda: self.navigate_to(0))
        self.shortcuts.navigate_cloud_setup.connect(lambda: self.navigate_to(1))
        self.shortcuts.navigate_assets.connect(lambda: self.navigate_to(2))
        self.shortcuts.navigate_attacks.connect(lambda: self.navigate_to(3))
        self.shortcuts.navigate_findings.connect(lambda: self.navigate_to(4))
        self.shortcuts.launch_scan.connect(self.trigger_scan)
        self.shortcuts.export_json.connect(self.trigger_export)
        self.shortcuts.toggle_help.connect(self.show_help)

    # ---------------- SIDEBAR ---------------- #

    def create_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setFixedWidth(config.SIDEBAR_WIDTH)

        sidebar.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border-right: 1px solid {config.COLOR_BORDER};
            }}
        """)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # -------- LOGO / BRAND --------
        logo_container = QWidget()
        logo_container.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND};")

        logo_layout = QVBoxLayout(logo_container)
        logo_layout.setContentsMargins(24, 24, 24, 20)
        logo_layout.setSpacing(2)

        logo = QLabel("⚡ CloudStrike")
        logo.setStyleSheet(f"""
           color: {config.COLOR_PRIMARY};
           font-family: {config.FONT_FAMILY};
           font-size: 18pt;
           font-weight: 700;
        """)
        logo_layout.addWidget(logo)

        subtitle = QLabel("Cloud Security Platform")
        subtitle.setStyleSheet(f"""
           color: {config.COLOR_TEXT_DIM};
           font-family: {config.FONT_FAMILY};
           font-size: 9pt;
        """)
        logo_layout.addWidget(subtitle)

        layout.addWidget(logo_container)
        divider = QFrame()
        divider.setFixedHeight(1)
        divider.setStyleSheet(f"background-color: {config.COLOR_BORDER};")
        layout.addWidget(divider)


        # Navigation section
        nav_container = QWidget()
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(config.SPACING_MD, config.SPACING_XL, config.SPACING_MD, config.SPACING_MD)
        nav_layout.setSpacing(config.SPACING_SM)

        nav_items = [
            ("🏠", "Dashboard", 0),
            ("☁️", "Cloud Setup", 1),
            ("📦", "Asset Inventory", 2),
            ("⚔️", "Attack Paths", 3),
            ("📋", "Findings", 4)
        ]

        self.nav_buttons = []
        for icon, text, page_idx in nav_items:
            btn = self.create_nav_button(icon, text, page_idx)
            # Add tooltips with keyboard shortcuts
            shortcuts = ["Ctrl+1", "Ctrl+2", "Ctrl+3", "Ctrl+4", "Ctrl+5"]
            btn.setToolTip(f"{text} ({shortcuts[page_idx]})")
            self.nav_buttons.append(btn)
            nav_layout.addWidget(btn)

        layout.addWidget(nav_container)
        layout.addStretch()

        # Footer
        footer = QWidget()
        footer.setStyleSheet(f"background-color: {config.COLOR_BACKGROUND}; padding: {config.SPACING_MD}px;")
        footer_layout = QVBoxLayout(footer)
        footer_layout.setContentsMargins(config.SPACING_LG, config.SPACING_MD, config.SPACING_LG, config.SPACING_MD)
        
        version_label = QLabel("Version 1.0.0")
        version_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
        """)
        footer_layout.addWidget(version_label)
        
        layout.addWidget(footer)

        self.nav_buttons[0].setProperty("active", True)
        self.update_nav_styles()

        return sidebar

    def create_nav_button(self, icon: str, text: str, page_idx: int) -> QPushButton:
        btn = QPushButton(f"{icon}  {text}")
        btn.setProperty("active", False)
        btn.setFixedHeight(44)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.navigate_to(page_idx))
        return btn

    def navigate_to(self, page_idx: int):
        self.pages.setCurrentIndex(page_idx)

        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", i == page_idx)

        self.update_nav_styles()

        titles = [
            "Dashboard",
            "Cloud Setup",
            "Asset Inventory",
            "Attack Paths",
            "Findings"
        ]
        self.set_page_title(titles[page_idx])

    def update_nav_styles(self):
        for btn in self.nav_buttons:
            is_active = btn.property("active")
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {config.COLOR_PRIMARY + '15' if is_active else 'transparent'};
                    color: {config.COLOR_PRIMARY if is_active else config.COLOR_TEXT_DIM};
                    border: none;
                    border-left: 3px solid {config.COLOR_PRIMARY if is_active else 'transparent'};
                    border-radius: {config.CARD_BORDER_RADIUS}px;
                    text-align: left;
                    padding-left: {config.SPACING_LG}px;
                    font-family: {config.FONT_FAMILY};
                    font-size: {config.FONT_SIZE_NORMAL}pt;
                    font-weight: {600 if is_active else 500};
                }}
                QPushButton:hover {{
                    background-color: {config.COLOR_PRIMARY}08;
                    color: {config.COLOR_PRIMARY if is_active else config.COLOR_TEXT};
                }}
            """)

    # ---------------- HEADER ---------------- #

    def create_header_bar(self) -> QWidget:
        header = QWidget()
        header.setFixedHeight(70)

        header.setStyleSheet(f"""
            QWidget {{
                background-color: {config.COLOR_CARD};
                border-bottom: 1px solid {config.COLOR_BORDER};
            }}
        """)

        layout = QHBoxLayout(header)
        layout.setContentsMargins(config.SPACING_XXL, config.SPACING_MD, config.SPACING_XXL, config.SPACING_MD)

        # Page title
        self.page_title_label = QLabel("Dashboard")
        self.page_title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_TITLE}pt;
            font-weight: 600;
        """)
        layout.addWidget(self.page_title_label)

        layout.addStretch()

        # Environment badge
        self.env_badge = QLabel(f"🌐 {self.cloud_provider}")
        self.env_badge.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            background-color: {config.COLOR_BACKGROUND};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            padding: {config.SPACING_SM}px {config.SPACING_MD}px;
            border-radius: 4px;
            margin-right: {config.SPACING_MD}px;
        """)
        layout.addWidget(self.env_badge)

        # Status badge
        from components.status_badge import StatusBadge
        self.status_badge = StatusBadge(self.scan_status, "info")
        layout.addWidget(self.status_badge)
        
        # Help button
        help_btn = QPushButton("?")
        help_btn.setFixedSize(36, 36)
        help_btn.setCursor(Qt.PointingHandCursor)
        help_btn.clicked.connect(self.show_help)
        help_btn.setToolTip("Help (F1)")
        help_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {config.COLOR_PRIMARY}15;
                color: {config.COLOR_PRIMARY};
                border: 1px solid {config.COLOR_PRIMARY};
                border-radius: 18px;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_HEADER}pt;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: {config.COLOR_PRIMARY};
                color: {config.COLOR_BACKGROUND};
            }}
        """)
        layout.addWidget(help_btn)

        return header

    def set_page_title(self, title: str):
        self.page_title_label.setText(title)

    # ---------------- DRAWER INTERACTIONS ---------------- #
    
    def open_card_drawer(self, card_key: str, has_scan_data: bool):
        """Open right drawer with context-aware content."""
        if card_key == "security_score":
            if not has_scan_data:
                self.right_drawer.set_content(
                    "Security Score Not Available",
                    "CloudStrike needs access to your cloud to calculate security posture.\n\nConnect your cloud account and run a security scan to see your score.",
                    "👉 Connect Cloud Account",
                    "connect_cloud"
                )
            else:
                # Show score breakdown widget
                from components.score_breakdown import ScoreBreakdownWidget
                from core.scan_history import ScanHistory
                
                # Get latest scan result
                history = ScanHistory.load_history()
                if history:
                    latest_scan = history[-1]
                    findings = latest_scan.get('findings', [])
                    
                    breakdown = ScoreBreakdownWidget(findings)
                    
                    self.right_drawer.set_content(
                        "Security Score Breakdown",
                        "",
                        None,
                        None
                    )
                    
                    # Replace content with breakdown widget
                    drawer_content = self.right_drawer.findChild(QWidget, "drawer_content")
                    if drawer_content:
                        layout = drawer_content.layout()
                        if layout:
                            while layout.count() > 0:
                                item = layout.takeAt(0)
                                if item.widget():
                                    item.widget().deleteLater()
                            layout.addWidget(breakdown)
                else:
                    self.right_drawer.set_content(
                        "Security Score",
                        "Your security score is calculated based on the severity and number of findings in your cloud environment.\n\nHigher scores indicate better security posture.",
                        None,
                        None
                    )
        
        elif card_key == "total_findings":
            if not has_scan_data:
                self.right_drawer.set_content(
                    "No Scan Results Available",
                    "Run your first security scan to discover vulnerabilities and misconfigurations in your cloud environment.",
                    "👉 Launch First Scan",
                    "launch_scan"
                )
            else:
                self.right_drawer.set_content(
                    "Security Findings",
                    "View detailed findings in the Findings page.\n\nEach finding includes severity level, description, and remediation steps.",
                    "👉 View All Findings",
                    "view_findings"
                )
        
        elif card_key == "attack_paths":
            if not has_scan_data:
                self.right_drawer.set_content(
                    "Attack Paths Not Generated",
                    "Attack paths show how attackers could exploit your cloud misconfigurations.\n\nRun a scan to generate attack simulations.",
                    "👉 Launch First Scan",
                    "launch_scan"
                )
            else:
                self.right_drawer.set_content(
                    "Attack Paths",
                    "View detailed attack scenarios in the Attack Paths page.\n\nEach path shows step-by-step exploitation techniques.",
                    "👉 View Attack Paths",
                    "view_attacks"
                )
        
        self.right_drawer.open_drawer()
    
    def on_drawer_action(self, action_name: str):
        """Handle drawer action button clicks."""
        self.right_drawer.close_drawer()
        
        if action_name == "connect_cloud":
            self.navigate_to(1)  # Cloud Setup page
        elif action_name == "launch_scan":
            self.navigate_to(1)  # Cloud Setup page
        elif action_name == "view_findings":
            self.navigate_to(4)  # Findings page (index 4 with Asset Inventory)
        elif action_name == "view_attacks":
            self.navigate_to(3)  # Attack Paths page (index 3 with Asset Inventory)

    # ---------------- SCAN EVENTS ---------------- #-------------- SCAN EVENTS ---------------- #

    def on_scan_started(self):
        from components.toast import show_toast
        self.scan_status = "Scanning"
        self.status_badge.setText(self.scan_status)
        self.status_badge.setup_style("warning")
        show_toast(self, "Scan started")
        self.dashboard_page.add_activity("🔍 Cloud scan initiated")
        
        # Update cloud provider badge to show connecting
        self.cloud_provider = "Connecting..."
        self.env_badge.setText(f"🌐 {self.cloud_provider}")

    def on_scan_complete(self, result: dict):
        from core.scan_history import ScanHistory
        from datetime import datetime
        from components.toast import show_toast

        ScanHistory.save_scan(result)
        self.dashboard_page.update_stats(result)
        self.asset_inventory_page.update_assets(result.get('assets', {}))
        self.attack_page.update_attacks(result.get('attacks', []))
        self.report_page.update_findings(result)

        # Update cloud provider badge based on scan results
        cloud = result.get('findings', [{}])[0].get('cloud', 'Unknown') if result.get('findings') else 'Unknown'
        self.cloud_provider = f"Connected to {cloud}"
        self.env_badge.setText(f"🌐 {self.cloud_provider}")
        self.env_badge.setStyleSheet(f"""
            color: {config.COLOR_SUCCESS};
            background-color: {config.COLOR_SUCCESS}15;
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            padding: {config.SPACING_SM}px {config.SPACING_MD}px;
            border-radius: 4px;
            margin-right: {config.SPACING_MD}px;
            border: 1px solid {config.COLOR_SUCCESS};
        """)

        self.scan_status = "Completed"
        self.status_badge.setText(self.scan_status)
        self.status_badge.setup_style("info")

        findings_count = len(result.get('findings', []))
        attacks_count = len(result.get('attacks', []))
        
        # Add activity logs
        self.dashboard_page.add_activity("⚔️ Attack paths generated")
        self.dashboard_page.add_activity("📊 Risk score calculated")
        self.dashboard_page.add_activity("🛠️ Remediation scripts created")
        
        show_toast(self, f"Scan complete! Found {findings_count} issues")
        
        # Note: Navigation is now handled by results summary modal in cloud_setup_scan_page
    
    # ---------------- SHORTCUT ACTIONS ---------------- #
    
    def trigger_scan(self):
        """Trigger scan from keyboard shortcut."""
        if self.pages.currentIndex() != 1:
            self.navigate_to(1)
        # Trigger scan button click if on cloud setup page
        if hasattr(self.cloud_setup_scan_page, 'scan_btn'):
            self.cloud_setup_scan_page.scan_btn.click()
    
    def trigger_export(self):
        """Trigger export from keyboard shortcut."""
        if self.pages.currentIndex() == 4:  # Findings page
            self.report_page.export_json()
    
    def show_help(self):
        """Show help dialog."""
        from components.help_dialog import HelpDialog
        dialog = HelpDialog(self)
        dialog.exec()
