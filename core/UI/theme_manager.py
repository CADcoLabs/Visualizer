"""
Theme Manager for Spiral Stair UI
Handles light and dark theme stylesheets with persistence.
"""
import os
from PySide6.QtCore import QSettings


class ThemeManager:
    """Manages UI themes with persistence across sessions."""

    # Theme keys for QSettings
    THEME_KEY = "ui_theme"
    LIGHT_THEME = "light"
    DARK_THEME = "dark"
    GRADIENT_BLUE_PINK_THEME = "gradient_blue_pink"
    GRADIENT_PURPLE_THEME = "gradient_purple"

    # Light theme stylesheet (current theme from main_ui.py)
    LIGHT_STYLESHEET = """
        /* Main application font - cleaner, more readable */
        QMainWindow, QWidget {
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
        }

        /* Main window background */
        QMainWindow {
            background-color: #f4f4f4;
        }

        /* Tab content areas - ensure light background */
        QTabWidget QWidget {
            background-color: #f4f4f4;
            color: #333333;
        }

        /* GroupBox styling with updated colors */
        QGroupBox {
            font-weight: bold;
            font-size: 9pt;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-radius: 3px;
            margin-top: 1ex;
            padding-top: 12px;
            background-color: #f4f4f4;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px 0 4px;
            background-color: #f4f4f4;
            color: #333333;
        }

        /* Labels with updated colors and text highlighting fix */
        QLabel {
            font-size: 9pt;
            font-weight: normal;
            color: #333333;
            background-color: transparent;
        }
        QLabel:disabled {
            color: #808080;
        }
        
        /* Ensure form labels in light theme are styled properly */
        QFormLayout QLabel {
            color: #333333;
        }
        
        /* Pickets tab specific labels */
        QLabel#pickets_ibc_note {
            color: #28a745;  /* Green color for IBC notes */
            font-size: 9pt;
            background-color: transparent;
            border: none;
        }
        QLabel#pickets_ibc_warning {
            color: #ff4444;  /* Red color for IBC warnings */
            font-weight: bold;
            font-size: 9pt;
            background-color: transparent;
            border: none;
        }

        /* Input fields styling with updated colors */
        QLineEdit {
            padding: 3px 5px;
            border: 1px solid #a8a8a8;
            border-radius: 2px;
            background-color: #fafafa;
            color: #333333;
            font-size: 9pt;
        }
        QComboBox {
            padding: 3px 5px;
            border: 1px solid #a8a8a8;
            border-radius: 2px;
            background-color: #fafafa;
            color: #333333;
            font-size: 9pt;
        }
        QComboBox QLineEdit {
            color: #333333;
        }
        QComboBox::drop-down {
            width: 0px;
            border: none;
        }
        QComboBox::down-arrow {
            width: 0px;
            height: 0px;
            border: none;
            background: none;
        }

        /* Text Edit and Text Area - light theme */
        QTextEdit {
            background-color: #fafafa;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-radius: 2px;
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
        }
        QTextEdit#ibc_compliance_textbox {
            background-color: #fafafa;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-radius: 5px;
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
            padding: 6px;
        }
        
        /* Ensure combobox text color is appropriate in light theme */
        QComboBox {
            color: #333333;  /* Text color to match theme */
        }
        QComboBox QAbstractItemView {
            color: #333333;
            background-color: #ffffff;
            selection-background-color: #5a9fd4;
            selection-color: #ffffff;
        }

        /* Button styling with updated colors */
        QPushButton {
            padding: 6px 12px;
            border: 1px solid #a8a8a8;
            border-radius: 3px;
            background-color: #f0f0f0;
            color: #333333;
            font-size: 9pt;
        }
        QPushButton:hover {
            background-color: #e8e8e8;
        }
        QPushButton:pressed {
            background-color: #dcdcdc;
        }
        
        /* Reset All Defaults button - lighter background */
        QPushButton#reset_defaults_button {
            background-color: #f8f8f8;  /* Lighter than regular buttons */
            color: #333333;
            border: 2px solid #cccccc;  /* Same as hardcoded in UI helpers */
            border-radius: 5px;         /* Same as hardcoded in UI helpers */
            padding: 8px 20px;
            font-weight: bold;
        }
        QPushButton#reset_defaults_button:hover {
            background-color: #ffffff;  /* Even lighter on hover */
            border: 2px solid #aaaaaa;
        }
        QPushButton#reset_defaults_button:pressed {
            background-color: #e8e8e8;
        }

        /* Tab styling to match original appearance with updated colors */
        QTabWidget::pane {
            border: 1px solid #cccccc;
            background-color: #e8e8e8;
            top: -1px;
        }

        QTabBar::tab {
            background: #d8d8d8;
            color: #444444;
            border: 1px solid #a8a8a8;
            padding: 8px 16px;
            margin-right: 2px;
            font-size: 9pt;
            font-weight: bold;
            min-height: 18px;
            min-width: 80px;
        }

        QTabBar::tab:selected {
            background: #f4f4f4;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-bottom: none;
            margin-bottom: -1px;
        }

        QTabBar::tab:!selected {
            background: #b8b8b8;
            margin-top: 2px;
            border-bottom: 1px solid #a8a8a8;
        }

        QTabBar::tab:hover:!selected {
            background: #cccccc;
        }

        /* Ensure selected tab connects visually to content */
        QTabBar::tab:selected {
            border-top: 2px solid #5a9fd4;
            border-left: 1px solid #a8a8a8;
            border-right: 1px solid #a8a8a8;
            border-bottom: 1px solid #e8e8e8;
        }

        QTabBar::tab:last {
            margin-right: 0px;
        }

        /* Checkbox and Radio Button styling - explicit indicators for visibility */
        QCheckBox {
            font-size: 9pt;
            font-weight: normal;
            color: #333333;
        }
        QCheckBox::indicator {
            width: 13px;
            height: 13px;
        }
        QCheckBox::indicator:unchecked {
            background-color: #ffffff;
            border: 1px solid #a8a8a8;
        }
        QCheckBox::indicator:checked {
            background-color: #ffffff;
            border: 1px solid #a8a8a8;
            image: url(core/UI/icons/checkmark_light.png);
        }

        QCheckBox:disabled {
            color: #808080;
        }

        QRadioButton {
            font-size: 9pt;
            font-weight: normal;
            color: #333333;
            /* No background-color setting to maintain native rendering */
        }

        QRadioButton:disabled {
            color: #808080;
        }

        /* Progress bar styling with updated colors */
        QProgressBar {
            border: 1px solid #a8a8a8;
            border-radius: 2px;
            text-align: center;
            background-color: #f4f4f4;
            color: #333333;
            font-size: 9pt;
        }
        QProgressBar::chunk {
            background-color: #5a9fd4;
            border-radius: 1px;
        }

        /* Dialog windows - light theme */
        QDialog {
            background-color: #f4f4f4;
            color: #333333;
        }
        
        /* Buttons in dialogs - light theme (for dialogs that don't use QDialogButtonBox) */
        QDialog QPushButton {
            background-color: #f0f0f0;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-radius: 3px;
            padding: 6px 12px;
            font-size: 9pt;
        }
        QDialog QPushButton:hover {
            background-color: #e8e8e8;
        }
        QDialog QPushButton:pressed {
            background-color: #dcdcdc;
        }
        QDialog QPushButton:default {
            background-color: #5a9fd4;
            color: #ffffff;
            border: 1px solid #73afe2;
        }
        
        /* Message Box styling with updated colors */
        QMessageBox {
            background-color: #f4f4f4;
            color: #333333;
        }
        QMessageBox QLabel {
            color: #333333;
            background-color: #f4f4f4;
        }
        QMessageBox QPushButton {
            background-color: #e8e8e8;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-radius: 3px;
            padding: 6px 12px;
            min-width: 60px;
        }
        QMessageBox QPushButton:hover {
            background-color: #dcdcdc;
        }
        QMessageBox QPushButton:pressed {
            background-color: #d0d0d0;
        }

        /* QDialogButtonBox buttons - light theme */
        QDialogButtonBox QPushButton {
            background-color: #f0f0f0;
            color: #333333;
            border: 1px solid #a8a8a8;
            border-radius: 3px;
            padding: 6px 12px;
            min-width: 60px;
            font-size: 9pt;
        }
        QDialogButtonBox QPushButton:hover {
            background-color: #e8e8e8;
        }
        QDialogButtonBox QPushButton:pressed {
            background-color: #dcdcdc;
        }
        QDialogButtonBox QPushButton:default {
            background-color: #5a9fd4;
            color: #ffffff;
            border: 1px solid #73afe2;
        }
        QDialogButtonBox QPushButton:default:hover {
            background-color: #6aa6d6;
        }
        QDialogButtonBox QPushButton:default:pressed {
            background-color: #4a8dc0;
        }
        QDialogButtonBox QPushButton:disabled {
            background-color: #e0e0e0;
            color: #808080;
            border: 1px solid #c0c0c0;
        }

        /* IBC Tooltip styling for light theme */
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
        
        /* More specific styling for pickets tab elements to ensure consistency in light mode */
        QWidget#pickets_tab {
            background-color: #f4f4f4;
            color: #333333;
        }
        
        /* Ensure specific widgets inside pickets tab use appropriate colors in light mode */
        QWidget#pickets_tab * {
            color: #333333;
        }
    """

    # Dark theme stylesheet with professional CAD-like appearance
    DARK_STYLESHEET = """
        /* Dark Theme for Spiral Stair UI - Professional CAD appearance */

        /* Main application font */
        QMainWindow, QWidget {
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
        }

        /* Main window background - dark professional */
        QMainWindow {
            background-color: #2d2d2d;
        }

        /* Tab content areas - ensure dark background */
        QTabWidget QWidget {
            background-color: #2d2d2d;
            color: #ffffff;
        }

        /* GroupBox styling - dark theme */
        QGroupBox {
            font-weight: bold;
            font-size: 9pt;
            color: #cccccc;
            border: 1px solid #666666;
            border-radius: 3px;
            margin-top: 1ex;
            padding-top: 12px;
            background-color: #2d2d2d;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px 0 4px;
            background-color: #2d2d2d;
            color: #cccccc;
            font-weight: bold;
        }
        
        /* Ensure form labels in dark theme are styled properly */
        QFormLayout QLabel {
            color: #cccccc;
        }
        
        /* Ensure text input fields in pickets tab and other areas have proper text color in dark mode */
        QLineEdit {
            color: #ffffff;
        }
        
        /* More specific selectors for pickets tab if needed */
        QWidget QLineEdit {
            color: #ffffff;
        }

        /* QLabel - gray text on dark background for better readability */
        QLabel {
            font-size: 9pt;
            font-weight: normal;
            color: #cccccc;
            background-color: transparent;
            border: none;
            padding: 0px;
        }
        QLabel:disabled {
            color: #888888;
            background-color: transparent;
            border: none;
            padding: 0px;
        }
        
        /* Pickets tab specific labels */
        QLabel#pickets_ibc_note {
            color: #5cb85c;  /* Lighter green that works better in dark mode */
            font-size: 9pt;
            background-color: transparent;
            border: none;
        }
        QLabel#pickets_ibc_warning {
            color: #ff6666;  /* Lighter red that works better in dark mode */
            font-weight: bold;
            font-size: 9pt;
            background-color: transparent;
            border: none;
        }
        
        /* CenteredComboBox styling for dark theme */
        QComboBox {
            color: #cccccc;
            background-color: #3d3d3d;
            border: 1px solid #555555;
        }

        /* Specific fix for form labels to prevent input field styling */
        QFormLayout QLabel {
            background-color: transparent;
            border: none;
            padding: 0px;
            color: #cccccc;
        }

        /* Input fields - dark theme */
        QLineEdit {
            padding: 3px 5px;
            border: 1px solid #555555;
            border-radius: 2px;
            background-color: #3d3d3d;
            color: #ffffff;
            font-size: 9pt;
        }
        QLineEdit:focus {
            border: 1px solid #5a9fd4;
            background-color: #404040;
        }
        QComboBox {
            padding: 3px 5px;
            border: 1px solid #555555;
            border-radius: 2px;
            background-color: #3d3d3d;
            color: #cccccc;
            font-size: 9pt;
        }
        QComboBox:focus {
            border: 1px solid #5a9fd4;
            background-color: #404040;
        }
        /* Ensure text color in editable combobox (like CenteredComboBox) stays appropriate */
        QComboBox QLineEdit {
            color: #cccccc;
        }
        
        /* QLineEdit in specific contexts where additional specificity may be needed */
        QWidget QLineEdit {
            color: #ffffff;
            background-color: #3d3d3d;
        }
        QComboBox::drop-down {
            width: 0px;
            border: none;
        }
        QComboBox::down-arrow {
            width: 0px;
            height: 0px;
            border: none;
            background: none;
        }

        /* Button styling - dark theme */
        QPushButton {
            padding: 6px 12px;
            border: 1px solid #555555;
            border-radius: 3px;
            background-color: #3d3d3d;
            color: #ffffff;
            font-size: 9pt;
        }
        QPushButton:hover {
            background-color: #454545;
            border: 1px solid #666666;
        }
        QPushButton:pressed {
            background-color: #2a2a2a;
            border: 1px solid #777777;
        }
        
        /* Reset All Defaults button - dark theme - contrast with background */
        QPushButton#reset_defaults_button {
            background-color: #404040;  /* Slightly lighter than page background #2d2d2d */
            color: #cccccc;             /* Gray text to match theme */
            border: 2px solid #555555;  /* Darker border to match theme */
            border-radius: 5px;
            padding: 8px 20px;
            font-weight: bold;
        }
        QPushButton#reset_defaults_button:hover {
            background-color: #4a4a4a;  /* Slightly lighter on hover */
            border: 2px solid #666666;
        }
        QPushButton#reset_defaults_button:pressed {
            background-color: #303030;
            border: 2px solid #777777;
        }
        QPushButton:disabled {
            background-color: #333333;
            color: #888888;
            border: 1px solid #444444;
        }
        
        /* QPushButton in specific contexts where additional specificity may be needed */
        QWidget QPushButton {
            color: #ffffff;
            background-color: #3d3d3d;
            border: 1px solid #555555;
        }

        /* Tab styling - dark theme - improved readability */
        QTabWidget::pane {
            border: 1px solid #555555;
            background-color: #2d2d2d;
            top: -1px;
        }

        QTabBar::tab {
            background: #404040;
            color: #888888;
            border: 1px solid #666666;
            padding: 8px 16px;
            margin-right: 2px;
            font-size: 9pt;
            font-weight: bold;
            min-height: 18px;
            min-width: 80px;
        }

        QTabBar::tab:selected {
            background: #2d2d2d;
            color: #ffffff;
            border: 1px solid #777777;
            border-bottom: none;
            margin-bottom: -1px;
        }

        QTabBar::tab:!selected {
            background: #454545;
            color: #bbbbbb;
            margin-top: 2px;
            border-bottom: 1px solid #666666;
        }

        QTabBar::tab:hover:!selected {
            background: #ffffff;
            border: 1px solid #777777;
            color: #000000;
        }

        /* Ensure selected tab connects visually to content */
        QTabBar::tab:selected {
            border-top: 2px solid #5a9fd4;
            border-left: 1px solid #777777;
            border-right: 1px solid #777777;
            border-bottom: 1px solid #2d2d2d;
        }

        QTabBar::tab:last {
            margin-right: 0px;
        }

        /* Checkbox and Radio Button styling - dark theme */
        QCheckBox {
            font-size: 9pt;
            font-weight: normal;
            color: #ffffff;
            /* No background-color setting to maintain native rendering */
        }
        QCheckBox::indicator {
            width: 13px;
            height: 13px;
        }
        QCheckBox::indicator:unchecked {
            background-color: #3d3d3d;
            border: 1px solid #555555;
        }
        QCheckBox::indicator:checked {
            background-color: #3d3d3d;
            border: 1px solid #555555;
            image: url(core/UI/icons/checkmark_dark.png);
        }

        QCheckBox:disabled {
            color: #888888;
        }

        QRadioButton {
            font-size: 9pt;
            font-weight: normal;
            color: #ffffff;
            /* No background-color setting to maintain native rendering */
        }
        QRadioButton::indicator {
            width: 13px;
            height: 13px;
        }
        QRadioButton::indicator:unchecked {
            background-color: #3d3d3d;
            border: 1px solid #555555;
            border-radius: 7px;
        }
        QRadioButton::indicator:checked {
            background-color: #5a9fd4;
            border: 1px solid #5a9fd4;
            border-radius: 7px;
        }

        QRadioButton:disabled {
            color: #888888;
        }

        /* Progress bar - dark theme */
        QProgressBar {
            border: 1px solid #555555;
            border-radius: 2px;
            text-align: center;
            background-color: #2d2d2d;
            color: #ffffff;
            font-size: 9pt;
        }
        QProgressBar::chunk {
            background-color: #5a9fd4;
            border-radius: 1px;
        }

        /* Dialog windows - dark theme */
        QDialog {
            background-color: #2d2d2d;
            color: #ffffff;
        }
        
        /* Buttons in dialogs - dark theme (for dialogs that don't use QDialogButtonBox) */
        QDialog QPushButton {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 3px;
            padding: 6px 12px;
            font-size: 9pt;
        }
        QDialog QPushButton:hover {
            background-color: #454545;
            border: 1px solid #666666;
        }
        QDialog QPushButton:pressed {
            background-color: #2a2a2a;
            border: 1px solid #777777;
        }
        QDialog QPushButton:default {
            background-color: #5a9fd4;
            color: #ffffff;
            border: 1px solid #73afe2;
        }
        
        /* Message Box - dark theme */
        QMessageBox {
            background-color: #2d2d2d;
            color: #ffffff;
        }
        QMessageBox QLabel {
            color: #ffffff;
            background-color: #2d2d2d;
        }
        QMessageBox QPushButton {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 3px;
            padding: 6px 12px;
            min-width: 60px;
        }
        QMessageBox QPushButton:hover {
            background-color: #454545;
        }
        QMessageBox QPushButton:pressed {
            background-color: #2a2a2a;
        }

        /* QDialogButtonBox buttons - dark theme */
        QDialogButtonBox QPushButton {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
            border-radius: 3px;
            padding: 6px 12px;
            min-width: 60px;
            font-size: 9pt;
        }
        QDialogButtonBox QPushButton:hover {
            background-color: #454545;
            border: 1px solid #666666;
        }
        QDialogButtonBox QPushButton:pressed {
            background-color: #2a2a2a;
            border: 1px solid #777777;
        }
        QDialogButtonBox QPushButton:default {
            background-color: #5a9fd4;
            color: #ffffff;
            border: 1px solid #73afe2;
        }
        QDialogButtonBox QPushButton:default:hover {
            background-color: #6aa6d6;
        }
        QDialogButtonBox QPushButton:default:pressed {
            background-color: #4a8dc0;
        }
        QDialogButtonBox QPushButton:disabled {
            background-color: #333333;
            color: #888888;
            border: 1px solid #444444;
        }

        /* Text Edit and Text Area - dark theme */
        QTextEdit {
            background-color: #3d3d3d;
            color: #cccccc;
            border: 1px solid #555555;
            border-radius: 2px;
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
        }
        
        /* IBC Compliance textbox - specific styling to match dark theme */
        QTextEdit#ibc_compliance_textbox {
            background-color: #3d3d3d;
            color: #cccccc;
            border: 1px solid #555555;
            border-radius: 5px;
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
            padding: 6px;
        }
        
        /* Alternative approach - override IBC display widget if it has a class or other selector */
        IBCDisplayWidget {
            background-color: #3d3d3d;
            color: #cccccc;
            border: 1px solid #555555;
            border-radius: 5px;
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
            padding: 6px;
        }
        
        /* Ensure combobox text color is appropriate in dark theme */
        QComboBox {
            color: #cccccc;  /* Text color to match theme */
        }
        QComboBox QAbstractItemView {
            color: #cccccc;
            background-color: #3d3d3d;
            selection-background-color: #5a9fd4;
            selection-color: #ffffff;
        }

        /* All tab content widgets - ensure dark background */
        QTabWidget QWidget,
        QWidget {
            background-color: #2d2d2d;
            color: #ffffff;
        }

        /* Scroll areas - dark theme */
        QScrollArea {
            background-color: #2d2d2d;
            border: 1px solid #555555;
        }
        QScrollArea QWidget {
            background-color: #2d2d2d;
            color: #ffffff;
        }

        /* Frames and containers - dark theme */
        QFrame {
            background-color: #2d2d2d;
            color: #ffffff;
            border: 1px solid #555555;
        }

        /* Ensure all main widgets have proper dark backgrounds */
        QStackedWidget,
        QTabWidget QWidget,
        QScrollArea QWidget {
            background-color: #2d2d2d;
            color: #cccccc;
        }

        /* Status indicators and special text styling */
        QLabel[style*="color: rgb(0, 128, 0)"] {
            color: #00aa00 !important;
        }
        QLabel[style*="color: rgb(255, 0, 0)"] {
            color: #ff4444 !important;
        }
        QLabel[style*="color: rgb(255, 165, 0)"] {
            color: #ffaa00 !important;
        }

        /* Ensure all text is visible with good contrast */
        * {
            color: #cccccc;
        }
        
        /* More specific styling for pickets tab elements to ensure consistency */
        QWidget#pickets_tab {
            background-color: #2d2d2d;
            color: #cccccc;
        }
        
        /* Ensure specific widgets inside pickets tab use appropriate colors */
        QWidget#pickets_tab * {
            color: #cccccc;
        }

        /* But keep specific widgets with their intended colors */
        QTabBar::tab,
        QPushButton,
        QLineEdit {
            color: inherit;
        }

        /* Ensure QComboBox has proper white text in dark mode */
        QComboBox {
            color: #ffffff !important;
        }

        /* Menu Bar - dark theme */
        QMenuBar {
            background-color: #2d2d2d;
            color: #ffffff;
            border-bottom: 1px solid #555555;
        }
        QMenuBar::item {
            background-color: transparent;
            color: #ffffff;
            padding: 4px 8px;
        }
        QMenuBar::item:selected {
            background-color: #5a9fd4;
        }
        QMenu {
            background-color: #3d3d3d;
            color: #ffffff;
            border: 1px solid #555555;
        }
        QMenu::item {
            background-color: #3d3d3d;  /* Changed from transparent to #3d3d3d to match menu background */
            color: #ffffff;
            padding: 4px 20px;
        }
        QMenu::item:selected {
            background-color: #5a9fd4;
        }
        QMenu::separator {
            background-color: #555555;
            height: 1px;
            margin: 2px 0;
        }
        /* Buttons in menus - dark theme */
        QMenu QPushButton {
            background-color: #4d4d4d;  /* Lighter shade for better visibility */
            color: #ffffff;             /* White text for contrast */
            border: 1px solid #666666;
            padding: 6px 12px;
            margin: 2px;
        }
        QMenu QPushButton:hover {
            background-color: #5a5a5a;
        }
        QMenu QPushButton:pressed {
            background-color: #3a3a3a;
        }

        /* IBC Tooltip styling for dark theme */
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

    # Gradient Blue-Pink Theme - Black/Blue to Red/Pink gradient
    GRADIENT_BLUE_PINK_STYLESHEET = """
        /* Gradient Theme: Black/Blue to Red/Pink */

        /* Main application font */
        QMainWindow, QWidget {
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
        }

        /* Main window background - gradient */
        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0a0a1f, stop:0.5 #1a0a2f, stop:1 #3f0a1f);
        }

        /* Tab content areas - gradient background */
        QTabWidget QWidget {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0a0a1f, stop:0.5 #1a0a2f, stop:1 #3f0a1f);
            color: #ffffff;
        }

        /* GroupBox styling - gradient theme */
        QGroupBox {
            font-weight: bold;
            font-size: 9pt;
            color: #e0b0d5;
            border: 1px solid #8060a0;
            border-radius: 3px;
            margin-top: 1ex;
            padding-top: 12px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a0a2f, stop:1 #2a0a2f);
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px 0 4px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a0a2f, stop:1 #2a0a2f);
            color: #e0b0d5;
            font-weight: bold;
        }

        /* Labels */
        QLabel {
            font-size: 9pt;
            font-weight: normal;
            color: #e0b0d5;
            background-color: transparent;
        }

        /* Input fields */
        QLineEdit {
            padding: 3px 5px;
            border: 1px solid #8060a0;
            border-radius: 2px;
            background-color: #2a1a3a;
            color: #ffffff;
            font-size: 9pt;
        }
        QComboBox {
            padding: 3px 5px;
            border: 1px solid #8060a0;
            border-radius: 2px;
            background-color: #2a1a3a;
            color: #e0b0d5;
            font-size: 9pt;
        }

        /* Buttons */
        QPushButton {
            padding: 6px 12px;
            border: 1px solid #8060a0;
            border-radius: 3px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #3a1a4a, stop:1 #2a0a3a);
            color: #ffffff;
            font-size: 9pt;
        }
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #4a2a5a, stop:1 #3a1a4a);
        }

        /* Tab styling */
        QTabWidget::pane {
            border: 1px solid #8060a0;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0a0a1f, stop:1 #2a0a2f);
        }

        QTabBar::tab {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #2a1a3a, stop:1 #1a0a2a);
            color: #b090c0;
            border: 1px solid #8060a0;
            padding: 8px 16px;
            margin-right: 2px;
            font-size: 9pt;
            font-weight: bold;
        }

        QTabBar::tab:selected {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0a0a1f, stop:1 #2a0a2f);
            color: #ffffff;
            border: 1px solid #a070b0;
            border-bottom: none;
        }

        /* Checkbox */
        QCheckBox {
            color: #e0b0d5;
        }
        QCheckBox::indicator:unchecked {
            background-color: #2a1a3a;
            border: 1px solid #8060a0;
        }
        QCheckBox::indicator:checked {
            background-color: #2a1a3a;
            border: 1px solid #8060a0;
            image: url(core/UI/icons/checkmark_dark.png);
        }

        /* Text Edit */
        QTextEdit {
            background-color: #2a1a3a;
            color: #e0b0d5;
            border: 1px solid #8060a0;
            border-radius: 2px;
        }

        /* Menu Bar */
        QMenuBar {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #0a0a1f, stop:1 #1a0a2f);
            color: #ffffff;
            border-bottom: 1px solid #8060a0;
        }
        QMenuBar::item:selected {
            background-color: #a060c0;
        }
        QMenu {
            background-color: #2a1a3a;
            color: #ffffff;
            border: 1px solid #8060a0;
        }
        QMenu::item:selected {
            background-color: #a060c0;
        }
    """

    # Gradient Purple Theme - Black to Purple gradient
    GRADIENT_PURPLE_STYLESHEET = """
        /* Gradient Theme: Black to Purple */

        /* Main application font */
        QMainWindow, QWidget {
            font-family: Arial, "Helvetica Neue", Helvetica, sans-serif;
            font-size: 9pt;
            font-weight: normal;
        }

        /* Main window background - gradient */
        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #000000, stop:0.5 #1a0a2a, stop:1 #2d1450);
        }

        /* Tab content areas - gradient background */
        QTabWidget QWidget {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #000000, stop:0.5 #1a0a2a, stop:1 #2d1450);
            color: #ffffff;
        }

        /* GroupBox styling - gradient theme */
        QGroupBox {
            font-weight: bold;
            font-size: 9pt;
            color: #c9a0dc;
            border: 1px solid #6a4a8a;
            border-radius: 3px;
            margin-top: 1ex;
            padding-top: 12px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a0a2a, stop:1 #2a1a3a);
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 8px;
            padding: 0 4px 0 4px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #1a0a2a, stop:1 #2a1a3a);
            color: #c9a0dc;
            font-weight: bold;
        }

        /* Labels */
        QLabel {
            font-size: 9pt;
            font-weight: normal;
            color: #c9a0dc;
            background-color: transparent;
        }

        /* Input fields */
        QLineEdit {
            padding: 3px 5px;
            border: 1px solid #6a4a8a;
            border-radius: 2px;
            background-color: #1a0a2a;
            color: #ffffff;
            font-size: 9pt;
        }
        QComboBox {
            padding: 3px 5px;
            border: 1px solid #6a4a8a;
            border-radius: 2px;
            background-color: #1a0a2a;
            color: #c9a0dc;
            font-size: 9pt;
        }

        /* Buttons */
        QPushButton {
            padding: 6px 12px;
            border: 1px solid #6a4a8a;
            border-radius: 3px;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #2a1a3a, stop:1 #1a0a2a);
            color: #ffffff;
            font-size: 9pt;
        }
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #3a2a4a, stop:1 #2a1a3a);
        }

        /* Tab styling */
        QTabWidget::pane {
            border: 1px solid #6a4a8a;
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #000000, stop:1 #1a0a2a);
        }

        QTabBar::tab {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #2a1a3a, stop:1 #1a0a2a);
            color: #9a7aaa;
            border: 1px solid #6a4a8a;
            padding: 8px 16px;
            margin-right: 2px;
            font-size: 9pt;
            font-weight: bold;
        }

        QTabBar::tab:selected {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #000000, stop:1 #1a0a2a);
            color: #ffffff;
            border: 1px solid #8a5aaa;
            border-bottom: none;
        }

        /* Checkbox */
        QCheckBox {
            color: #c9a0dc;
        }
        QCheckBox::indicator:unchecked {
            background-color: #1a0a2a;
            border: 1px solid #6a4a8a;
        }
        QCheckBox::indicator:checked {
            background-color: #1a0a2a;
            border: 1px solid #6a4a8a;
            image: url(core/UI/icons/checkmark_dark.png);
        }

        /* Text Edit */
        QTextEdit {
            background-color: #1a0a2a;
            color: #c9a0dc;
            border: 1px solid #6a4a8a;
            border-radius: 2px;
        }

        /* Menu Bar */
        QMenuBar {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 #000000, stop:1 #1a0a2a);
            color: #ffffff;
            border-bottom: 1px solid #6a4a8a;
        }
        QMenuBar::item:selected {
            background-color: #7a4a9a;
        }
        QMenu {
            background-color: #1a0a2a;
            color: #ffffff;
            border: 1px solid #6a4a8a;
        }
        QMenu::item:selected {
            background-color: #7a4a9a;
        }
    """

    @classmethod
    def get_current_theme(cls):
        """Get the current theme from persistent settings."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value(cls.THEME_KEY, cls.LIGHT_THEME)

    @classmethod
    def set_theme(cls, theme):
        """Set and persist the theme."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        settings.setValue(cls.THEME_KEY, theme)

    @classmethod
    def _get_icon_path(cls, icon_name):
        """Get absolute path to an icon file."""
        # Get the directory of this file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "icons", icon_name)
        # Convert to forward slashes for Qt compatibility
        return icon_path.replace("\\", "/")

    @classmethod
    def get_stylesheet(cls, theme=None):
        """Get the stylesheet for the specified theme."""
        if theme is None:
            theme = cls.get_current_theme()

        if theme == cls.DARK_THEME:
            stylesheet = cls.DARK_STYLESHEET
            # Replace relative path with absolute path
            checkmark_path = cls._get_icon_path("checkmark_dark.png")
            stylesheet = stylesheet.replace("core/UI/icons/checkmark_dark.png", checkmark_path)
            return stylesheet
        elif theme == cls.GRADIENT_BLUE_PINK_THEME:
            stylesheet = cls.GRADIENT_BLUE_PINK_STYLESHEET
            # Replace relative path with absolute path
            checkmark_path = cls._get_icon_path("checkmark_dark.png")
            stylesheet = stylesheet.replace("core/UI/icons/checkmark_dark.png", checkmark_path)
            return stylesheet
        elif theme == cls.GRADIENT_PURPLE_THEME:
            stylesheet = cls.GRADIENT_PURPLE_STYLESHEET
            # Replace relative path with absolute path
            checkmark_path = cls._get_icon_path("checkmark_dark.png")
            stylesheet = stylesheet.replace("core/UI/icons/checkmark_dark.png", checkmark_path)
            return stylesheet
        else:
            stylesheet = cls.LIGHT_STYLESHEET
            # Replace relative path with absolute path
            checkmark_path = cls._get_icon_path("checkmark_light.png")
            stylesheet = stylesheet.replace("core/UI/icons/checkmark_light.png", checkmark_path)
            return stylesheet

    @classmethod
    def is_dark_mode(cls):
        """Check if dark mode or gradient themes are currently active."""
        current_theme = cls.get_current_theme()
        return current_theme in [cls.DARK_THEME, cls.GRADIENT_BLUE_PINK_THEME, cls.GRADIENT_PURPLE_THEME]

    @classmethod
    def toggle_theme(cls):
        """Toggle between light and dark themes."""
        current_theme = cls.get_current_theme()
        new_theme = cls.LIGHT_THEME if current_theme == cls.DARK_THEME else cls.DARK_THEME
        cls.set_theme(new_theme)
        return new_theme

    @classmethod
    def get_available_themes(cls):
        """Get list of all available theme names."""
        return {
            cls.LIGHT_THEME: "Light Theme",
            cls.DARK_THEME: "Dark Theme",
            cls.GRADIENT_BLUE_PINK_THEME: "Gradient Blue-Pink",
            cls.GRADIENT_PURPLE_THEME: "Gradient Purple"
        }