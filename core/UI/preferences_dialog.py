"""
Preferences Dialog for Spiral Stair UI
Handles user preferences including appearance settings with theme management.
"""
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                               QWidget, QGroupBox, QCheckBox, QPushButton,
                               QDialogButtonBox, QLabel, QComboBox, QLineEdit,
                               QColorDialog)
from PySide6.QtCore import Qt, Signal, QSettings
from PySide6.QtGui import QFont, QColor
from .theme_manager import ThemeManager


class PreferencesDialog(QDialog):
    """Preferences dialog with tabbed interface for future expansion."""

    # Signal emitted when theme changes (matches existing signal)
    theme_changed = Signal(bool)  # bool = is_dark

    # Signal emitted when IBC compliance setting changes
    ibc_compliance_changed = Signal(bool)  # bool = is_enabled

    # Signal emitted when status bar icons visibility changes
    status_bar_icons_changed = Signal(bool)

    # Signals for material and lighting settings (moved from viewer controls)
    material_changed = Signal(str)  # Emits material name
    lighting_changed = Signal(str)  # Emits lighting preset name

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Preferences")
        self.setModal(True)
        self.setMinimumSize(600, 500)  # MUCH larger than before

        # Store original settings for cancel functionality
        self.original_dark_mode = ThemeManager.is_dark_mode()
        self.original_tooltips_enabled = self.get_tooltips_enabled()
        self.original_compliance_enabled = self.get_ibc_compliance_enabled()
        self.original_status_bar_icons_enabled = self.get_status_bar_icons_enabled()
        # For viewer settings, we need to access parent to get viewer settings
        self.original_realtime_updates = getattr(parent, 'realtime_enabled', False) if parent else False
        self.original_show_viewer_startup = getattr(parent, 'viewer_visible', True) if parent else True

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

        # Setup 3D Viewer tab
        viewer_tab = self.setup_viewer_tab()
        self.tab_widget.addTab(viewer_tab, "3D Viewer")

        # Setup other settings tab
        other_tab = self.setup_other_tab()
        self.tab_widget.addTab(other_tab, "Other")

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
        self.dark_mode_checkbox.setToolTip("Enable dark theme for the application")
        self.dark_mode_checkbox.toggled.connect(self.on_dark_mode_toggled)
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
    
    def setup_viewer_tab(self):
        """Setup the 3D viewer preferences tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)  # Add spacing between groups
        layout.setContentsMargins(20, 20, 20, 20)  # Add margins

        # 3D Viewer Settings group
        viewer_group = QGroupBox("3D Viewer Settings")
        viewer_layout = QVBoxLayout(viewer_group)
        viewer_layout.setSpacing(10)

        # Real-time updates checkbox
        self.realtime_checkbox = QCheckBox("Enable real-time viewer updates")
        self.realtime_checkbox.setToolTip("Automatically update viewer when parameters change")
        viewer_layout.addWidget(self.realtime_checkbox)

        # Show viewer on startup checkbox
        self.show_viewer_checkbox = QCheckBox("Show viewer panel on startup")
        self.show_viewer_checkbox.setToolTip("Display 3D viewer when application opens")
        viewer_layout.addWidget(self.show_viewer_checkbox)

        # Wireframe mode checkbox
        self.wireframe_checkbox = QCheckBox("Wireframe mode")
        self.wireframe_checkbox.setToolTip("Display geometry in wireframe mode instead of solid")
        viewer_layout.addWidget(self.wireframe_checkbox)

        # Background color setting
        bg_color_layout = QHBoxLayout()
        bg_color_layout.addWidget(QLabel("Background Color:"))
        self.bg_color_input = QLineEdit()
        self.bg_color_input.setToolTip("Background color (color name or hex code, e.g., '#2a2a2a')")
        self.bg_color_input.setMaximumWidth(150)
        bg_color_layout.addWidget(self.bg_color_input)
        self.bg_color_button = QPushButton("Choose...")
        self.bg_color_button.setMaximumWidth(100)
        self.bg_color_button.clicked.connect(self.choose_background_color)
        bg_color_layout.addWidget(self.bg_color_button)
        bg_color_layout.addStretch()
        viewer_layout.addLayout(bg_color_layout)

        # Mesh color setting
        mesh_color_layout = QHBoxLayout()
        mesh_color_layout.addWidget(QLabel("Mesh Color:"))
        self.mesh_color_input = QLineEdit()
        self.mesh_color_input.setToolTip("Mesh/drawing color (color name or hex code, e.g., 'white')")
        self.mesh_color_input.setMaximumWidth(150)
        mesh_color_layout.addWidget(self.mesh_color_input)
        self.mesh_color_button = QPushButton("Choose...")
        self.mesh_color_button.setMaximumWidth(100)
        self.mesh_color_button.clicked.connect(self.choose_mesh_color)
        mesh_color_layout.addWidget(self.mesh_color_button)
        mesh_color_layout.addStretch()
        viewer_layout.addLayout(mesh_color_layout)

        layout.addWidget(viewer_group)

        # Material Settings group
        material_group = QGroupBox("Material Settings")
        material_layout = QVBoxLayout(material_group)
        material_layout.setSpacing(10)

        # Material selection
        material_select_layout = QHBoxLayout()
        material_select_layout.addWidget(QLabel("Material Preset:"))
        self.material_combo = QComboBox()
        self.material_combo.addItems([
            "Brushed Aluminum",
            "Anodized", 
            "Painted",
            "Galvanized Steel"
        ])
        self.material_combo.setToolTip("Select material finish for 3D rendering")
        self.material_combo.currentTextChanged.connect(self.material_changed.emit)
        material_select_layout.addWidget(self.material_combo)
        material_layout.addLayout(material_select_layout)

        layout.addWidget(material_group)

        # Lighting Settings group  
        lighting_group = QGroupBox("Lighting Settings")
        lighting_layout = QVBoxLayout(lighting_group)
        lighting_layout.setSpacing(10)

        # Lighting selection
        lighting_select_layout = QHBoxLayout()
        lighting_select_layout.addWidget(QLabel("Lighting Preset:"))
        self.lighting_combo = QComboBox()
        self.lighting_combo.addItems([
            "Studio",
            "Outdoor",
            "Presentation"
        ])
        self.lighting_combo.setToolTip("Select lighting preset for 3D rendering")
        self.lighting_combo.currentTextChanged.connect(self.lighting_changed.emit)
        lighting_select_layout.addWidget(self.lighting_combo)
        lighting_layout.addLayout(lighting_select_layout)

        layout.addWidget(lighting_group)
        layout.addStretch()  # Push everything to top

        return tab
    
    def setup_other_tab(self):
        """Setup the other preferences tab."""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)  # Add spacing between groups
        layout.setContentsMargins(20, 20, 20, 20)  # Add margins

        # Other Settings group
        other_group = QGroupBox("Other Settings")
        other_layout = QVBoxLayout(other_group)
        other_layout.setSpacing(10)

        # Placeholder for future settings
        future_label2 = QLabel("(Future settings go here)")
        future_label2.setStyleSheet("color: gray; font-style: italic")
        other_layout.addWidget(future_label2)

        layout.addWidget(other_group)
        layout.addStretch()  # Push everything to top

        return tab

    def on_dark_mode_toggled(self, checked):
        """Handle dark mode checkbox toggle."""
        # Emit signal for live preview
        self.theme_changed.emit(checked)

    def choose_background_color(self):
        """Open color picker for background color."""
        # Get current color from input
        current_color_str = self.bg_color_input.text()
        current_color = QColor(current_color_str) if current_color_str else QColor("#2a2a2a")

        # Open color picker
        color = QColorDialog.getColor(current_color, self, "Choose Background Color")
        if color.isValid():
            self.bg_color_input.setText(color.name())

    def choose_mesh_color(self):
        """Open color picker for mesh color."""
        # Get current color from input
        current_color_str = self.mesh_color_input.text()
        current_color = QColor(current_color_str) if current_color_str else QColor("white")

        # Open color picker
        color = QColorDialog.getColor(current_color, self, "Choose Mesh Color")
        if color.isValid():
            self.mesh_color_input.setText(color.name())

    def load_current_settings(self):
        """Load current settings and initialize UI controls."""
        # Load dark mode setting
        is_dark = ThemeManager.is_dark_mode()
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
        
        # Load viewer settings
        if self.parent() and hasattr(self.parent(), 'realtime_enabled'):
            realtime_enabled = self.parent().realtime_enabled
            self.realtime_checkbox.blockSignals(True)
            self.realtime_checkbox.setChecked(realtime_enabled)
            self.realtime_checkbox.blockSignals(False)

        if self.parent() and hasattr(self.parent(), 'viewer_visible'):
            show_viewer_startup = self.parent().viewer_visible
            self.show_viewer_checkbox.blockSignals(True)
            self.show_viewer_checkbox.setChecked(show_viewer_startup)
            self.show_viewer_checkbox.blockSignals(False)

        # Load viewer options (wireframe, colors) from preferences
        if self.parent() and hasattr(self.parent(), 'preferences_manager'):
            prefs = self.parent().preferences_manager

            # Wireframe mode
            wireframe_mode = prefs.get_preference("viewer.wireframe_mode", True)  # Default ON
            self.wireframe_checkbox.blockSignals(True)
            self.wireframe_checkbox.setChecked(wireframe_mode)
            self.wireframe_checkbox.blockSignals(False)

            # Background color
            bg_color = prefs.get_preference("viewer.background_color", "#2a2a2a")  # Default dark gray
            self.bg_color_input.blockSignals(True)
            self.bg_color_input.setText(bg_color)
            self.bg_color_input.blockSignals(False)

            # Mesh color
            mesh_color = prefs.get_preference("viewer.mesh_color", "white")  # Default white
            self.mesh_color_input.blockSignals(True)
            self.mesh_color_input.setText(mesh_color)
            self.mesh_color_input.blockSignals(False)

            # Material setting - load from preferences or use default
            material_name = prefs.get_preference("viewer.material", "Brushed Aluminum")
            self.material_combo.blockSignals(True)
            self.material_combo.setCurrentText(material_name)
            self.material_combo.blockSignals(False)

            # Lighting setting - load from preferences or use default
            lighting_name = prefs.get_preference("viewer.lighting", "Studio")
            self.lighting_combo.blockSignals(True)
            self.lighting_combo.setCurrentText(lighting_name)
            self.lighting_combo.blockSignals(False)

    def apply_settings(self):
        """Apply current settings without closing dialog."""
        # Apply dark mode setting
        is_dark = self.dark_mode_checkbox.isChecked()
        # Use set_theme instead of set_dark_mode
        if is_dark:
            ThemeManager.set_theme(ThemeManager.DARK_THEME)
        else:
            ThemeManager.set_theme(ThemeManager.LIGHT_THEME)
        self.theme_changed.emit(is_dark)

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
        
        # Apply material and lighting settings
        material_name = self.material_combo.currentText()
        lighting_name = self.lighting_combo.currentText()
        
        # Emit material and lighting change signals
        self.material_changed.emit(material_name)
        self.lighting_changed.emit(lighting_name)
        
        # Apply viewer settings
        # Get parent window to update its settings
        if self.parent():
            # Update real-time setting on parent
            realtime_enabled = self.realtime_checkbox.isChecked()
            self.parent().realtime_enabled = realtime_enabled

            # Update viewer visibility on parent
            show_viewer_on_startup = self.show_viewer_checkbox.isChecked()
            # Don't change visibility immediately, just update the setting
            # The actual visibility will be handled by the parent's logic

            # Update the toggle buttons to reflect the changes
            self.parent().realtime_toggle_button.setChecked(realtime_enabled)
            self.parent().realtime_toggle_button.setText(f"⚙ Real-time: {'ON' if realtime_enabled else 'OFF'}")
            self.parent().update_button.setEnabled(not realtime_enabled)

            # Update viewer visibility toggle
            self.parent().viewer_toggle_button.setChecked(show_viewer_on_startup)
            self.parent().viewer_toggle_button.setText(f"👁 Viewer: {'ON' if show_viewer_on_startup else 'OFF'}")
            self.parent().main_splitter.widget(1).setVisible(show_viewer_on_startup)

            # Apply viewer options (wireframe, colors)
            wireframe_mode = self.wireframe_checkbox.isChecked()
            bg_color = self.bg_color_input.text()
            mesh_color = self.mesh_color_input.text()

            # Update viewer widget with new settings
            if hasattr(self.parent(), 'viewer_widget'):
                self.parent().viewer_widget.set_wireframe_mode(wireframe_mode)
                self.parent().viewer_widget.set_background_color(bg_color)
                self.parent().viewer_widget.set_mesh_color(mesh_color)

            # Save all preferences to file
            if hasattr(self.parent(), 'preferences_manager'):
                self.parent().preferences_manager.set_preference("viewer.realtime_updates", realtime_enabled)
                self.parent().preferences_manager.set_preference("viewer.visible", show_viewer_on_startup)
                self.parent().preferences_manager.set_preference("viewer.wireframe_mode", wireframe_mode)
                self.parent().preferences_manager.set_preference("viewer.background_color", bg_color)
                self.parent().preferences_manager.set_preference("viewer.mesh_color", mesh_color)
                self.parent().preferences_manager.set_preference("viewer.material", material_name)
                self.parent().preferences_manager.set_preference("viewer.lighting", lighting_name)
                self.parent().preferences_manager.save_preferences()

        # Update original settings so cancel won't revert these changes
        self.original_dark_mode = is_dark
        self.original_compliance_enabled = compliance_enabled
        self.original_tooltips_enabled = tooltips_enabled
        # Status bar and zoom settings don't need to be stored as original since they're applied immediately

    def accept_settings(self):
        """Accept and apply settings, then close dialog."""
        self.apply_settings()
        self.accept()

    def cancel_settings(self):
        """Cancel changes and revert to original settings."""
        # Revert to original dark mode if it was changed
        current_dark_mode = ThemeManager.is_dark_mode()
        if current_dark_mode != self.original_dark_mode:
            # Use set_theme instead of set_dark_mode
            if self.original_dark_mode:
                ThemeManager.set_theme(ThemeManager.DARK_THEME)
            else:
                ThemeManager.set_theme(ThemeManager.LIGHT_THEME)
            self.theme_changed.emit(self.original_dark_mode)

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