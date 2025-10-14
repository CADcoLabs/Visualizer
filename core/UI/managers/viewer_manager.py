"""
Manager for 3D viewer functionality.

Handles PyVista viewer initialization, updates, and all viewer-related operations.
Manages lazy loading for performance optimization.
"""
import sys
import os
from typing import Dict, Optional
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QMenuBar, QMenu, QLabel, QMessageBox, QDialog, QSplitter, QPushButton, QSizePolicy
from PySide6.QtCore import QCoreApplication, Signal, QTimer, QThread
from PySide6.QtGui import QFont, QPixmap, QIcon, Qt
from pathlib import Path
from datetime import datetime


class ViewerManager:
    """
    Manages PyVista viewer initialization, updates, and control responses.
    Handles lazy loading for performance optimization.
    """

    def __init__(self, parent_window, orchestrator, visualizer_interface, preferences_manager):
        """
        Initialize the ViewerManager.
        
        Args:
            parent_window: The main UI window that owns this manager
            orchestrator: The viewer orchestrator for generating stair geometry
            visualizer_interface: Interface for converting CadQuery to PyVista
            preferences_manager: Manager for user preferences
        """
        self.parent_window = parent_window
        self.orchestrator = orchestrator
        self.visualizer_interface = visualizer_interface
        self.preferences_manager = preferences_manager

    def ensure_viewer_initialized(self) -> None:
        """
        Lazy initialization of PyVista viewer widget.
        Only creates the heavy PyVista/VTK components when first needed.
        This significantly speeds up application startup.
        """
        if self.parent_window.viewer_widget is None:
            print("Initializing PyVista viewer (lazy load)...")

            # Create the actual viewer widget
            from ..pyvista_viewer_widget import PyVistaViewerWidget
            self.parent_window.viewer_widget = PyVistaViewerWidget()

            # Replace placeholder with actual viewer
            layout = self.parent_window._viewer_placeholder.parent().layout()
            layout.replaceWidget(self.parent_window._viewer_placeholder, self.parent_window.viewer_widget)
            self.parent_window._viewer_placeholder.deleteLater()
            self.parent_window._viewer_placeholder = None

            # Load and apply viewer options
            self.load_viewer_options()

            print("PyVista viewer initialized successfully")

    def generate_default_preview(self):
        """Generate a default preview when the application starts."""
        # Ensure viewer is initialized before generating preview
        self.ensure_viewer_initialized()

        try:
            # Create a default configuration with basic parameters
            default_config = {
                "basic_parameters": {
                    "center_pole_diameter": 6.0,
                    "center_pole_extension": 0.0,
                    "overall_height": 144.0,
                    "outside_diameter": 72.0,
                    "total_rotation": 450.0,
                    "direction": "clockwise",
                    "is_clockwise": True,
                    "mid_landing_enabled": False,
                    "mid_landing_tread_index": -1,
                    "mid_landing_position": 8
                },
                "component_settings": {
                    "center_pole_enabled": True,
                    "treads_enabled": True,
                    "landings_enabled": True,
                    "mid_landing_enabled": False,
                    "handrails_enabled": True,
                    "pickets_enabled": True
                },
                "mid_landing_position": 8,
                "vertical_picket_configuration": {"enabled": True},
                "horizontal_picket_configuration": {"enabled": False},
                "handrail_configuration": {"enabled": True}
            }
            
            # Add any additional modules that might be expected
            default_config["post_configuration"] = {"enabled": False}
            
            # Generate geometry using orchestrator
            assembly = self.orchestrator.generate_complete_stair(default_config)
            mesh = self.visualizer_interface.cadquery_to_pyvista(assembly)
            
            # Apply materials
            material_mapping = self.visualizer_interface._get_default_material_mapping()
            mesh = self.visualizer_interface.apply_materials(mesh, material_mapping)
            
            # Create actors list for the viewer
            actors = [mesh]
            
            # Update viewer
            self.parent_window.viewer_widget.update_geometry(actors)
            
            # Update status
            self.parent_window.status_label.setText("Default preview loaded")
            
        except Exception as e:
            import traceback
            error_msg = f"Error generating default preview: {str(e)}\nTraceback: {traceback.format_exc()}"
            self.parent_window.status_label.setText(f"Error: {str(e)}")
            print(error_msg)

    def update_preview(self, config: Dict) -> None:
        """Update the preview with the given configuration."""
        # Ensure viewer is initialized before updating
        self.ensure_viewer_initialized()

        try:
            # Update status
            self.parent_window.status_label.setText("Generating preview...")
            QApplication.processEvents()  # Force UI update

            # Add any missing parameters that the viewer orchestrator expects
            # Ensure basic parameters are in the right format
            if 'basic_parameters' not in config:
                config['basic_parameters'] = {}
                
            # Make sure required parameters are present with reasonable defaults
            basic_params = config.get('basic_parameters', {})
            if 'total_rotation' not in basic_params:
                basic_params['total_rotation'] = 450.0
            if 'overall_height' not in basic_params:
                basic_params['overall_height'] = 144.0
            if 'outside_diameter' not in basic_params:
                basic_params['outside_diameter'] = 72.0
            if 'center_pole_diameter' not in basic_params:
                basic_params['center_pole_diameter'] = 6.0
            if 'is_clockwise' not in basic_params:
                basic_params['is_clockwise'] = True
            config['basic_parameters'] = basic_params

            # Generate geometry using orchestrator
            assembly = self.orchestrator.generate_complete_stair(config)
            mesh = self.visualizer_interface.cadquery_to_pyvista(assembly)
            
            # For now, just use a basic material mapping
            material_mapping = self.visualizer_interface._get_default_material_mapping()
            mesh = self.visualizer_interface.apply_materials(mesh, material_mapping)
            
            # Create actors list for the viewer
            actors = [mesh]
            
            # Update viewer
            self.parent_window.viewer_widget.update_geometry(actors)

            # Update status
            self.parent_window.status_label.setText("Preview updated")

        except Exception as e:
            import traceback
            error_msg = f"Error: {str(e)}\nTraceback: {traceback.format_exc()}"
            self.parent_window.status_label.setText(f"Error: {str(e)}")
            # Show error dialog
            QMessageBox.critical(self.parent_window, "Preview Generation Error",
                               f"Failed to generate preview:\n{str(e)}")

    def toggle_viewer_visibility(self, visible: bool) -> None:
        """Toggle the visibility of the viewer."""
        self.parent_window.viewer_visible = visible

        if visible:
            # Show viewer
            self.parent_window.viewer_toggle_button.setText("Viewer: ON")
            self.parent_window.main_splitter.widget(1).setVisible(True)
            # Restore last splitter position
            # self.restore_splitter_position()
        else:
            # Hide viewer
            self.parent_window.viewer_toggle_button.setText("Viewer: OFF")
            self.parent_window.main_splitter.widget(1).setVisible(False)

        # Save preference
        self.preferences_manager.set_preference("viewer.visible", visible)
        self.preferences_manager.save_preferences()

    def toggle_realtime_updates(self, enabled: bool) -> None:
        """Toggle real-time updates mode."""
        self.parent_window.realtime_enabled = enabled

        if enabled:
            # Enable real-time mode
            self.parent_window.realtime_toggle_button.setText("Real-time: ON")
            self.parent_window.update_button.setEnabled(False)  # Disable manual update button
            # Connect config change signal to auto-update
            # self.config_manager.config_changed.connect(self.on_config_changed_realtime)
        else:
            # Disable real-time mode
            self.parent_window.realtime_toggle_button.setText("Real-time: OFF")
            self.parent_window.update_button.setEnabled(True)  # Enable manual update button
            # Disconnect config change signal
            # try:
            #     self.config_manager.config_changed.disconnect(self.on_config_changed_realtime)
            # except:
            #     pass

        # Save preference
        self.preferences_manager.set_preference("viewer.realtime_updates", enabled)
        self.preferences_manager.save_preferences()

        # Update preferences dialog if open
        # (Signal to preferences dialog to update checkbox)

    def on_config_changed_realtime(self):
        """Handle config changes in real-time mode - auto-update viewer."""
        if self.parent_window.realtime_enabled:
            # Use a QTimer to debounce rapid changes (wait 500ms after last change)
            if hasattr(self.parent_window, '_realtime_timer'):
                self.parent_window._realtime_timer.stop()
            else:
                self.parent_window._realtime_timer = QTimer()
                self.parent_window._realtime_timer.setSingleShot(True)
                # Connect to the parent window's update method
                self.parent_window._realtime_timer.timeout.connect(self.parent_window.on_update_button_clicked)

            self.parent_window._realtime_timer.start(500)  # 500ms debounce

    def set_view(self, view_name: str) -> None:
        """Set the current view in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_view(view_name)

    def set_material(self, material_name: str) -> None:
        """Set the material in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_material(material_name)

    def set_lighting_preset(self, preset_name: str) -> None:
        """Set the lighting preset in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_lighting_preset(preset_name)

    def set_wireframe_mode(self, enabled: bool) -> None:
        """Set wireframe mode in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_wireframe_mode(enabled)
        # Save preference
        self.preferences_manager.set_preference("viewer.wireframe_mode", enabled)
        self.preferences_manager.save_preferences()
        
    def set_shaded_with_edges_mode(self, enabled: bool) -> None:
        """Set 'shaded with edges' mode in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_shaded_with_edges_mode(enabled)
        # Save preference
        self.preferences_manager.set_preference("viewer.shaded_with_edges_mode", enabled)
        self.preferences_manager.save_preferences()

    def set_background_color(self, color: str) -> None:
        """Set the background color in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_background_color(color)
        # Save preference
        self.preferences_manager.set_preference("viewer.background_color", color)
        self.preferences_manager.save_preferences()

    def set_mesh_color(self, color: str) -> None:
        """Set the mesh color in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_mesh_color(color)
        # Save preference
        self.preferences_manager.set_preference("viewer.mesh_color", color)
        self.preferences_manager.save_preferences()

    def reset_view(self) -> None:
        """Reset the view in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.reset_view()

    def load_viewer_options(self) -> None:
        """
        Load and apply viewer options from preferences.
        Only applies options if viewer is already initialized (lazy load optimization).
        """
        if self.parent_window.viewer_widget is None:
            # Viewer not yet created - options will be applied when initialized
            return

        # Load wireframe mode
        wireframe_mode = self.preferences_manager.get_preference("viewer.wireframe_mode", True)  # Default to True
        self.parent_window.viewer_widget.set_wireframe_mode(wireframe_mode)
        self.parent_window.viewer_controls.wireframe_checkbox.setChecked(wireframe_mode)

        # Load background color
        bg_color = self.preferences_manager.get_preference("viewer.background_color", "#2a2a2a")  # Dark gray default
        self.parent_window.viewer_widget.set_background_color(bg_color)
        # Set combo to match (need to map color back to name)
        self._set_bg_combo_from_color(bg_color)

        # Load mesh color
        mesh_color = self.preferences_manager.get_preference("viewer.mesh_color", "white")  # White default for wireframe
        self.parent_window.viewer_widget.set_mesh_color(mesh_color)
        # Set combo to match
        self._set_mesh_combo_from_color(mesh_color)

    def _set_bg_combo_from_color(self, color: str) -> None:
        """Helper to set background combo based on color value."""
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
        color_map = {
            "silver": "Silver",
            "white": "White",
            "gray": "Gray",
            "#FFD700": "Gold",
            "#CD7F32": "Bronze"
        }
        display_name = color_map.get(color, "White")
        self.parent_window.viewer_controls.mesh_color_combo.setCurrentText(display_name)

    def set_material(self, material_name: str) -> None:
        """Set the material preset in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_material(material_name)
        # Save preference
        self.preferences_manager.set_preference("viewer.material", material_name)
        self.preferences_manager.save_preferences()

    def set_lighting_preset(self, preset_name: str) -> None:
        """Set the lighting preset in the viewer."""
        self.ensure_viewer_initialized()
        self.parent_window.viewer_widget.set_lighting_preset(preset_name)
        # Save preference
        self.preferences_manager.set_preference("viewer.lighting", preset_name)
        self.preferences_manager.save_preferences()

    def clear_viewer(self) -> None:
        """Clear the viewer contents."""
        if self.parent_window.viewer_widget is not None:
            self.parent_window.viewer_widget.clear()

    def on_screenshot_requested(self):
        """Handle screenshot request from viewer controls."""
        self.ensure_viewer_initialized()

        from PySide6.QtWidgets import QFileDialog

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath, _ = QFileDialog.getSaveFileName(
            self.parent_window,
            "Save Screenshot",
            f"spiral_stair_preview_{timestamp}.png",
            "PNG Images (*.png);;JPEG Images (*.jpg *.jpeg)"
        )

        if filepath:
            self.parent_window.viewer_widget.save_screenshot(filepath)

    def cleanup(self):
        """
        Clean up viewer resources to prevent zombie processes.

        This method ensures PyVista/VTK resources are properly released when
        the application closes. Without this, rendering threads and OpenGL
        contexts can hang, causing the Python process to become a zombie.

        Call this from main_ui.py's closeEvent().
        """
        if self.parent_window.viewer_widget is not None:
            try:
                self.parent_window.viewer_widget.cleanup()
                print("ViewerManager: Cleanup completed")
            except Exception as e:
                print(f"ViewerManager: Error during cleanup (safe to ignore): {e}")