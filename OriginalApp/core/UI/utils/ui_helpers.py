"""
Common UI helper functions and utilities.
"""

from PySide6.QtWidgets import (
    QComboBox, QLabel, QLineEdit, QHBoxLayout, QPushButton,
    QRadioButton, QButtonGroup, QGroupBox, QFormLayout,
    QVBoxLayout, QFrame, QTextEdit, QCheckBox, QProgressBar
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QValidator, QDoubleValidator, QIntValidator
from PySide6.QtGui import QFont, QPalette, QColor

from .parameter_validation import ParameterValidator
from .custom_tooltip_manager import tooltip_manager


class CenteredComboBox(QComboBox):
    """Custom QComboBox that centers text while maintaining full dropdown
    functionality."""

    def __init__(self, parent=None):
        super().__init__(parent)
        # Enable text centering
        self.setEditable(True)
        if self.lineEdit():
            self.lineEdit().setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.lineEdit().setReadOnly(True)
            # Install event filter to handle clicks properly
            self.lineEdit().installEventFilter(self)

    def eventFilter(self, obj, event):
        """Intercept mouse clicks and redirect to dropdown functionality."""
        if (obj == self.lineEdit() and
            event.type() == event.Type.MouseButtonPress and
                event.button() == Qt.MouseButton.LeftButton):
            self.showPopup()  # This is the magic - force dropdown to open
            return True
        return super().eventFilter(obj, event)


class UIHelpers:
    """Static helper methods for UI creation and management."""

    @staticmethod
    def setup_combo_box(combo, items, default=None):
        """Common combo box setup logic."""
        # Block signals during setup to prevent multiple triggers
        combo.blockSignals(True)

        combo.clear()
        for display_name, value in items.items():
            combo.addItem(display_name, value)

        if default is not None:
            for i in range(combo.count()):
                if combo.itemData(i) == default:
                    combo.setCurrentIndex(i)
                    break

        # Re-enable signals after setup is complete
        combo.blockSignals(False)

    @staticmethod
    def create_centered_line_edit(default_text="", placeholder=""):
        """Create a centered line edit with optional default text and placeholder."""
        edit = QLineEdit(default_text)
        edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if placeholder:
            edit.setPlaceholderText(placeholder)
        return edit

    @staticmethod
    def create_direction_radio_buttons():
        """Create radio buttons for rotation direction selection."""
        direction_layout = QHBoxLayout()
        direction_group = QButtonGroup()

        clockwise_radio = QRadioButton("Clockwise")
        counterclockwise_radio = QRadioButton("Counter-Clockwise")
        clockwise_radio.setChecked(True)

        direction_group.addButton(clockwise_radio, 1)
        direction_group.addButton(counterclockwise_radio, 2)

        direction_layout.addWidget(clockwise_radio)
        direction_layout.addWidget(counterclockwise_radio)
        direction_layout.addStretch()

        return direction_layout, direction_group

    @staticmethod
    def create_status_layout(status_text="Valid", status_color="#00aa00"):
        """Create a status layout with title and colored status label."""
        status_layout = QHBoxLayout()
        status_layout.setSpacing(5)

        status_title_label = QLabel("STATUS:")
        status_title_label.setStyleSheet("font-weight: bold;")

        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"color: {status_color}; font-weight: bold;")

        status_layout.addWidget(status_title_label)
        status_layout.addWidget(status_label)
        status_layout.addStretch()

        return status_layout, status_label

    @staticmethod
    def create_button_with_style(text, style_dict=None):
        """Create a button with custom styling."""
        button = QPushButton(text)

        if style_dict:
            style_sheet = "QPushButton {\n"
            for prop, value in style_dict.items():
                style_sheet += f"    {prop}: {value};\n"
            style_sheet += "}"
            button.setStyleSheet(style_sheet)

        return button

    @staticmethod
    def create_group_box_with_layout(title, margins=(15, 10, 15, 10)):
        """Create a group box with layout and specified margins."""
        group = QGroupBox(title)
        layout = QVBoxLayout()
        layout.setContentsMargins(*margins)
        group.setLayout(layout)
        return group, layout

    @staticmethod
    def create_form_layout_with_spacing(spacing=8):
        """Create a form layout with specified spacing."""
        form_layout = QFormLayout()
        form_layout.setSpacing(spacing)
        return form_layout

    @staticmethod
    def add_spacer(layout, height=6):
        """Add a spacer label with specified height to a layout."""
        spacer = QLabel()
        spacer.setFixedHeight(height)
        layout.addRow("", spacer)

    @staticmethod
    def format_error_message(error_type, value):
        """Common error message formatting."""
        error_templates = {
            'invalid_number': f"'{value}' is not a valid number",
            'out_of_range': f"'{value}' is out of valid range",
            'required': f"'{value}' is required",
            'validation_failed': f"Validation failed for '{value}'"
        }
        return error_templates.get(error_type, f"Error with '{value}'")

    @staticmethod
    def log_parameter_change(parameter_name, old_value, new_value):
        """Log parameter changes to Advanced Settings if available."""
        try:
            from ..advanced_settings_tab import AdvancedSettingsTab
            if old_value != new_value:
                AdvancedSettingsTab.log_system_event(
                    f"{parameter_name}: '{old_value}' → '{new_value}'", "PARAMETER"
                )
        except ImportError:
            pass  # Advanced settings tab not available

    @staticmethod
    def create_extension_layout():
        """Create layout for center pole extension controls."""
        extension_layout = QHBoxLayout()

        checkbox = QCheckBox("Extend Center Pole Beyond Top Landing")
        # Use tooltip from configuration file, with fallback to hard-coded text
        tooltip_manager.set_ui_tooltip(checkbox, 'extend_center_pole_checkbox')
        if not checkbox.toolTip():  # Fallback if not found in config
            checkbox.setToolTip(
                "Check this box to extend the center pole above the top landing.\n"
                "Commonly used for handrail attachment points.\n"
                "Standard handrail height is typically 36 inches."
            )

        edit = QLineEdit("0")
        edit.setEnabled(False)
        edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        edit.setPlaceholderText("1-220 inches")
        # Use tooltip from configuration file, with fallback to hard-coded text
        tooltip_manager.set_ui_tooltip(edit, 'extend_center_pole_input')
        if not edit.toolTip():  # Fallback if not found in config
            edit.setToolTip(
                "Enter extension length in inches.  The numerical value is usually the same as the handrail height."
            )

        extension_layout.addWidget(checkbox)
        extension_layout.addWidget(edit)
        extension_layout.addStretch()

        return extension_layout, checkbox, edit

    @staticmethod
    def create_reset_button_layout():
        """Create centered reset button layout."""
        reset_button_layout = QHBoxLayout()
        reset_button_layout.addStretch(1)  # Left stretch

        reset_button = QPushButton("Reset All Defaults")
        reset_button.setObjectName("reset_defaults_button")  # For theme-specific styling
        reset_button.setStyleSheet("""
            QPushButton {
                padding: 8px 20px;
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
            }
            QPushButton:hover {
                border: 2px solid #aaaaaa;
            }
            QPushButton:pressed {
            }
        """)

        reset_button_layout.addWidget(reset_button)
        reset_button_layout.addStretch(1)  # Right stretch

        return reset_button_layout, reset_button

    @staticmethod
    def create_progress_bar():
        """Create a styled progress bar."""
        from PySide6.QtWidgets import QProgressBar

        progress_bar = QProgressBar()
        progress_bar.setMaximum(100)
        progress_bar.setValue(0)
        progress_bar.setMinimumHeight(24)
        progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #cccccc;
                border-radius: 6px;
                text-align: center;
                background-color: #f8f8f8;
                color: #333333;
                font-weight: bold;
                font-size: 10pt;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                          stop: 0 #87CEEB, stop: 1 #4682B4);
                border-radius: 4px;
                margin: 1px;
            }
        """)
        return progress_bar

    @staticmethod
    def create_status_and_percentage_layout():
        """Create layout with status label and percentage."""
        status_layout = QHBoxLayout()

        progress_label = QLabel("Ready to generate...")
        progress_label.setStyleSheet("color: #666666; font-size: 9pt;")
        status_layout.addWidget(progress_label)

        progress_percent_label = QLabel("0%")
        progress_percent_label.setStyleSheet("color: #333333; font-weight: bold; font-size: 10pt;")
        progress_percent_label.setAlignment(Qt.AlignRight)
        status_layout.addWidget(progress_percent_label)

        return status_layout, progress_label, progress_percent_label