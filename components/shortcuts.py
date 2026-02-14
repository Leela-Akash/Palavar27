"""Keyboard shortcuts and quick actions."""
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtCore import QObject, Signal


class ShortcutManager(QObject):
    """Manages keyboard shortcuts for the application."""
    
    navigate_dashboard = Signal()
    navigate_cloud_setup = Signal()
    navigate_assets = Signal()
    navigate_attacks = Signal()
    navigate_findings = Signal()
    launch_scan = Signal()
    export_json = Signal()
    toggle_help = Signal()
    
    def __init__(self, parent):
        super().__init__(parent)
        self.parent_widget = parent
        self.setup_shortcuts()
    
    def setup_shortcuts(self):
        """Setup all keyboard shortcuts."""
        # Navigation shortcuts
        QShortcut(QKeySequence("Ctrl+1"), self.parent_widget, self.navigate_dashboard.emit)
        QShortcut(QKeySequence("Ctrl+2"), self.parent_widget, self.navigate_cloud_setup.emit)
        QShortcut(QKeySequence("Ctrl+3"), self.parent_widget, self.navigate_assets.emit)
        QShortcut(QKeySequence("Ctrl+4"), self.parent_widget, self.navigate_attacks.emit)
        QShortcut(QKeySequence("Ctrl+5"), self.parent_widget, self.navigate_findings.emit)
        
        # Action shortcuts
        QShortcut(QKeySequence("Ctrl+S"), self.parent_widget, self.launch_scan.emit)
        QShortcut(QKeySequence("Ctrl+E"), self.parent_widget, self.export_json.emit)
        
        # Help shortcut
        QShortcut(QKeySequence("F1"), self.parent_widget, self.toggle_help.emit)
