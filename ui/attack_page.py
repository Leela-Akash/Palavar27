"""Attack simulation page."""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QLabel, QHBoxLayout
from PySide6.QtCore import Qt
import config
from components.section_header import SectionHeader
from components.cyber_card import CyberCard
from components.status_badge import StatusBadge
from components.glow_button import GlowButton


class AttackPage(QWidget):
    """Attack simulation visualization page."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.attacks = []
        self.setup_ui()
    
    def setup_ui(self):
        """Setup attack page UI with empty state support."""
        from PySide6.QtWidgets import QFrame
        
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
        
        self.content_layout = QVBoxLayout(container)
        self.content_layout.setContentsMargins(config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL, config.SPACING_XXL)
        self.content_layout.setSpacing(config.SPACING_XXL)
        
        # Show empty state initially
        self.show_empty_state()
    
    def update_attacks(self, attacks: list):
        """Update attack simulations display."""
        self.attacks = attacks
        
        if not self.attacks:
            self.show_empty_state()
        else:
            self.show_attacks()
    
    def show_empty_state(self):
        """Show empty state when no attacks exist."""
        from components.empty_state import EmptyState
        
        # Clear layout
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        empty = EmptyState(
            "⚔️",
            "No Attack Paths Yet",
            "Attack paths show how attackers could exploit your cloud misconfigurations.\n\nRun a security scan to generate attack simulations.",
            "🚀 Launch Security Scan"
        )
        empty.action_clicked.connect(self.navigate_to_cloud_setup)
        
        self.content_layout.addStretch()
        self.content_layout.addWidget(empty)
        self.content_layout.addStretch()
    
    def show_attacks(self):
        """Show attacks list."""
        # Clear layout
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Header with navigation button
        header_layout = QHBoxLayout()
        header = SectionHeader("⚔️ Attack Simulations")
        header_layout.addWidget(header)
        header_layout.addStretch()
        
        view_report_btn = GlowButton("View Full Report →")
        view_report_btn.clicked.connect(self.navigate_to_reports)
        header_layout.addWidget(view_report_btn)
        
        self.content_layout.addLayout(header_layout)
        
        # Summary
        summary_label = QLabel(f"Generated {len(self.attacks)} potential attack paths based on discovered vulnerabilities.")
        summary_label.setWordWrap(True)
        summary_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            padding: {config.SPACING_MD}px;
            background-color: {config.COLOR_CARD};
            border-left: 3px solid {config.COLOR_ACCENT};
            border-radius: 4px;
        """)
        self.content_layout.addWidget(summary_label)
        
        # Attack cards
        for attack in self.attacks:
            card = self.create_attack_card(attack)
            self.content_layout.addWidget(card)
        
        self.content_layout.addStretch()
    
    def create_attack_card(self, attack: dict) -> CyberCard:
        """Create an attack simulation card."""
        card = CyberCard()
        card.setCursor(Qt.PointingHandCursor)
        card.mousePressEvent = lambda e: self.show_attack_timeline(attack)
        
        content_layout = QVBoxLayout()
        content_layout.setSpacing(config.SPACING_SM)
        
        # Title
        title_label = QLabel(attack["title"])
        title_label.setStyleSheet(f"""
            color: {config.COLOR_ACCENT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: bold;
        """)
        content_layout.addWidget(title_label)
        
        # Badges
        badges_layout = QHBoxLayout()
        badges_layout.setSpacing(config.SPACING_SM)
        
        severity_badge = StatusBadge(attack["severity"], attack["severity"].lower())
        cloud_badge = StatusBadge(attack["cloud"], "info")
        
        badges_layout.addWidget(severity_badge)
        badges_layout.addWidget(cloud_badge)
        badges_layout.addStretch()
        
        content_layout.addLayout(badges_layout)
        
        # Attack chain steps
        steps_label = QLabel("🎯 Attack Chain:")
        steps_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            font-weight: bold;
            margin-top: {config.SPACING_MD}px;
        """)
        content_layout.addWidget(steps_label)
        
        for idx, step in enumerate(attack.get("steps", []), 1):
            step_label = QLabel(f"{idx}. {step}")
            step_label.setWordWrap(True)
            step_label.setStyleSheet(f"""
                color: {config.COLOR_TEXT}cc;
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_NORMAL}pt;
                padding-left: {config.SPACING_LG}px;
                padding-top: {config.SPACING_XS}px;
            """)
            content_layout.addWidget(step_label)
        
        # Impact
        impact_label = QLabel(f"⚠️ Impact: {attack.get('impact', 'Unknown')}")
        impact_label.setWordWrap(True)
        impact_label.setStyleSheet(f"""
            color: {config.COLOR_CRITICAL};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_NORMAL}pt;
            margin-top: {config.SPACING_MD}px;
            font-weight: bold;
            padding: {config.SPACING_SM}px;
            background-color: {config.COLOR_CRITICAL}22;
            border-radius: 4px;
        """)
        content_layout.addWidget(impact_label)
        
        # Click hint
        hint = QLabel("💡 Click to view MITRE ATT&CK timeline")
        hint.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
            font-style: italic;
            margin-top: {config.SPACING_SM}px;
        """)
        content_layout.addWidget(hint)
        
        card.add_layout(content_layout)
        
        return card
    
    def show_attack_timeline(self, attack: dict):
        """Show attack timeline in right drawer."""
        from components.attack_timeline import AttackTimelineWidget
        
        main_window = self.window()
        if hasattr(main_window, 'right_drawer'):
            timeline = AttackTimelineWidget(attack)
            main_window.right_drawer.set_content(
                "Attack Path Timeline",
                "",
                None,
                None
            )
            # Replace content with timeline widget
            drawer_content = main_window.right_drawer.findChild(QWidget, "drawer_content")
            if drawer_content:
                layout = drawer_content.layout()
                if layout:
                    # Clear existing content
                    while layout.count() > 0:
                        item = layout.takeAt(0)
                        if item.widget():
                            item.widget().deleteLater()
                    layout.addWidget(timeline)
            
            main_window.right_drawer.open_drawer()
    
    def navigate_to_cloud_setup(self):
        """Navigate to cloud setup page and focus on scan."""
        main_window = self.window()
        if hasattr(main_window, 'navigate_to'):
            main_window.navigate_to(1)
    
    def navigate_to_reports(self):
        """Navigate to reports page."""
        main_window = self.window()
        if hasattr(main_window, 'navigate_to'):
            main_window.navigate_to(4)
