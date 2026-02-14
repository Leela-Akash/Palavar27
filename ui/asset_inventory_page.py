"""Asset Inventory Page - Multi-cloud resource discovery dashboard."""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea, 
    QFrame, QTableWidget, QTableWidgetItem, QHeaderView
)
from PySide6.QtCore import Qt
import config


class AssetInventoryPage(QWidget):
    """Asset inventory dashboard showing all discovered cloud resources."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.assets = {}
        self.setup_ui()
    
    def setup_ui(self):
        """Setup asset inventory UI."""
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
    
    def show_empty_state(self):
        """Show empty state when no assets discovered."""
        from components.empty_state import EmptyState
        
        # Clear layout
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        empty = EmptyState(
            "📦",
            "No Assets Discovered Yet",
            "Run a security scan to discover and inventory all cloud resources.\\n\\nAssets include VMs, storage, databases, networks, and serverless functions.",
            "🚀 Launch Security Scan"
        )
        empty.action_clicked.connect(self.navigate_to_cloud_setup)
        
        self.content_layout.addStretch()
        self.content_layout.addWidget(empty)
        self.content_layout.addStretch()
    
    def update_assets(self, assets: dict):
        """Update asset inventory display."""
        self.assets = assets
        
        if not self.assets:
            self.show_empty_state()
            return
        
        self.show_asset_inventory()
    
    def show_asset_inventory(self):
        """Show asset inventory dashboard."""
        # Clear layout
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Header
        header = QLabel("Asset Inventory")
        header.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_TITLE}pt;
            font-weight: 600;
        """)
        self.content_layout.addWidget(header)
        
        # Summary cards
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(config.SPACING_LG)
        
        total_assets = sum(
            sum(len(category) for category in cloud_assets.values())
            for cloud_assets in self.assets.values()
        )
        
        categories = ['compute', 'storage', 'databases', 'networks', 'serverless']
        category_totals = {cat: 0 for cat in categories}
        
        for cloud_assets in self.assets.values():
            for cat in categories:
                category_totals[cat] += len(cloud_assets.get(cat, []))
        
        # Total assets card
        self.content_layout.addWidget(self.create_metric_card("Total Assets", str(total_assets), "📦"))
        
        # Category cards
        category_icons = {
            'compute': '💻',
            'storage': '🗄️',
            'databases': '🗃️',
            'networks': '🌐',
            'serverless': '⚡'
        }
        
        for cat, count in category_totals.items():
            if count > 0:
                summary_layout.addWidget(
                    self.create_metric_card(cat.title(), str(count), category_icons[cat])
                )
        
        self.content_layout.addLayout(summary_layout)
        
        # Asset tables by cloud provider
        for cloud_name, cloud_assets in self.assets.items():
            cloud_card = self.create_cloud_section(cloud_name, cloud_assets)
            self.content_layout.addWidget(cloud_card)
        
        self.content_layout.addStretch()
    
    def create_metric_card(self, title: str, value: str, icon: str) -> QWidget:
        """Create a metric card."""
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
        layout.setSpacing(config.SPACING_SM)
        
        # Icon and value
        value_layout = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: {config.FONT_SIZE_TITLE}pt;")
        value_layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            color: {config.COLOR_PRIMARY};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HERO}pt;
            font-weight: 700;
        """)
        value_layout.addWidget(value_label)
        value_layout.addStretch()
        
        layout.addLayout(value_layout)
        
        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            color: {config.COLOR_TEXT_DIM};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_SMALL}pt;
        """)
        layout.addWidget(title_label)
        
        return card
    
    def create_cloud_section(self, cloud_name: str, cloud_assets: dict) -> QWidget:
        """Create a section for a cloud provider's assets."""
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
        
        # Cloud provider header
        header = QLabel(f"☁️ {cloud_name}")
        header.setStyleSheet(f"""
            color: {config.COLOR_TEXT};
            font-family: {config.FONT_FAMILY};
            font-size: {config.FONT_SIZE_HEADER}pt;
            font-weight: 600;
        """)
        layout.addWidget(header)
        
        # Asset tables by category
        categories = [
            ('compute', '💻 Compute Resources'),
            ('storage', '🗄️ Storage Resources'),
            ('databases', '🗃️ Databases'),
            ('networks', '🌐 Networks'),
            ('serverless', '⚡ Serverless Functions')
        ]
        
        for cat_key, cat_title in categories:
            assets = cloud_assets.get(cat_key, [])
            if assets:
                cat_label = QLabel(cat_title)
                cat_label.setStyleSheet(f"""
                    color: {config.COLOR_PRIMARY};
                    font-family: {config.FONT_FAMILY};
                    font-size: {config.FONT_SIZE_NORMAL}pt;
                    font-weight: 600;
                    margin-top: {config.SPACING_MD}px;
                """)
                layout.addWidget(cat_label)
                
                table = self.create_asset_table(assets)
                layout.addWidget(table)
        
        return card
    
    def create_asset_table(self, assets: list) -> QTableWidget:
        """Create a table for assets."""
        if not assets:
            return QWidget()
        
        # Get all unique keys from assets
        all_keys = set()
        for asset in assets:
            all_keys.update(asset.keys())
        
        columns = sorted(list(all_keys))
        
        table = QTableWidget()
        table.setRowCount(len(assets))
        table.setColumnCount(len(columns))
        table.setHorizontalHeaderLabels([k.replace('_', ' ').title() for k in columns])
        
        table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {config.COLOR_BACKGROUND};
                border: 1px solid {config.COLOR_BORDER};
                border-radius: 4px;
                gridline-color: {config.COLOR_BORDER};
                font-family: {config.FONT_FAMILY};
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
            QTableWidget::item {{
                padding: {config.SPACING_SM}px;
                color: {config.COLOR_TEXT};
            }}
            QHeaderView::section {{
                background-color: {config.COLOR_CARD};
                color: {config.COLOR_TEXT_DIM};
                padding: {config.SPACING_SM}px;
                border: none;
                border-bottom: 1px solid {config.COLOR_BORDER};
                font-weight: 600;
                font-size: {config.FONT_SIZE_SMALL}pt;
            }}
        """)
        
        for row, asset in enumerate(assets):
            for col, key in enumerate(columns):
                value = str(asset.get(key, ''))
                if isinstance(asset.get(key), list):
                    value = ', '.join(str(v) for v in asset.get(key, []))
                item = QTableWidgetItem(value)
                table.setItem(row, col, item)
        
        # Auto-resize columns
        header = table.horizontalHeader()
        for i in range(len(columns)):
            header.setSectionResizeMode(i, QHeaderView.ResizeToContents)
        
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setMaximumHeight(min(300, (len(assets) + 1) * 35))
        
        return table
    
    def navigate_to_cloud_setup(self):
        """Navigate to cloud setup page."""
        main_window = self.window()
        if hasattr(main_window, 'navigate_to'):
            main_window.navigate_to(1)
