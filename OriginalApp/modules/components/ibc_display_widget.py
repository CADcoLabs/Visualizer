from PySide6.QtWidgets import QTextEdit
from core.UI.utils.tooltip_manager import TooltipManager

class IBCDisplayWidget(QTextEdit):
    """
    IBC compliance display widget with optional tooltip functionality.
    This is where IBCTooltipTextEdit functionality really belongs.
    """

    def __init__(self, parent=None, enable_tooltips=True):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setObjectName("ibc_compliance_textbox")  # For theme-specific styling
        self.tooltip_manager = None
        
        if enable_tooltips:
            self._enable_tooltips()
            
    def _enable_tooltips(self):
        """Enable tooltip functionality for this widget."""
        self.tooltip_manager = TooltipManager(self)
        # For now, we'll use a simple approach - the tooltip manager can access
        # the widget's text directly
        self.tooltip_manager.attach_to_widget(self, None)
        
    def mouseMoveEvent(self, event):
        """Override mouse move event to handle tooltips."""
        if self.tooltip_manager:
            self.tooltip_manager.handle_mouse_move(self, event)
        super().mouseMoveEvent(event)
        
    def leaveEvent(self, event):
        """Hide tooltip when mouse leaves the widget."""
        from PySide6.QtWidgets import QToolTip
        QToolTip.hideText()
        super().leaveEvent(event)
        
    def wheelEvent(self, event):
        """Hide tooltip during scrolling."""
        from PySide6.QtWidgets import QToolTip
        QToolTip.hideText()
        super().wheelEvent(event)