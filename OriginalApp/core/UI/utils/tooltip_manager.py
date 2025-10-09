from PySide6.QtWidgets import QToolTip
from PySide6.QtCore import QPoint, QSettings, QObject, QRect
from PySide6.QtGui import QMouseEvent
import re
from ..theme_manager import ThemeManager

class TooltipManager(QObject):
    """Universal tooltip system that can be used by any UI component."""

    def __init__(self, parent_widget=None):
        super().__init__(parent_widget)
        self.parent_widget = parent_widget
        self.enabled = True
        self.content_provider = None
        
    def attach_to_widget(self, widget, content_provider):
        """Attach tooltip functionality to any QTextEdit widget."""
        self.parent_widget = widget
        self.content_provider = content_provider
        widget.setMouseTracking(True)
        # Install event filter for mouse events
        widget.installEventFilter(self)
        
    def eventFilter(self, obj, event):
        """Handle events for the attached widget."""
        if event.type() == QMouseEvent.MouseMove and obj == self.parent_widget:
            self.handle_mouse_move(obj, event)
        return False
        
    def handle_mouse_move(self, widget, event):
        """Handle mouse move events to show tooltips on violations."""
        # Check if tooltips are enabled in preferences
        if not self._are_tooltips_enabled():
            QToolTip.hideText()
            return

        # Get cursor position at mouse location
        cursor = widget.cursorForPosition(event.position().toPoint())
        position = cursor.position()

        # Check if mouse is over a violation
        violation_info = self._get_violation_at_position(widget, position)

        if violation_info:
            # Show tooltip with IBC code text
            self._show_violation_tooltip(event.globalPosition().toPoint(), violation_info)
        else:
            # Hide tooltip if not over a violation
            QToolTip.hideText()
            
    def _get_violation_at_position(self, widget, position: int) -> dict:
        """
        Get violation information at the given text position.
        
        Args:
            widget: The QTextEdit widget
            position: Character position in the text
            
        Returns:
            Dict with violation info if found, empty dict otherwise
        """
        # Get the text content
        text = widget.toPlainText()

        # Find violations in the current text
        violation_patterns = [
            (r'❌ Walk Space: ([\d.]+)"', 'walk_space'),
            (r'❌ Walkline: ([\d.]+)"', 'walkline'),
            (r'❌ Height: ([\d.]+)"', 'height'),
            (r'❌ Riser: ([\d.]+)"', 'riser_height'),
            (r'❌ Headroom: ([\d.]+)"', 'headroom'),
            (r'❌ Handrail Height: ([\d.]+)"', 'handrail_height'),
            (r'❌ Guard Height: ([\d.]+)"', 'guard_height'),
            (r'❌ Guard Opening: ([\d.]+)"', 'guard_opening'),
            (r'❌ Landing: ([\d.]+)"', 'landing_size')
        ]

        for pattern, param_name in violation_patterns:
            for match in re.finditer(pattern, text):
                start, end = match.span()
                if start <= position <= end:
                    # Found a violation at this position
                    try:
                        from .ibc_code_parser import IBCCodeParser
                        ibc_parser = IBCCodeParser()
                        current_value = float(match.group(1))
                        violation_info = ibc_parser.get_violation_info(param_name, current_value)
                        return violation_info
                    except (ValueError, IndexError):
                        continue

        return {}
        
    def _show_violation_tooltip(self, global_pos: QPoint, violation_info: dict):
        """
        Show tooltip with violation information.
        
        Args:
            global_pos: Global position for tooltip
            violation_info: Violation information from parser
        """
        if not violation_info.get('is_violation', False):
            return

        # Format tooltip text
        tooltip_text = self._format_tooltip_text(violation_info)

        # Format as simple rich text without custom div styling (Qt tooltips ignore most CSS)
        simple_text = self._format_for_qt_tooltip(tooltip_text)

        # Apply global tooltip styling via palette if needed
        self._apply_tooltip_palette()

        # Show tooltip with simple formatting and extended timeout (10 seconds)
        QToolTip.showText(global_pos, simple_text, self.parent_widget, QRect(), 10000)
        
    def _format_tooltip_text(self, violation_info: dict) -> str:
        """
        Format violation information into tooltip text with improved layout.
        Focus on the IBC code requirement with bold title and compact spacing.

        Args:
            violation_info: Violation information from parser

        Returns:
            Formatted tooltip text with bold title and compact layout
        """
        lines = []

        # Bold IBC code title (will be formatted in HTML)
        lines.append(f"IBC Code: {violation_info['parameter_display']}")

        # Just the IBC code requirement - this is what users need to know
        lines.append(violation_info['code_text'])

        return "\n".join(lines)

    def _format_for_qt_tooltip(self, text: str) -> str:
        """
        Format text for Qt tooltips with simple HTML that Qt actually respects.

        Args:
            text: Plain text to format

        Returns:
            Simple HTML formatted text for Qt tooltips
        """
        # Debug output to confirm this function is being called (reduced frequency)
        # print(f"[TOOLTIP DEBUG] Formatting tooltip text for Qt")

        # Enhanced formatting with bold titles and compact spacing
        lines = text.split('\n')
        html_lines = []

        for i, line in enumerate(lines):
            if line.strip():
                # Make the first line (IBC Code title) bold and prominent with forced black text
                if i == 0 and line.startswith("IBC Code:"):
                    html_lines.append(f'<p style="margin: 2px 0 8px 0; font-weight: bold; font-size: 10pt; color: #000000;"><b>{line}</b></p>')
                else:
                    # Regular text with minimal margin and forced black text
                    # Also make IBC Section numbers bold
                    formatted_line = self._format_ibc_sections_bold(line)
                    html_lines.append(f'<p style="margin: 1px 0; line-height: 1.2; color: #000000;">{formatted_line}</p>')
            # Remove empty line breaks for more compact layout

        # Return HTML with increased width (0.375" wider = 663px minimum), increased padding, and forced black text
        return f'<div style="width: 663px; max-width: 663px; font-family: Arial; font-size: 9pt; color: #000000; padding: 16px;">{"".join(html_lines)}</div>'

    def _format_ibc_sections_bold(self, text: str) -> str:
        """
        Format IBC Section references to be bold.

        Args:
            text: Text that may contain IBC section references

        Returns:
            Text with IBC section references formatted as bold
        """
        import re

        # Pattern to match "IBC Section" followed by numbers and dots
        # Examples: "IBC Section 1011.1", "IBC Section 1009.3.1"
        pattern = r'(IBC Section \d+(?:\.\d+)*)'

        # Replace matches with bold formatting
        formatted_text = re.sub(pattern, r'<b>\1</b>', text)

        return formatted_text

    def _apply_tooltip_palette(self):
        """Apply tooltip styling via application palette."""
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QPalette

        app = QApplication.instance()
        if app is None:
            return

        # Get the current palette
        palette = app.palette()

        # Set tooltip colors based on theme with ultra-black text for maximum contrast
        from PySide6.QtGui import QColor

        if ThemeManager.is_dark_mode():
            # Dark theme tooltip colors - ultra-black text for maximum contrast
            palette.setColor(QPalette.ToolTipBase, Qt.GlobalColor.darkGray)
            palette.setColor(QPalette.ToolTipText, QColor(0, 0, 0))  # Pure black (0,0,0)
        else:
            # Light theme tooltip colors - ultra-black text
            palette.setColor(QPalette.ToolTipBase, Qt.GlobalColor.lightGray)
            palette.setColor(QPalette.ToolTipText, QColor(0, 0, 0))  # Pure black (0,0,0)

        # Apply the updated palette
        app.setPalette(palette)

    def _format_as_rich_text(self, text: str) -> str:
        """
        Format text as HTML for proper word wrapping in Qt tooltips with theme-aware styling.

        Args:
            text: Plain text to format

        Returns:
            HTML formatted text with proper word wrapping and theme-aware colors
        """
        # Get theme-aware colors that blend with the UI
        if ThemeManager.is_dark_mode():
            # Dark theme colors - subtle background that blends with UI
            bg_color = "#2d2d2d"  # Match main window background
            text_color = "#cccccc"  # Match label text color
            border_color = "#444444"  # Subtle border
        else:
            # Light theme colors - subtle background that blends with UI
            bg_color = "#f8f8f8"  # Slightly lighter than main background
            text_color = "#333333"  # Match main text color
            border_color = "#d0d0d0"  # Subtle border

        # Debug output to confirm this function is being called (commented out for production)
        # print(f"[TOOLTIP DEBUG] Theme: {'dark' if ThemeManager.is_dark_mode() else 'light'}, Colors: bg={bg_color}, text={text_color}")

        # Split into lines and wrap in HTML
        lines = text.split('\n')
        html_lines = []

        for line in lines:
            if line.strip():
                # Wrap long lines in paragraphs for better wrapping
                if len(line) > 80:  # Long lines need wrapping
                    html_lines.append(f'<p style="margin: 0; word-wrap: break-word; color: {text_color};">{line}</p>')
                else:
                    html_lines.append(f'<p style="margin: 0; color: {text_color};">{line}</p>')
            else:
                html_lines.append('<br>')

        # Wrap in a div with subtle styling that blends with the UI (increased width)
        return f'''<div style="
            max-width: 663px;
            min-width: 300px;
            word-wrap: break-word;
            background-color: {bg_color};
            color: {text_color};
            border: 1px solid {border_color};
            padding: 6px;
            border-radius: 2px;
            font-family: Arial, Helvetica, sans-serif;
            font-size: 9pt;
            box-shadow: 0px 1px 3px rgba(0, 0, 0, 0.2);
        ">{"".join(html_lines)}</div>'''
        
    def _are_tooltips_enabled(self):
        """Check if IBC tooltips are enabled in preferences."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("ibc_tooltips_enabled", True, type=bool)

    def force_refresh_styling(self):
        """Force refresh of tooltip styling to apply any changes immediately."""
        # Hide any current tooltips to force re-rendering with new styles
        QToolTip.hideText()
        # Re-apply palette styling
        self._apply_tooltip_palette()
        print("Tooltip styling refreshed - new width should be 663px")