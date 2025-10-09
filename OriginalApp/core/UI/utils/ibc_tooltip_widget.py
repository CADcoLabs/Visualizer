"""
IBC Tooltip Widget - Custom QTextEdit with hover tooltips for IBC violations.
Provides interactive hover functionality without changing the visual layout.
"""

import re
from PySide6.QtWidgets import QTextEdit, QToolTip
from PySide6.QtCore import Qt, QPoint, QSettings
from PySide6.QtGui import QMouseEvent, QTextCursor, QTextCharFormat, QPalette

from .ibc_code_parser import IBCCodeParser
from ..theme_manager import ThemeManager


class IBCTooltipTextEdit(QTextEdit):
    """
    Custom QTextEdit that displays IBC code tooltips when hovering over violations.
    Maintains the same visual appearance while adding interactive tooltip functionality.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ibc_parser = IBCCodeParser()
        self.setMouseTracking(True)  # Enable mouse tracking for hover events
        self._last_tooltip_position = None
        self._violation_ranges = []  # Store text ranges that have violations

    def mouseMoveEvent(self, event: QMouseEvent):
        """Handle mouse move events to show tooltips on violations."""
        super().mouseMoveEvent(event)

        # Check if tooltips are enabled in preferences
        if not self._are_tooltips_enabled():
            QToolTip.hideText()
            return

        # Get cursor position at mouse location
        cursor = self.cursorForPosition(event.position().toPoint())
        position = cursor.position()

        # Check if mouse is over a violation
        violation_info = self._get_violation_at_position(position)

        if violation_info:
            # Show tooltip with IBC code text
            self._show_violation_tooltip(event.globalPosition().toPoint(), violation_info)
        else:
            # Hide tooltip if not over a violation
            QToolTip.hideText()

    def _get_violation_at_position(self, position: int) -> dict:
        """
        Get violation information at the given text position.

        Args:
            position: Character position in the text

        Returns:
            Dict with violation info if found, empty dict otherwise
        """
        # Get the text content
        text = self.toPlainText()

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
                        current_value = float(match.group(1))
                        violation_info = self.ibc_parser.get_violation_info(param_name, current_value)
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

        # Apply dark mode styling to tooltip if needed
        self._apply_tooltip_theme()

        # Use rich text format to ensure proper wrapping
        rich_text = self._format_as_rich_text(tooltip_text)

        # Show tooltip with rich text format
        QToolTip.showText(global_pos, rich_text, self)

    def _format_tooltip_text(self, violation_info: dict) -> str:
        """
        Format violation information into tooltip text.
        Focus on the IBC code requirement only.

        Args:
            violation_info: Violation information from parser

        Returns:
            Formatted tooltip text with just the IBC code
        """
        lines = []

        # Simple title
        lines.append(f"IBC Code: {violation_info['parameter_display']}")
        lines.append("")

        # Just the IBC code requirement - this is what users need to know
        lines.append(violation_info['code_text'])

        # Add extra blank line for visual completion
        lines.append("")

        return "\n".join(lines)

    def _format_as_rich_text(self, text: str) -> str:
        """
        Format text as HTML for proper word wrapping in Qt tooltips.

        Args:
            text: Plain text to format

        Returns:
            HTML formatted text with proper word wrapping
        """
        # Split into lines and wrap in HTML
        lines = text.split('\n')
        html_lines = []

        for line in lines:
            if line.strip():
                # Wrap long lines in paragraphs for better wrapping
                if len(line) > 80:  # Long lines need wrapping
                    html_lines.append(f'<p style="margin: 0; word-wrap: break-word;">{line}</p>')
                else:
                    html_lines.append(f'<p style="margin: 0;">{line}</p>')
            else:
                html_lines.append('<br>')

        # Wrap in a div with increased width (0.375" = ~27px at 72 DPI, so target 663px)
        return f'<div style="width: 663px; max-width: 663px; word-wrap: break-word;">{"".join(html_lines)}</div>'

    def _apply_tooltip_theme(self):
        """Apply theme-appropriate styling to tooltips."""
        if ThemeManager.is_dark_mode():
            # Dark mode tooltip styling - light background with black text for better contrast
            tooltip_style = """
                QToolTip {
                    background-color: #e6e6e6;
                    color: #000000;
                    border: 1px solid #999999;
                    padding: 10px;
                    border-radius: 3px;
                    font-family: Arial, sans-serif;
                    font-size: 9pt;
                    width: 663px;
                    max-width: 663px;
                    max-height: 300px;
                }
            """
        else:
            # Light mode tooltip styling - increased width by 0.375" (~27px)
            tooltip_style = """
                QToolTip {
                    background-color: #ffffcc;
                    color: #333333;
                    border: 1px solid #999999;
                    padding: 10px;
                    border-radius: 3px;
                    font-family: Arial, sans-serif;
                    font-size: 9pt;
                    width: 663px;
                    max-width: 663px;
                    max-height: 300px;
                }
            """

        # Apply the tooltip style to the main application
        if self.parent():
            # Find the main window to apply tooltip style
            main_window = self.parent()
            while main_window.parent():
                main_window = main_window.parent()

            # Apply tooltip styling - force refresh by removing existing QToolTip styles first
            current_style = main_window.styleSheet()

            # Remove any existing QToolTip styles to ensure new ones take effect
            import re
            # Remove existing QToolTip block
            current_style = re.sub(r'QToolTip\s*\{[^}]*\}', '', current_style)

            # Apply the new tooltip styling
            main_window.setStyleSheet(current_style + tooltip_style)

            # Force Qt to refresh tooltip styling by hiding any current tooltips
            QToolTip.hideText()

    def setHtml(self, html: str):
        """Override setHtml to update violation tracking."""
        super().setHtml(html)
        self._update_violation_ranges()

    def setPlainText(self, text: str):
        """Override setPlainText to update violation tracking."""
        super().setPlainText(text)
        self._update_violation_ranges()

    def _update_violation_ranges(self):
        """Update the ranges of text that contain violations for efficient lookup."""
        text = self.toPlainText()
        self._violation_ranges = []

        # Find all violation patterns and store their ranges
        violation_patterns = [
            (r'❌ Walk Space: [\d.]+"', 'walk_space'),
            (r'❌ Walkline: [\d.]+"', 'walkline'),
            (r'❌ Height: [\d.]+"', 'height'),
            (r'❌ Riser: [\d.]+"', 'riser_height'),
            (r'❌ Headroom: [\d.]+"', 'headroom'),
            (r'❌ Handrail Height: [\d.]+"', 'handrail_height'),
            (r'❌ Guard Height: [\d.]+"', 'guard_height'),
            (r'❌ Guard Opening: [\d.]+"', 'guard_opening'),
            (r'❌ Landing: [\d.]+"', 'landing_size')
        ]

        for pattern, param_name in violation_patterns:
            for match in re.finditer(pattern, text):
                start, end = match.span()
                self._violation_ranges.append({
                    'start': start,
                    'end': end,
                    'param_name': param_name,
                    'pattern': pattern
                })

    def leaveEvent(self, event):
        """Hide tooltip when mouse leaves the widget."""
        super().leaveEvent(event)
        QToolTip.hideText()

    def wheelEvent(self, event):
        """Hide tooltip during scrolling."""
        super().wheelEvent(event)
        QToolTip.hideText()

    def _are_tooltips_enabled(self):
        """Check if IBC tooltips are enabled in preferences."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("ibc_tooltips_enabled", True, type=bool)