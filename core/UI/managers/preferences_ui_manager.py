"""
Manager for preferences UI operations.

Handles loading and saving of user preferences for UI state.
Separate from core.user_preferences_manager which handles file I/O.
"""
from PySide6.QtWidgets import QMainWindow, QMessageBox, QDialog
from PySide6.QtCore import Qt


class PreferencesUIManager:
    """
    Manages loading and saving of user preferences for UI state.
    Separate from core.user_preferences_manager which handles file I/O.
    """

    def __init__(self, parent_window, preferences_manager):
        """
        Initialize the PreferencesUIManager.
        
        Args:
            parent_window: The main UI window that owns this manager
            preferences_manager: Manager for user preferences
        """
        self.parent_window = parent_window
        self.preferences_manager = preferences_manager

    def load_all_preferences(self) -> None:
        """Load all user preferences and apply to UI."""
        prefs = self.preferences_manager.load_preferences()

        # Window geometry
        if "window" in prefs:
            w = prefs["window"]
            if "width" in w and "height" in w:
                self.parent_window.resize(w["width"], w["height"])
            if "x" in w and "y" in w:
                self.parent_window.move(w["x"], w["y"])
            if w.get("maximized", False):
                self.parent_window.showMaximized()

        # Splitter position
        if "splitter" in prefs:
            s = prefs["splitter"]
            if "ui_panel_width" in s and "viewer_panel_width" in s:
                self.parent_window.main_splitter.setSizes([s["ui_panel_width"], s["viewer_panel_width"]])

        # Viewer visibility
        if "viewer" in prefs:
            v = prefs["viewer"]
            visible = v.get("visible", True)
            self.parent_window.viewer_visible = visible
            self.parent_window.viewer_toggle_button.setChecked(visible)
            self.parent_window.main_splitter.widget(1).setVisible(visible)
            if visible:
                self.parent_window.viewer_toggle_button.setText("👁 Viewer: ON")
            else:
                self.parent_window.viewer_toggle_button.setText("👁 Viewer: OFF")

            # Real-time mode
            realtime = v.get("realtime_updates", False)
            self.parent_window.realtime_enabled = realtime
            self.parent_window.realtime_toggle_button.setChecked(realtime)
            if realtime:
                self.parent_window.realtime_toggle_button.setText("⚙ Real-time: ON")
                self.parent_window.update_button.setEnabled(False)
            else:
                self.parent_window.realtime_toggle_button.setText("⚙ Real-time: OFF")
                self.parent_window.update_button.setEnabled(True)

    def save_all_preferences(self) -> None:
        """Save all current UI state to preferences."""
        # Window geometry
        self.preferences_manager.set_preference("window.width", self.parent_window.width())
        self.preferences_manager.set_preference("window.height", self.parent_window.height())
        self.preferences_manager.set_preference("window.x", self.parent_window.x())
        self.preferences_manager.set_preference("window.y", self.parent_window.y())
        self.preferences_manager.set_preference("window.maximized", self.parent_window.isMaximized())

        # Splitter position
        sizes = self.parent_window.main_splitter.sizes()
        if len(sizes) == 2:
            self.preferences_manager.set_preference("splitter.ui_panel_width", sizes[0])
            self.preferences_manager.set_preference("splitter.viewer_panel_width", sizes[1])

        # Viewer settings
        self.preferences_manager.set_preference("viewer.visible", self.parent_window.viewer_visible)
        self.preferences_manager.set_preference("viewer.realtime_updates", self.parent_window.realtime_enabled)

        # Viewer options (only if viewer was initialized)
        if self.parent_window.viewer_widget is not None:
            self.preferences_manager.set_preference("viewer.wireframe_mode", self.parent_window.viewer_widget.wireframe_mode)
        # Note: background and mesh colors are saved when changed

        # Write to file
        self.preferences_manager.save_preferences()

    def load_window_geometry(self) -> None:
        """Load window geometry preferences."""
        prefs = self.preferences_manager.load_preferences()
        
        if "window" in prefs:
            w = prefs["window"]
            if "width" in w and "height" in w:
                self.parent_window.resize(w["width"], w["height"])
            if "x" in w and "y" in w:
                self.parent_window.move(w["x"], w["y"])
            if w.get("maximized", False):
                self.parent_window.showMaximized()

    def load_splitter_positions(self) -> None:
        """Load splitter position preferences."""
        prefs = self.preferences_manager.load_preferences()
        
        if "splitter" in prefs:
            s = prefs["splitter"]
            if "ui_panel_width" in s and "viewer_panel_width" in s:
                self.parent_window.main_splitter.setSizes([s["ui_panel_width"], s["viewer_panel_width"]])

    def load_viewer_visibility(self) -> None:
        """Load viewer visibility preferences."""
        prefs = self.preferences_manager.load_preferences()
        
        if "viewer" in prefs:
            v = prefs["viewer"]
            visible = v.get("visible", True)
            self.parent_window.viewer_visible = visible
            self.parent_window.viewer_toggle_button.setChecked(visible)
            self.parent_window.main_splitter.widget(1).setVisible(visible)
            if visible:
                self.parent_window.viewer_toggle_button.setText("👁 Viewer: ON")
            else:
                self.parent_window.viewer_toggle_button.setText("👁 Viewer: OFF")

            # Real-time mode
            realtime = v.get("realtime_updates", False)
            self.parent_window.realtime_enabled = realtime
            self.parent_window.realtime_toggle_button.setChecked(realtime)
            if realtime:
                self.parent_window.realtime_toggle_button.setText("⚙ Real-time: ON")
                self.parent_window.update_button.setEnabled(False)
            else:
                self.parent_window.realtime_toggle_button.setText("⚙ Real-time: OFF")
                self.parent_window.update_button.setEnabled(True)

    def save_window_geometry(self) -> None:
        """Save window geometry preferences."""
        self.preferences_manager.set_preference("window.width", self.parent_window.width())
        self.preferences_manager.set_preference("window.height", self.parent_window.height())
        self.preferences_manager.set_preference("window.x", self.parent_window.x())
        self.preferences_manager.set_preference("window.y", self.parent_window.y())
        self.preferences_manager.set_preference("window.maximized", self.parent_window.isMaximized())

    def save_splitter_positions(self) -> None:
        """Save splitter position preferences."""
        sizes = self.parent_window.main_splitter.sizes()
        if len(sizes) == 2:
            self.preferences_manager.set_preference("splitter.ui_panel_width", sizes[0])
            self.preferences_manager.set_preference("splitter.viewer_panel_width", sizes[1])

    def save_viewer_state(self) -> None:
        """Save viewer state preferences."""
        self.preferences_manager.set_preference("viewer.visible", self.parent_window.viewer_visible)
        self.preferences_manager.set_preference("viewer.realtime_updates", self.parent_window.realtime_enabled)

    def show_preferences_dialog(self) -> None:
        """Show the preferences dialog."""
        try:
            # Import Preferences dialog here to avoid circular imports
            from ..preferences_dialog import PreferencesDialog
            # Create and show preferences dialog
            preferences_dialog = PreferencesDialog(self.parent_window)

            # Connect the theme_changed signal to our handler
            preferences_dialog.theme_changed.connect(self.parent_window.on_theme_changed)

            # Connect the status bar icons changed signal
            preferences_dialog.status_bar_icons_changed.connect(self.parent_window.on_status_bar_icons_changed)

            # Connect material and lighting change signals
            preferences_dialog.material_changed.connect(self.parent_window.on_material_changed)
            preferences_dialog.lighting_changed.connect(self.parent_window.on_lighting_changed)

            # Log preferences dialog opening
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log("Preferences dialog opened", "PARAMETER")

            # Show dialog
            result = preferences_dialog.exec()

            # Log result
            if self.parent_window.advanced_tab:
                result_text = "applied" if result == QDialog.Accepted else "cancelled"
                self.parent_window.advanced_tab.add_system_log(f"Preferences dialog {result_text}", "PARAMETER")

        except Exception as e:
            error_msg = f"Error opening preferences: {str(e)}"
            QMessageBox.critical(self.parent_window, "Preferences Error", error_msg)
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log(f"Preferences error: {str(e)}", "ERROR")

    def apply_theme_preferences(self) -> None:
        """Apply theme preferences to the UI."""
        # This functionality is handled in main_ui's on_theme_changed method
        pass

    def _set_bg_combo_from_color(self, color: str) -> None:
        """Helper to set background combo based on color value."""
        # This is a private helper that's called by ViewerManager
        color_map = {
            "lightgray": "Light Gray",
            "darkgray": "Dark Gray",
            "#2a2a2a": "Dark Gray",  # Very dark gray maps to Dark Gray option
            "white": "White",
            "black": "Black",
            "#000080": "Navy Blue"
        }
        display_name = color_map.get(color, "Dark Gray")
        self.parent_window.viewer_controls.bg_color_combo.setCurrentText(display_name)

    def _set_mesh_combo_from_color(self, color: str) -> None:
        """Helper to set mesh combo based on color value."""
        # This is a private helper that's called by ViewerManager
        color_map = {
            "silver": "Silver",
            "white": "White",
            "gray": "Gray",
            "#FFD700": "Gold",
            "#CD7F32": "Bronze"
        }
        display_name = color_map.get(color, "White")
        self.parent_window.viewer_controls.mesh_color_combo.setCurrentText(display_name)