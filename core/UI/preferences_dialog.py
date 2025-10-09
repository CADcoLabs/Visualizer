"""
Preferences Dialog for Spiral Stair UI
Handles user preferences including appearance settings with theme management.
"""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                               QWidget, QGroupBox, QCheckBox, QPushButton,
                               QDialogButtonBox, QLabel)
from PySide6.QtCore import Qt, Signal, QSettings
from PySide6.QtGui import QFont
from .theme_manager import ThemeManager


class PreferencesDialog(QDialog):
    """Preferences dialog with tabbed interface for future expansion."""

    # Signal emitted when theme changes (matches existing signal)
    theme_changed = Signal(bool)  # bool = is_dark

    # Signal emitted when IBC compliance setting changes
    ibc_compliance_changed = Signal(bool)  # bool = is_enabled

    # Signal emitted when status bar icons visibility changes
    status_bar_icons_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Preferences")
        self.setModal(True)
        self.setFixedSize(500, 500)

        # Store original settings for cancel functionality
        self.original_is_dark = ThemeManager.is_dark_mode()
        self.original_tooltips_enabled = self.get_tooltips_enabled()
        self.original_compliance_enabled = self.get_ibc_compliance_enabled()
        self.original_status_bar_icons_enabled = self.get_status_bar_icons_enabled()

        self.setup_ui()
        self.load_current_settings()

    def setup_ui(self):
        """Setup the preferences dialog UI."""
        layout = QVBoxLayout(self)

        # Create tab widget for future expansion
        self.tab_widget = QTabWidget()

        # Setup appearance tab
        appearance_tab = self.setup_appearance_tab()
        self.tab_widget.addTab(appearance_tab, "Appearance")

        layout.addWidget(self.tab_widget)

        # Button box with OK, Cancel, Apply
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.Apply
        )

        # Connect button signals
        self.button_box.accepted.connect(self.accept_settings)
        self.button_box.rejected.connect(self.cancel_settings)
        self.button_box.button(QDialogButtonBox.Apply).clicked.connect(self.apply_settings)

        layout.addWidget(self.button_box)

    def setup_appearance_tab(self):
        """Setup the appearance preferences tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)  # Add spacing between groups
        layout.setContentsMargins(20, 20, 20, 20)  # Add margins

        # Theme group
        theme_group = QGroupBox("Theme")
        theme_layout = QVBoxLayout(theme_group)
        theme_layout.setSpacing(10)  # Add spacing within theme group

        # Dark mode checkbox
        self.dark_mode_checkbox = QCheckBox("Dark Mode")
        self.dark_mode_checkbox.setToolTip("Switch between light and dark themes")

        # Connect checkbox to preview functionality
        self.dark_mode_checkbox.toggled.connect(self.on_theme_preview)

        theme_layout.addWidget(self.dark_mode_checkbox)
        
        # Status bar icons visibility checkbox
        self.status_bar_icons_checkbox = QCheckBox("Disable Status Bar")
        self.status_bar_icons_checkbox.setToolTip(
            "Disable all controls on the bottom status bar.\n"
            "Only the theme toggle will remain visible in the lower-left corner."
        )
        
        theme_layout.addWidget(self.status_bar_icons_checkbox)
        layout.addWidget(theme_group)

        # IBC Features group
        ibc_group = QGroupBox("IBC Compliance Features")
        ibc_layout = QVBoxLayout(ibc_group)
        ibc_layout.setSpacing(10)  # Add spacing within IBC group

        # IBC compliance monitoring checkbox
        self.ibc_compliance_checkbox = QCheckBox("IBC Compliance Monitoring")
        self.ibc_compliance_checkbox.setToolTip(
            "Enable real-time IBC building code compliance monitoring.\n"
            "Shows walk space, tread compliance, and other code requirements."
        )

        # IBC tooltips checkbox
        self.ibc_tooltips_checkbox = QCheckBox("Enable IBC Code Tooltips")
        self.ibc_tooltips_checkbox.setToolTip(
            "Show detailed IBC code requirements when hovering over violation indicators (❌)\n"
            "in the IBC Compliance section. Disable this if you prefer cleaner hover behavior."
        )

        ibc_layout.addWidget(self.ibc_compliance_checkbox)
        ibc_layout.addWidget(self.ibc_tooltips_checkbox)
        layout.addWidget(ibc_group)
        
        # AutoCAD Controls group
        autocad_group = QGroupBox("AutoCAD Controls")
        autocad_layout = QVBoxLayout(autocad_group)
        autocad_layout.setSpacing(10)  # Add spacing within AutoCAD controls group
        
        # Zoom extents checkbox
        self.zoom_extents_checkbox = QCheckBox("Enable Zoom Extents Command")
        self.zoom_extents_checkbox.setToolTip(
            "Enable zoom extents functionality using AutoCAD's ZOOM E command.\n"
            "Useful for viewing the complete generated stair assembly."
        )
        
        # Isometric view checkbox
        self.isometric_view_checkbox = QCheckBox("Include Isometric View After Zoom")
        self.isometric_view_checkbox.setToolTip(
            "After zoom extents, switch to isometric view for better 3D visualization.\n"
            "Uses VPOINT command for optimal viewing angle."
        )
        
        autocad_layout.addWidget(self.zoom_extents_checkbox)
        autocad_layout.addWidget(self.isometric_view_checkbox)
        
        # Disable and deselect AutoCAD-specific controls since this is not an AutoCAD utility
        self.zoom_extents_checkbox.setChecked(False)  # Deselect by default
        self.isometric_view_checkbox.setChecked(False)  # Deselect by default
        self.zoom_extents_checkbox.setEnabled(False)
        self.isometric_view_checkbox.setEnabled(False)
        # Make the group box look visually disabled too
        autocad_group.setEnabled(False)
        
        layout.addWidget(autocad_group)
        layout.addStretch()  # Push everything to top

        return tab

    def on_theme_preview(self, is_dark):
        """Handle theme preview when checkbox is toggled."""
        # Apply theme immediately for preview
        self.apply_theme_change(is_dark)

    def apply_theme_change(self, is_dark):
        """Apply the theme change and emit signal."""
        # Save theme setting
        ThemeManager.set_theme(ThemeManager.DARK_THEME if is_dark else ThemeManager.LIGHT_THEME)

        # Emit signal for main UI to apply theme
        self.theme_changed.emit(is_dark)

    def load_current_settings(self):
        """Load current settings and initialize UI controls."""
        # Load theme setting
        is_dark = ThemeManager.is_dark_mode()

        # Set checkbox state without triggering signal during initialization
        self.dark_mode_checkbox.blockSignals(True)
        self.dark_mode_checkbox.setChecked(is_dark)
        self.dark_mode_checkbox.blockSignals(False)

        # Load IBC compliance setting
        compliance_enabled = self.get_ibc_compliance_enabled()
        self.ibc_compliance_checkbox.blockSignals(True)
        self.ibc_compliance_checkbox.setChecked(compliance_enabled)
        self.ibc_compliance_checkbox.blockSignals(False)

        # Load IBC tooltips setting
        tooltips_enabled = self.get_tooltips_enabled()
        self.ibc_tooltips_checkbox.blockSignals(True)
        self.ibc_tooltips_checkbox.setChecked(tooltips_enabled)
        self.ibc_tooltips_checkbox.blockSignals(False)
        
        # Load status bar icons visibility setting
        status_bar_icons_enabled = self.get_status_bar_icons_enabled()
        self.status_bar_icons_checkbox.blockSignals(True)
        self.status_bar_icons_checkbox.setChecked(status_bar_icons_enabled)
        self.status_bar_icons_checkbox.blockSignals(False)
        
        # Load zoom extents setting (but keep disabled for non-AutoCAD utility)
        zoom_enabled = self.get_zoom_extents_enabled()
        self.zoom_extents_checkbox.blockSignals(True)
        self.zoom_extents_checkbox.setChecked(False)  # Force unchecked for non-AutoCAD utility
        self.zoom_extents_checkbox.setEnabled(False)  # Keep disabled
        self.zoom_extents_checkbox.blockSignals(False)
        
        # Load isometric view setting (but keep disabled for non-AutoCAD utility)
        isometric_enabled = self.get_isometric_view_enabled()
        self.isometric_view_checkbox.blockSignals(True)
        self.isometric_view_checkbox.setChecked(False)  # Force unchecked for non-AutoCAD utility
        self.isometric_view_checkbox.setEnabled(False)  # Keep disabled
        self.isometric_view_checkbox.blockSignals(False)

    def apply_settings(self):
        """Apply current settings without closing dialog."""
        is_dark = self.dark_mode_checkbox.isChecked()
        self.apply_theme_change(is_dark)

        # Apply IBC compliance setting
        compliance_enabled = self.ibc_compliance_checkbox.isChecked()
        old_compliance_enabled = self.get_ibc_compliance_enabled()
        self.set_ibc_compliance_enabled(compliance_enabled)

        # Emit signal if setting changed
        if compliance_enabled != old_compliance_enabled:
            self.ibc_compliance_changed.emit(compliance_enabled)

        # Apply IBC tooltips setting
        tooltips_enabled = self.ibc_tooltips_checkbox.isChecked()
        self.set_tooltips_enabled(tooltips_enabled)
        
        # Apply status bar icons visibility setting
        status_bar_icons_enabled = self.status_bar_icons_checkbox.isChecked()
        old_status_bar_icons_enabled = self.get_status_bar_icons_enabled()
        self.set_status_bar_icons_enabled(status_bar_icons_enabled)

        # Emit signal if setting changed
        if status_bar_icons_enabled != old_status_bar_icons_enabled:
            self.status_bar_icons_changed.emit(status_bar_icons_enabled)
        
        # Do not apply AutoCAD-specific settings since this is a non-AutoCAD utility
        # Keep these settings disabled and unchecked
        self.set_zoom_extents_enabled(False)  # Always disable for non-AutoCAD utility
        self.set_isometric_view_enabled(False)  # Always disable for non-AutoCAD utility

        # Update original settings so cancel won't revert these changes
        self.original_is_dark = is_dark
        self.original_compliance_enabled = compliance_enabled
        self.original_tooltips_enabled = tooltips_enabled
        # Status bar and zoom settings don't need to be stored as original since they're applied immediately

    def accept_settings(self):
        """Accept and apply settings, then close dialog."""
        self.apply_settings()
        self.accept()

    def cancel_settings(self):
        """Cancel changes and revert to original settings."""
        # Revert to original theme if it was changed
        current_is_dark = ThemeManager.is_dark_mode()
        if current_is_dark != self.original_is_dark:
            self.apply_theme_change(self.original_is_dark)

        # Revert IBC compliance setting if changed
        current_compliance = self.get_ibc_compliance_enabled()
        if current_compliance != self.original_compliance_enabled:
            self.set_ibc_compliance_enabled(self.original_compliance_enabled)

        # Revert status bar icons setting if changed
        current_status_bar_icons = self.get_status_bar_icons_enabled()
        if current_status_bar_icons != self.original_status_bar_icons_enabled:
            self.set_status_bar_icons_enabled(self.original_status_bar_icons_enabled)
            self.status_bar_icons_changed.emit(self.original_status_bar_icons_enabled)

        self.reject()

    @staticmethod
    def get_tooltips_enabled():
        """Get the current IBC tooltips enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("ibc_tooltips_enabled", True, type=bool)  # Default enabled

    @staticmethod
    def set_tooltips_enabled(enabled):
        """Set the IBC tooltips enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        settings.setValue("ibc_tooltips_enabled", enabled)

    @staticmethod
    def get_ibc_compliance_enabled():
        """Get the current IBC compliance monitoring enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("ibc_compliance_enabled", True, type=bool)  # Default enabled

    @staticmethod
    def set_ibc_compliance_enabled(enabled):
        """Set the IBC compliance monitoring enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        settings.setValue("ibc_compliance_enabled", enabled)

    @staticmethod
    def get_status_bar_icons_enabled():
        """Get the current status bar icons visibility setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("ui/show_status_bar_icons", True, type=bool)  # Default enabled

    @staticmethod
    def set_status_bar_icons_enabled(enabled):
        """Set the status bar icons visibility setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        settings.setValue("ui/show_status_bar_icons", enabled)

    @staticmethod
    def get_zoom_extents_enabled():
        """Get the current zoom extents enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("autocad/zoom_extents_enabled", False, type=bool)  # Default disabled

    @staticmethod
    def set_zoom_extents_enabled(enabled):
        """Set the zoom extents enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        settings.setValue("autocad/zoom_extents_enabled", enabled)

    @staticmethod
    def get_isometric_view_enabled():
        """Get the current isometric view enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        return settings.value("autocad/isometric_view_enabled", False, type=bool)  # Default disabled

    @staticmethod
    def set_isometric_view_enabled(enabled):
        """Set the isometric view enabled setting."""
        settings = QSettings("MulletAluminum", "SpiralStairCreator")
        settings.setValue("autocad/isometric_view_enabled", enabled)