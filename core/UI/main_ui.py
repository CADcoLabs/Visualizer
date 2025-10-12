import sys
import os
import logging
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QHBoxLayout, QMenuBar, QMenu, QLabel, QMessageBox, QDialog, QSplitter, QPushButton, QSizePolicy
from PySide6.QtCore import QCoreApplication, Signal, QTimer
from PySide6.QtGui import QFont, QPixmap, QIcon, Qt
from pathlib import Path

# Import tab components
from .basic_parameters_tab import BasicParametersTab
from .pickets_tab import PicketsTab
from .generate_tab import GenerateTab
from .advanced_settings_tab import AdvancedSettingsTab
from .theme_manager import ThemeManager

# Import CSV functionality
from .csv_export_dialog import CSVExportDialog
from .csv_import_dialog import CSVImportDialog

# Import Preferences dialog
from .preferences_dialog import PreferencesDialog

# Import Status Bar Manager
from .status_bar_manager import StatusBarManager

# Import viewer components
from .pyvista_viewer_widget import PyVistaViewerWidget
from .viewer_controls_panel import ViewerControlsPanel
from core.user_preferences_manager import UserPreferencesManager
from core.preview_orchestrator import PreviewOrchestrator

# Conditionally import handrail_tab
try:
    from .handrail_tab import HandrailTab
    HANDRAIL_TAB_AVAILABLE = True
except ImportError:
    HandrailTab = None
    HANDRAIL_TAB_AVAILABLE = False


def validate_environment():
    """
    Validate that we're running in proper Git Bash environment for AutoCAD COM.
    Based on proven patterns from Original_UnAltered system.
    """
    # Setup logging
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    logger = logging.getLogger(__name__)
    
    logger.info("=== New_UI Environment Validation ===")
    logger.info("Git Bash Implementation - Enhanced AutoCAD COM reliability")
    
    # Check if we're in mock mode (any environment OK)
    mock_mode = os.environ.get('AUTOCAD_MOCK_MODE', 'false').lower() == 'true'
    logger.info(f"AutoCAD Mock Mode: {mock_mode}")
    
    # Log to Advanced Settings if available
    from .advanced_settings_tab import AdvancedSettingsTab
    AdvancedSettingsTab.log_system_event("Environment validation started", "VALIDATION")
    AdvancedSettingsTab.log_system_event(f"AutoCAD Mock Mode: {mock_mode}", "VALIDATION")
    
    if mock_mode:
        logger.info("✅ Running in Mock Mode - environment validation skipped")
        logger.info("   Mock mode works in any shell environment")
        AdvancedSettingsTab.log_system_event("Mock mode detected - environment validation skipped", "VALIDATION")
        return True
    
    # For real AutoCAD mode, check for Git Bash environment
    logger.info("🔍 Real AutoCAD mode - validating Git Bash environment...")
    AdvancedSettingsTab.log_system_event("Real AutoCAD mode - validating Git Bash environment", "VALIDATION")
    
    # Git Bash sets specific environment variables
    git_bash_indicators = ['MSYSTEM', 'MINGW_PREFIX', 'SHELL']
    detected_indicators = [var for var in git_bash_indicators if var in os.environ]
    in_git_bash = len(detected_indicators) > 0
    
    if in_git_bash:
        logger.info(f"✅ Git Bash environment detected - AutoCAD COM ready")
        logger.info(f"   Detected indicators: {detected_indicators}")
        logger.info("   This environment provides optimal AutoCAD COM reliability")
        AdvancedSettingsTab.log_system_event(f"Git Bash environment detected: {detected_indicators}", "VALIDATION")
        AdvancedSettingsTab.log_system_event("AutoCAD COM ready - optimal reliability expected", "VALIDATION")
    else:
        logger.warning("⚠️  Not running in Git Bash environment - AutoCAD COM may fail")
        AdvancedSettingsTab.log_system_event("Not in Git Bash environment - AutoCAD COM may fail", "WARNING")
        logger.warning("   Windows CMD causes 'Invalid class string' errors")
        logger.warning("   For reliable AutoCAD integration, use: core/UI/launch_ui_direct.bat")
        logger.warning("   Or set AUTOCAD_MOCK_MODE=true for development")
    
    logger.info("=== Environment Validation Complete ===")
    return True


class SpiralStairUI(QMainWindow):
    """
    Modular PySide6 Spiral Stair Generator UI with component-based tabs.
    Each tab is a separate component for maintainability and reduced file size.
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mullet's Aluminum Products, INC  -  Spiral Stair Spec Calculator v1.0.6b")
        self.setMinimumSize(1200, 800)  # Changed to allow resizing
        
        # Create a single orchestrator instance to be reused
        from core.orchestrator import MasterStairOrchestrator
        self.orchestrator = MasterStairOrchestrator()
        
        # Create viewer orchestrator for 3D visualization
        self.viewer_orchestrator = PreviewOrchestrator()
        
        # Create visualizer interface for 3D rendering
        from core.visualizer_interface import VisualizerInterface
        self.visualizer_interface = VisualizerInterface()

        # Tab components
        self.basic_tab = None
        self.pickets_tab = None
        self.generate_tab = None
        self.handrail_tab = None
        self.advanced_tab = None
        
        # Status bar manager
        self.status_bar_manager = None
        
        # Viewer components
        self.preferences_manager = UserPreferencesManager()
        self.realtime_enabled = False
        self.viewer_visible = True
        self.update_button = None
        self.viewer_toggle_button = None
        self.realtime_toggle_button = None
        self.status_label = None
        self.main_splitter = None
        self.viewer_widget = None
        self.viewer_controls = None
        
        self.setup_ui()
        self.connect_tab_signals()
        self.connect_viewer_signals()
        
        # Load user preferences and apply
        self.load_preferences()

        # Apply the saved theme after UI is initialized
        is_dark = ThemeManager.is_dark_mode()
        self.on_theme_changed(is_dark)

        # NOTE: Viewer options are loaded lazily when viewer is first initialized
        # This speeds up startup by deferring heavy PyVista/VTK initialization

        # Generate initial default preview if viewer is visible
        if self.viewer_visible:
            # Use a QTimer to delay the default preview generation until UI is fully loaded
            QTimer.singleShot(100, self.generate_default_preview)
    
    def _ensure_viewer_initialized(self):
        """
        Lazy initialization of PyVista viewer widget.
        Only creates the heavy PyVista/VTK components when first needed.
        This significantly speeds up application startup.
        """
        if self.viewer_widget is None:
            print("Initializing PyVista viewer (lazy load)...")

            # Create the actual viewer widget
            self.viewer_widget = PyVistaViewerWidget()

            # Replace placeholder with actual viewer
            layout = self._viewer_placeholder.parent().layout()
            layout.replaceWidget(self._viewer_placeholder, self.viewer_widget)
            self._viewer_placeholder.deleteLater()
            self._viewer_placeholder = None

            # Load and apply viewer options
            self.load_viewer_options()

            print("PyVista viewer initialized successfully")

    def create_existing_ui_panel(self):
        """Create the existing UI panel with tabs."""
        # Create widget for the left panel containing existing UI
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)  # Remove extra margins

        # Tab widget
        self.tabs = QTabWidget()
        # Allow the tab widget to expand both horizontally and vertically
        self.tabs.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # Tab styling is handled by ThemeManager - no hardcoded styles
        left_layout.addWidget(self.tabs, 1)  # Expand to fill remaining space
        self.setup_tab_components()

        return left_panel

    def create_bottom_bar(self) -> QWidget:
        """Create the bottom bar with Update button, toggles, and status."""

        bottom_bar = QWidget()
        bottom_layout = QHBoxLayout(bottom_bar)
        bottom_layout.setContentsMargins(5, 5, 5, 5)

        # Create a container for the centered buttons
        buttons_container = QWidget()
        buttons_layout = QHBoxLayout(buttons_container)
        buttons_layout.setContentsMargins(0, 0, 0, 0)  # No extra margins around the button container
        
        # Refresh button (triggers manual preview generation)
        self.update_button = QPushButton("🔄 Refresh")
        self.update_button.setCheckable(False)  # Not a toggle - just an action button
        self.update_button.setToolTip("Regenerate 3D preview with current parameters")
        self.update_button.clicked.connect(self.on_update_button_clicked)
        buttons_layout.addWidget(self.update_button)

        # Add small spacing between buttons
        buttons_layout.addSpacing(10)

        # Viewer visibility toggle
        self.viewer_toggle_button = QPushButton("Viewer: ON")
        self.viewer_toggle_button.setCheckable(True)
        self.viewer_toggle_button.setChecked(True)
        self.viewer_toggle_button.setToolTip("Show/hide 3D viewer panel")
        self.viewer_toggle_button.clicked.connect(self.on_viewer_toggle_clicked)
        buttons_layout.addWidget(self.viewer_toggle_button)

        # Add small spacing between buttons
        buttons_layout.addSpacing(10)

        # Real-time update toggle
        self.realtime_toggle_button = QPushButton("Real-time: OFF")
        self.realtime_toggle_button.setCheckable(True)
        self.realtime_toggle_button.setChecked(False)
        self.realtime_toggle_button.setToolTip("Enable/disable automatic viewer updates")
        self.realtime_toggle_button.clicked.connect(self.on_realtime_toggle_clicked)
        buttons_layout.addWidget(self.realtime_toggle_button)

        # Add stretch to push the buttons container to the center
        bottom_layout.addStretch()
        bottom_layout.addWidget(buttons_container)
        bottom_layout.addStretch()

        # Status label - pushed to the far right
        bottom_layout.addStretch()  # This pushes the status label to the right edge
        self.status_label = QLabel("Ready")
        bottom_layout.addWidget(self.status_label)

        return bottom_bar
    
    def generate_default_preview(self):
        """Generate a default preview when the application starts."""
        # Ensure viewer is initialized before generating preview
        self._ensure_viewer_initialized()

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
            assembly = self.viewer_orchestrator.generate_complete_stair(default_config)
            mesh = self.visualizer_interface.cadquery_to_pyvista(assembly)
            
            # Apply materials
            material_mapping = self.visualizer_interface._get_default_material_mapping()
            mesh = self.visualizer_interface.apply_materials(mesh, material_mapping)
            
            # Create actors list for the viewer
            actors = [mesh]
            
            # Update viewer
            self.viewer_widget.update_geometry(actors)
            
            # Update status
            self.status_label.setText("Default preview loaded")
            
        except Exception as e:
            import traceback
            error_msg = f"Error generating default preview: {str(e)}\nTraceback: {traceback.format_exc()}"
            self.status_label.setText(f"Error: {str(e)}")
            print(error_msg)
    
    def connect_viewer_signals(self):
        """Connect signals from viewer controls and config changes."""

        # Viewer controls signals
        self.viewer_controls.view_changed.connect(self.on_view_changed)
        self.viewer_controls.material_changed.connect(self.on_material_changed)
        self.viewer_controls.lighting_changed.connect(self.on_lighting_changed)
        self.viewer_controls.screenshot_requested.connect(self.on_screenshot_requested)
        self.viewer_controls.reset_view_requested.connect(self.on_reset_view_requested)
        self.viewer_controls.wireframe_toggled.connect(self.on_wireframe_toggled)
        self.viewer_controls.background_color_changed.connect(self.on_background_color_changed)
        self.viewer_controls.mesh_color_changed.connect(self.on_mesh_color_changed)

        # Config change signal (if real-time mode enabled)
        # Assuming you have a config manager that emits a signal when config changes
        # self.config_manager.config_changed.connect(self.on_config_changed)
    
    def on_update_button_clicked(self):
        """Handle Update button click - generate and display preview."""
        # Ensure viewer is initialized before updating
        self._ensure_viewer_initialized()

        try:
            # Update status
            self.status_label.setText("Generating preview...")
            QApplication.processEvents()  # Force UI update

            # Get current configuration from all tabs
            config = self.get_full_configuration()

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
            assembly = self.viewer_orchestrator.generate_complete_stair(config)
            mesh = self.visualizer_interface.cadquery_to_pyvista(assembly)
            
            # For now, just use a basic material mapping
            material_mapping = self.visualizer_interface._get_default_material_mapping()
            mesh = self.visualizer_interface.apply_materials(mesh, material_mapping)
            
            # Create actors list for the viewer
            actors = [mesh]
            
            # Update viewer
            self.viewer_widget.update_geometry(actors)

            # Update status
            self.status_label.setText("Preview updated")

        except Exception as e:
            import traceback
            error_msg = f"Error: {str(e)}\nTraceback: {traceback.format_exc()}"
            self.status_label.setText(f"Error: {str(e)}")
            # Show error dialog
            QMessageBox.critical(self, "Preview Generation Error",
                               f"Failed to generate preview:\n{str(e)}")
    
    def on_viewer_toggle_clicked(self, checked: bool):
        """Handle viewer visibility toggle."""

        self.viewer_visible = checked

        if checked:
            # Show viewer
            self.viewer_toggle_button.setText("Viewer: ON")
            self.main_splitter.widget(1).setVisible(True)
            # Restore last splitter position
            # self.restore_splitter_position()
        else:
            # Hide viewer
            self.viewer_toggle_button.setText("Viewer: OFF")
            self.main_splitter.widget(1).setVisible(False)

        # Save preference
        self.preferences_manager.set_preference("viewer.visible", checked)
        self.preferences_manager.save_preferences()
    
    def on_realtime_toggle_clicked(self, checked: bool):
        """Handle real-time update mode toggle."""

        self.realtime_enabled = checked

        if checked:
            # Enable real-time mode
            self.realtime_toggle_button.setText("Real-time: ON")
            self.update_button.setEnabled(False)  # Disable manual update button
            # Connect config change signal to auto-update
            # self.config_manager.config_changed.connect(self.on_config_changed_realtime)
        else:
            # Disable real-time mode
            self.realtime_toggle_button.setText("Real-time: OFF")
            self.update_button.setEnabled(True)  # Enable manual update button
            # Disconnect config change signal
            # try:
            #     self.config_manager.config_changed.disconnect(self.on_config_changed_realtime)
            # except:
            #     pass

        # Save preference
        self.preferences_manager.set_preference("viewer.realtime_updates", checked)
        self.preferences_manager.save_preferences()

        # Update preferences dialog if open
        # (Signal to preferences dialog to update checkbox)
    
    def on_config_changed_realtime(self):
        """Handle config changes in real-time mode - auto-update viewer."""

        if self.realtime_enabled:
            # Use a QTimer to debounce rapid changes (wait 500ms after last change)
            if hasattr(self, '_realtime_timer'):
                self._realtime_timer.stop()
            else:
                self._realtime_timer = QTimer()
                self._realtime_timer.setSingleShot(True)
                self._realtime_timer.timeout.connect(self.on_update_button_clicked)

            self._realtime_timer.start(500)  # 500ms debounce
    
    def load_preferences(self):
        """Load user preferences and apply to UI."""

        prefs = self.preferences_manager.load_preferences()

        # Window geometry
        if "window" in prefs:
            w = prefs["window"]
            if "width" in w and "height" in w:
                self.resize(w["width"], w["height"])
            if "x" in w and "y" in w:
                self.move(w["x"], w["y"])
            if w.get("maximized", False):
                self.showMaximized()

        # Splitter position
        if "splitter" in prefs:
            s = prefs["splitter"]
            if "ui_panel_width" in s and "viewer_panel_width" in s:
                self.main_splitter.setSizes([s["ui_panel_width"], s["viewer_panel_width"]])

        # Viewer visibility
        if "viewer" in prefs:
            v = prefs["viewer"]
            visible = v.get("visible", True)
            self.viewer_visible = visible
            self.viewer_toggle_button.setChecked(visible)
            self.main_splitter.widget(1).setVisible(visible)
            if visible:
                self.viewer_toggle_button.setText("👁 Viewer: ON")
            else:
                self.viewer_toggle_button.setText("👁 Viewer: OFF")

            # Real-time mode
            realtime = v.get("realtime_updates", False)
            self.realtime_enabled = realtime
            self.realtime_toggle_button.setChecked(realtime)
            if realtime:
                self.realtime_toggle_button.setText("⚙ Real-time: ON")
                self.update_button.setEnabled(False)
            else:
                self.realtime_toggle_button.setText("⚙ Real-time: OFF")
                self.update_button.setEnabled(True)
    
    def load_viewer_options(self):
        """
        Load and apply viewer options from preferences.
        Only applies options if viewer is already initialized (lazy load optimization).
        """
        if self.viewer_widget is None:
            # Viewer not yet created - options will be applied when initialized
            return

        # Load wireframe mode
        wireframe_mode = self.preferences_manager.get_preference("viewer.wireframe_mode", True)  # Default to True
        self.viewer_widget.set_wireframe_mode(wireframe_mode)
        self.viewer_controls.wireframe_checkbox.setChecked(wireframe_mode)

        # Load background color
        bg_color = self.preferences_manager.get_preference("viewer.background_color", "#2a2a2a")  # Dark gray default
        self.viewer_widget.set_background_color(bg_color)
        # Set combo to match (need to map color back to name)
        self._set_bg_combo_from_color(bg_color)

        # Load mesh color
        mesh_color = self.preferences_manager.get_preference("viewer.mesh_color", "white")  # White default for wireframe
        self.viewer_widget.set_mesh_color(mesh_color)
        # Set combo to match
        self._set_mesh_combo_from_color(mesh_color)

    def _set_bg_combo_from_color(self, color):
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
        self.viewer_controls.bg_color_combo.setCurrentText(display_name)

    def _set_mesh_combo_from_color(self, color):
        """Helper to set mesh combo based on color value."""
        color_map = {
            "silver": "Silver",
            "white": "White",
            "gray": "Gray",
            "#FFD700": "Gold",
            "#CD7F32": "Bronze"
        }
        display_name = color_map.get(color, "White")
        self.viewer_controls.mesh_color_combo.setCurrentText(display_name)

    def save_preferences(self):
        """Save current UI state to preferences."""

        # Window geometry
        self.preferences_manager.set_preference("window.width", self.width())
        self.preferences_manager.set_preference("window.height", self.height())
        self.preferences_manager.set_preference("window.x", self.x())
        self.preferences_manager.set_preference("window.y", self.y())
        self.preferences_manager.set_preference("window.maximized", self.isMaximized())

        # Splitter position
        sizes = self.main_splitter.sizes()
        if len(sizes) == 2:
            self.preferences_manager.set_preference("splitter.ui_panel_width", sizes[0])
            self.preferences_manager.set_preference("splitter.viewer_panel_width", sizes[1])

        # Viewer settings
        self.preferences_manager.set_preference("viewer.visible", self.viewer_visible)
        self.preferences_manager.set_preference("viewer.realtime_updates", self.realtime_enabled)

        # Viewer options (only if viewer was initialized)
        if self.viewer_widget is not None:
            self.preferences_manager.set_preference("viewer.wireframe_mode", self.viewer_widget.wireframe_mode)
        # Note: background and mesh colors are saved when changed

        # Write to file
        self.preferences_manager.save_preferences()
    
    def closeEvent(self, event):
        """Handle application close - save preferences."""

        self.save_preferences()
        event.accept()
    
    def on_reset_all_defaults(self):
        """
        Handle reset all defaults request from Basic Parameters tab.
        This resets the entire application to a fresh state - parameters, UI state,
        logs, progress bars, and all generation artifacts.
        """
        # Log reset operation
        if self.advanced_tab:
            self.advanced_tab.add_system_log("Reset all defaults requested - resetting to fresh application state", "PARAMETER")

        print("Resetting all defaults to fresh application state...")

        # Reset all parameter tabs to their default values
        if self.basic_tab:
            self.basic_tab.reset_to_defaults()

        if self.pickets_tab:
            self.pickets_tab.reset_to_defaults()

        if self.handrail_tab:
            self.handrail_tab.reset_to_defaults()

        if self.advanced_tab:
            self.advanced_tab.reset_to_defaults()

        # Reset Generate tab UI state (progress bar, logs, specifications)
        if self.generate_tab:
            self.generate_tab.reset_to_defaults()

        # Clear Advanced Settings logs for a truly fresh start
        if self.advanced_tab:
            self.advanced_tab.clear_details()

        # Clear viewer (only if initialized)
        if self.viewer_widget is not None:
            self.viewer_widget.clear()

        # Reset viewer settings to defaults
        self.viewer_controls.reset_to_defaults()
        
        # Update status to indicate viewer is cleared
        self.status_label.setText("Viewer cleared - ready for new design")

        # Log completion of reset
        if self.advanced_tab:
            self.advanced_tab.add_system_log("Application reset to fresh state - all defaults restored", "PARAMETER")

        print("Application reset to fresh state successfully")
    
    def on_view_changed(self, view):
        """Handle view change from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.set_view(view)

    def on_material_changed(self, material):
        """Handle material change from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.set_material(material)

    def on_lighting_changed(self, lighting_preset):
        """Handle lighting preset change from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.set_lighting_preset(lighting_preset)

    def on_screenshot_requested(self):
        """Handle screenshot request from viewer controls."""
        self._ensure_viewer_initialized()

        from PySide6.QtWidgets import QFileDialog
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Save Screenshot",
            f"spiral_stair_preview_{timestamp}.png",
            "PNG Images (*.png);;JPEG Images (*.jpg *.jpeg)"
        )

        if filepath:
            self.viewer_widget.save_screenshot(filepath)

    def on_reset_view_requested(self):
        """Handle reset view request from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.reset_view()

    def on_wireframe_toggled(self, enabled: bool):
        """Handle wireframe mode toggle from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.set_wireframe_mode(enabled)
        # Save preference
        self.preferences_manager.set_preference("viewer.wireframe_mode", enabled)
        self.preferences_manager.save_preferences()

    def on_background_color_changed(self, color: str):
        """Handle background color change from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.set_background_color(color)
        # Save preference
        self.preferences_manager.set_preference("viewer.background_color", color)
        self.preferences_manager.save_preferences()

    def on_mesh_color_changed(self, color: str):
        """Handle mesh color change from viewer controls."""
        self._ensure_viewer_initialized()
        self.viewer_widget.set_mesh_color(color)
        # Save preference
        self.preferences_manager.set_preference("viewer.mesh_color", color)
        self.preferences_manager.save_preferences()

    def on_export_screenshot(self):
        """Handle export screenshot menu action."""
        self._ensure_viewer_initialized()

        from PySide6.QtWidgets import QFileDialog
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Export Screenshot",
            f"spiral_stair_preview_{timestamp}.png",
            "PNG Images (*.png);;JPEG Images (*.jpg *.jpeg)"
        )

        if filepath:
            success = self.viewer_widget.save_screenshot(filepath)
            if success:
                self.status_label.setText(f"Screenshot saved: {filepath}")
            else:
                self.status_label.setText("Screenshot failed")
                QMessageBox.critical(self, "Export Error", f"Failed to save screenshot:\n{filepath}")
    
    def on_export_3d_model(self, format_type):
        """Handle export 3D model menu action."""
        from PySide6.QtWidgets import QFileDialog
        from datetime import datetime
        
        # Get the current configuration
        config = self.get_full_configuration()
        
        # Generate assembly
        try:
            assembly = self.viewer_orchestrator.generate_complete_stair(config)
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Failed to generate model for export:\n{str(e)}")
            return
        
        # Create file dialog with appropriate filter
        format_filters = {
            "stl": "STL Files (*.stl)",
            "obj": "OBJ Files (*.obj)",
            "ply": "PLY Files (*.ply)"
        }
        
        default_filter = format_filters.get(format_type, "STL Files (*.stl)")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filepath, _ = QFileDialog.getSaveFileName(
            self,
            f"Export 3D Model ({format_type.upper()})",
            f"spiral_stair_model_{timestamp}.{format_type}",
            f"{format_filters[format_type]};;All Files (*)"
        )
        
        if filepath:
            try:
                # Use cadquery to export
                import cadquery as cq
                cq.exporters.export(assembly, filepath)
                
                self.status_label.setText(f"3D model exported: {filepath}")
                QMessageBox.information(self, "Export Success", f"3D model exported successfully:\n{filepath}")
            except Exception as e:
                self.status_label.setText("3D export failed")
                QMessageBox.critical(self, "Export Error", f"Failed to export 3D model:\n{str(e)}")
    
    def setup_ui(self):
        """Setup the main UI structure with QSplitter."""
        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 0, 15, 2)  # Add minimal bottom margin for status bar
        
        # Add spacing above logo (0.125" = 12px at 96 DPI)
        main_layout.addSpacing(12)
        
        # Logo - positioned tight to menu bar
        self.logo_label = QLabel()
        self.update_logo()  # Set initial logo based on current theme
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.logo_label)

        # Add spacing below logo (0.125" = 12px at 96 DPI)
        main_layout.addSpacing(12)

        # Create horizontal splitter
        self.main_splitter = QSplitter(Qt.Horizontal)

        # LEFT PANEL: Existing UI (all current tabs, inputs, IBC box)
        left_panel = self.create_existing_ui_panel()  # Your existing UI creation code
        self.main_splitter.addWidget(left_panel)

        # RIGHT PANEL: New 3D viewer area
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(5, 5, 5, 5)

        # Viewer controls panel (camera, material, lighting buttons)
        self.viewer_controls = ViewerControlsPanel()
        right_layout.addWidget(self.viewer_controls)

        # PyVista viewer widget - LAZY INITIALIZATION for faster startup
        # Only create the heavy PyVista/VTK widget when first needed
        self.viewer_widget = None
        self._viewer_placeholder = QWidget()  # Placeholder until viewer is created
        right_layout.addWidget(self._viewer_placeholder)

        self.main_splitter.addWidget(right_panel)

        # Set splitter sizes (55/45 ratio initially to give more space to the 3D viewer)
        # Example: if window is 1400px wide, left=560px, right=840px -> adjusted to 616px, 784px
        self.main_splitter.setSizes([500, 900])

        # Set minimum sizes
        left_panel.setMinimumWidth(560)  # Current static UI width
        left_panel.setMinimumHeight(600)  # Minimum height to prevent smashed layout
        right_panel.setMinimumWidth(400)  # Minimum viewer width
        right_panel.setMinimumHeight(600)  # Minimum viewer height

        # Add splitter to main layout with stretch to allow expansion
        main_layout.addWidget(self.main_splitter, 1)  # Give it stretch factor

        # Menu bar
        self.setup_menu()
        
        # BOTTOM BAR: Update button, toggles, status
        bottom_bar = self.create_bottom_bar()
        main_layout.addWidget(bottom_bar, 0)  # Don't expand this widget
        
        # Status bar
        self.setup_status_bar()
    
    def setup_tab_components(self):
        """Create and add all tab components."""
        # Basic Parameters tab
        self.basic_tab = BasicParametersTab()
        self.tabs.addTab(self.basic_tab, "  BASIC PARAMETERS  ")
        # Add icon for Basic Parameters tab
        icon = QIcon("core/UI/icons/parameters.png")
        self.tabs.setTabIcon(self.tabs.indexOf(self.basic_tab), icon)

        # Pickets tab
        self.pickets_tab = PicketsTab()
        self.tabs.addTab(self.pickets_tab, "  PICKETS  ")
        # Add icon for Pickets tab
        icon = QIcon("core/UI/icons/pickets.png")
        self.tabs.setTabIcon(self.tabs.indexOf(self.pickets_tab), icon)

        # Handrail tab (conditional)
        if HANDRAIL_TAB_AVAILABLE:
            self.handrail_tab = HandrailTab()
            self.tabs.addTab(self.handrail_tab, "  HANDRAIL SYSTEM  ")
            # Add icon for Handrail tab
            icon = QIcon("core/UI/icons/handrail.png")
            self.tabs.setTabIcon(self.tabs.indexOf(self.handrail_tab), icon)
        else:
            self.handrail_tab = None

        # Advanced Settings tab
        self.advanced_tab = AdvancedSettingsTab()
        self.tabs.addTab(self.advanced_tab, "  ADVANCED SETTINGS  ")
        # Add icon for Advanced Settings tab
        icon = QIcon("core/UI/icons/settings.png")
        self.tabs.setTabIcon(self.tabs.indexOf(self.advanced_tab), icon)

        # Generate tab
        self.generate_tab = GenerateTab()
        self.tabs.addTab(self.generate_tab, "  GENERATE  ")
        # Add icon for Generate tab
        icon = QIcon("core/UI/icons/generate.png")
        self.tabs.setTabIcon(self.tabs.indexOf(self.generate_tab), icon)

        # Add attribute aliases for test compatibility
        # These provide direct access to commonly used UI components
        self.center_pole_combo = self.basic_tab.center_pole_combo
        self.generate_progress_bar = self.generate_tab.generate_progress_bar
        self.build_details_text = self.generate_tab.build_details_text
    
    def connect_tab_signals(self):
        """Connect signals between tab components and main UI."""
        # Connect parameter change signals
        if self.basic_tab:
            self.basic_tab.parameters_changed.connect(self.on_parameters_changed)
            self.basic_tab.component_visibility_changed.connect(self.on_component_visibility_changed)
            self.basic_tab.reset_all_defaults.connect(self.on_reset_all_defaults)

        if self.pickets_tab:
            self.pickets_tab.parameters_changed.connect(self.on_parameters_changed)
            # Connect pickets checkbox synchronization
            self.pickets_tab.pickets_checkbox.stateChanged.connect(self.sync_pickets_checkbox_to_basic)
            self.basic_tab.pickets_checkbox.stateChanged.connect(self.sync_pickets_checkbox_from_basic)

        if self.handrail_tab:
            self.handrail_tab.parameters_changed.connect(self.on_parameters_changed)
            # Connect handrail checkbox synchronization
            self.handrail_tab.handrail_checkbox.stateChanged.connect(self.sync_handrail_checkbox_to_basic)
            self.basic_tab.handrail_checkbox.stateChanged.connect(self.sync_handrail_checkbox_from_basic)

        if self.advanced_tab:
            self.advanced_tab.parameters_changed.connect(self.on_parameters_changed)
            self.advanced_tab.mock_mode_changed.connect(self.on_mock_mode_changed)

        if self.generate_tab:
            self.generate_tab.generation_requested.connect(self.on_generation_requested)
            # Connect generation status updates to advanced settings logging
            self.generate_tab.status_message_sent.connect(self.forward_status_to_advanced_tab)

        # Connect tab change signal to report parameter changes
        self.tabs.currentChanged.connect(self.on_tab_changed)
    
    def on_parameters_changed(self):
        """Handle parameter changes from any tab."""
        # This could update the Generate tab specifications in real-time
        # Specific parameter changes are now logged only when tabs are switched

        # If real-time mode is enabled, trigger viewer update with debouncing
        if self.realtime_enabled and self.viewer_visible:
            self.on_config_changed_realtime()

    def on_component_visibility_changed(self):
        """Handle component visibility changes - always triggers immediate update."""
        # Component visibility changes always trigger update, regardless of real-time mode
        # Users expect immediate visual feedback when toggling components on/off
        if self.viewer_visible:
            self.on_update_button_clicked()

    def sync_handrail_checkbox_to_basic(self, state):
        """Sync handrail checkbox state from handrail_tab to basic_parameters_tab."""
        if self.handrail_tab and self.basic_tab:
            # Temporarily block signals to prevent circular updates
            self.basic_tab.handrail_checkbox.blockSignals(True)
            self.basic_tab.handrail_checkbox.setChecked(self.handrail_tab.handrail_checkbox.isChecked())
            # Update enabled/disabled state based on checkbox
            enabled = self.handrail_tab.handrail_checkbox.isChecked()
            self.basic_tab.handrail_checkbox.setEnabled(enabled)
            self.basic_tab.handrail_checkbox.blockSignals(False)

    def sync_handrail_checkbox_from_basic(self, state):
        """Sync handrail checkbox state from basic_parameters_tab to handrail_tab."""
        if self.basic_tab and self.handrail_tab:
            # Only sync if basic checkbox is being manually changed (not grayed out)
            if self.basic_tab.handrail_checkbox.isEnabled():
                # Temporarily block signals to prevent circular updates
                self.handrail_tab.handrail_checkbox.blockSignals(True)
                self.handrail_tab.handrail_checkbox.setChecked(self.basic_tab.handrail_checkbox.isChecked())
                self.handrail_tab.handrail_checkbox.blockSignals(False)

    def sync_pickets_checkbox_to_basic(self, state):
        """Sync pickets checkbox state from pickets_tab to basic_parameters_tab."""
        if self.pickets_tab and self.basic_tab:
            # Temporarily block signals to prevent circular updates
            self.basic_tab.pickets_checkbox.blockSignals(True)
            self.basic_tab.pickets_checkbox.setChecked(self.pickets_tab.pickets_checkbox.isChecked())
            # Update enabled/disabled state based on checkbox
            enabled = self.pickets_tab.pickets_checkbox.isChecked()
            self.basic_tab.pickets_checkbox.setEnabled(enabled)
            self.basic_tab.pickets_checkbox.blockSignals(False)

    def sync_pickets_checkbox_from_basic(self, state):
        """Sync pickets checkbox state from basic_parameters_tab to pickets_tab."""
        if self.basic_tab and self.pickets_tab:
            # Only sync if basic checkbox is being manually changed (not grayed out)
            if self.basic_tab.pickets_checkbox.isEnabled():
                # Temporarily block signals to prevent circular updates
                self.pickets_tab.pickets_checkbox.blockSignals(True)
                self.pickets_tab.pickets_checkbox.setChecked(self.basic_tab.pickets_checkbox.isChecked())
                self.pickets_tab.pickets_checkbox.blockSignals(False)

    def on_tab_changed(self, index):
        """
        Handle tab changes. If switching to GenerateTab, calculate the full
        specification and pass it to the tab for display.
        """
        # When user switches tabs, report any changes from all parameter tabs
        if hasattr(self, 'basic_tab') and self.basic_tab:
            self.basic_tab.report_parameter_changes()

        if hasattr(self, 'pickets_tab') and self.pickets_tab:
            self.pickets_tab.report_parameter_changes()

        if hasattr(self, 'handrail_tab') and self.handrail_tab:
            self.handrail_tab.report_parameter_changes()
        
        # If switching to the Generate tab, automatically refresh specifications
        if self.generate_tab and index == self.tabs.indexOf(self.generate_tab):
            try:
                # 1. Get raw config from UI tabs
                raw_config = self.get_full_configuration()

                # 2. Get the complete, calculated spec from the orchestrator
                full_spec = self.orchestrator.calculate_full_specification(raw_config)

                # 3. Pass the complete spec to the "dumb" GenerateTab
                self.generate_tab.update_specifications_display(full_spec)

            except Exception as e:
                print(f"Error auto-refreshing specifications: {e}")

    def on_mock_mode_changed(self, mock_mode):
        """Handle mock mode changes from Advanced Settings tab."""
        if self.generate_tab:
            self.generate_tab.set_mock_mode(mock_mode)

        # Update status bar connection mode (but don't trigger synchronization)
        if self.status_bar_manager:
            mode = "mock" if mock_mode else "live"
            self.status_bar_manager.status_bar.set_connection_mode(mode)

        # Log mock mode change
        if self.advanced_tab:
            mode_text = "Mock AutoCAD" if mock_mode else "Live AutoCAD"
            self.advanced_tab.add_system_log(f"Mock mode changed to: {mode_text}", "MOCK")

        print(f"Mock mode changed to: {mock_mode}")

    def update_logo(self):
        """Update the logo based on current theme."""
        # Get the absolute path to the project root
        # C:\Users\barrya\source\repos\VISUALIZER\core\UI\main_ui.py
        # Path(__file__) is C:\Users\barrya\source\repos\VISUALIZER\core\UI\main_ui.py
        # .parent is C:\Users\barrya\source\repos\VISUALIZER\core\UI
        # .parent.parent is C:\Users\barrya\source\repos\VISUALIZER\core
        # .parent.parent.parent is C:\Users\barrya\source\repos\VISUALIZER
        project_root = Path(__file__).parent.parent.parent

        # Choose logo based on theme
        if ThemeManager.is_dark_mode():
            logo_path = project_root / "docs" / "images" / "Mullets_Logo_2A.png"
        else:
            logo_path = project_root / "docs" / "images" / "Mullets_Logo_1F.png"

        # Load and set the logo
        pixmap = QPixmap(str(logo_path))
        if not pixmap.isNull():
            self.logo_label.setPixmap(pixmap.scaledToWidth(400, Qt.TransformationMode.SmoothTransformation))
        else:
            self.logo_label.setText("Mullet's Aluminum Products Inc.")  # Fallback text

    

    def on_ibc_compliance_changed(self, is_enabled):
        """Handle IBC compliance monitoring preference changes."""
        # Refresh IBC compliance status in Basic Parameters tab
        if self.basic_tab:
            self.basic_tab.validate_basic_parameters()

        # Log preference change
        if self.advanced_tab:
            status = "enabled" if is_enabled else "disabled"
            self.advanced_tab.add_system_log(f"IBC Compliance Monitoring {status}", "PARAMETER")

        print(f"IBC Compliance Monitoring {'enabled' if is_enabled else 'disabled'}")

    def forward_status_to_advanced_tab(self, status_message):
        """Forward generation status messages to Advanced Settings tab logging."""
        if self.advanced_tab:
            # Use the system log method for generation events
            self.advanced_tab.add_system_log(status_message, "GENERATION")
    
    def on_reset_all_defaults(self):
        """
        Handle reset all defaults request from Basic Parameters tab.
        This resets the entire application to a fresh state - parameters, UI state,
        logs, progress bars, and all generation artifacts.
        """
        # Log reset operation
        if self.advanced_tab:
            self.advanced_tab.add_system_log("Reset all defaults requested - resetting to fresh application state", "PARAMETER")

        print("Resetting all defaults to fresh application state...")

        # Reset all parameter tabs to their default values
        if self.basic_tab:
            self.basic_tab.reset_to_defaults()

        if self.pickets_tab:
            self.pickets_tab.reset_to_defaults()

        if self.handrail_tab:
            self.handrail_tab.reset_to_defaults()

        if self.advanced_tab:
            self.advanced_tab.reset_to_defaults()

        # Reset Generate tab UI state (progress bar, logs, specifications)
        if self.generate_tab:
            self.generate_tab.reset_to_defaults()

        # Clear Advanced Settings logs for a truly fresh start
        if self.advanced_tab:
            self.advanced_tab.clear_details()

        # Log completion of reset
        if self.advanced_tab:
            self.advanced_tab.add_system_log("Application reset to fresh state - all defaults restored", "PARAMETER")

        print("Application reset to fresh state successfully")
    
    def on_generation_requested(self, config_placeholder):
        """Handle generation request from Generate tab."""
        try:
            # Collect configuration from all tabs
            config = self.get_full_configuration()
            
            # Start generation in the Generate tab
            if self.generate_tab:
                self.generate_tab.start_generation(config)
                
        except Exception as e:
            print(f"Error starting generation: {e}")
    
    def get_full_configuration(self):
        """Collect configuration from all tabs."""
        config = {}
        
        try:
            if self.basic_tab:
                basic_config = self.basic_tab.get_configuration()
                config.update(basic_config)
            
            if self.pickets_tab:
                pickets_config = self.pickets_tab.get_configuration()
                config.update(pickets_config)
            
            if self.handrail_tab:
                handrail_config = self.handrail_tab.get_configuration()
                config.update(handrail_config)
            
            if self.advanced_tab:
                advanced_config = self.advanced_tab.get_configuration()
                config.update(advanced_config)
                
            return config
            
        except Exception as e:
            print(f"Error collecting configuration: {e}")
            return {}
    

    def setup_menu(self):
        """Setup the menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = QMenu("File", self)

        # CSV Import/Export actions
        self.export_csv_action = file_menu.addAction("Export to CSV...")
        self.export_csv_action.setToolTip("Export current parameters to CSV file")
        self.export_csv_action.triggered.connect(self.on_export_csv)

        self.import_csv_action = file_menu.addAction("Import from CSV...")
        self.import_csv_action.setToolTip("Import parameters from CSV file")
        self.import_csv_action.triggered.connect(self.on_import_csv)

        file_menu.addSeparator()

        # Export submenu for 3D content
        export_submenu = file_menu.addMenu("Export")
        
        screenshot_action = export_submenu.addAction("Export Screenshot...")
        screenshot_action.setToolTip("Export current viewer screenshot (PNG/JPEG)")
        screenshot_action.triggered.connect(self.on_export_screenshot)
        
        export_submenu.addSeparator()
        
        export_stl_action = export_submenu.addAction("Export 3D Model (STL)...")
        export_stl_action.setToolTip("Export current stair model as STL file")
        export_stl_action.triggered.connect(lambda: self.on_export_3d_model("stl"))
        
        export_obj_action = export_submenu.addAction("Export 3D Model (OBJ)...")
        export_obj_action.setToolTip("Export current stair model as OBJ file")
        export_obj_action.triggered.connect(lambda: self.on_export_3d_model("obj"))
        
        export_ply_action = export_submenu.addAction("Export 3D Model (PLY)...")
        export_ply_action.setToolTip("Export current stair model as PLY file")
        export_ply_action.triggered.connect(lambda: self.on_export_3d_model("ply"))

        file_menu.addSeparator()

        # Future: AutoCAD geometry export
        self.export_geometry_action = file_menu.addAction("Export AutoCAD Geometry...")
        self.export_geometry_action.setToolTip("Export generated geometry to AutoCAD format (coming soon)")
        self.export_geometry_action.setEnabled(False)  # Future feature

        file_menu.addSeparator()
        exit_action = file_menu.addAction("Exit")
        exit_action.triggered.connect(self.close)

        menubar.addMenu(file_menu)

        # Help menu
        help_menu = QMenu("Help", self)

        # Preferences action
        preferences_action = help_menu.addAction("Preferences...")
        preferences_action.setToolTip("Open application preferences")
        preferences_action.triggered.connect(self.show_preferences_dialog)

        help_menu.addSeparator()

        about_action = help_menu.addAction("About")
        about_action.triggered.connect(self.show_about_dialog)
        menubar.addMenu(help_menu)

    def on_export_csv(self):
        """Handle CSV export request from File menu."""
        try:
            # Get current configuration from all tabs
            config = self.get_full_configuration()

            if not config:
                QMessageBox.warning(self, "Export Error", "No configuration data available for export.")
                return

            # Create and show export dialog
            export_dialog = CSVExportDialog(self)
            export_dialog.set_config(config)

            # Log export attempt
            if self.advanced_tab:
                self.advanced_tab.add_system_log("CSV export dialog opened", "CSV")

            result = export_dialog.exec()

            if result == QDialog.Accepted:
                # Export successful
                if self.advanced_tab:
                    self.advanced_tab.add_system_log("CSV export completed successfully", "CSV")
            else:
                # Export cancelled
                if self.advanced_tab:
                    self.advanced_tab.add_system_log("CSV export cancelled by user", "CSV")

        except Exception as e:
            error_msg = f"Error opening CSV export dialog: {e}"
            QMessageBox.critical(self, "Export Error", error_msg)
            if self.advanced_tab:
                self.advanced_tab.add_system_log(f"CSV export error: {e}", "ERROR")

    def on_import_csv(self):
        """Handle CSV import request from File menu."""
        try:
            # Create and show import dialog
            import_dialog = CSVImportDialog(self)

            # Log import attempt
            if self.advanced_tab:
                self.advanced_tab.add_system_log("CSV import dialog opened", "CSV")

            result = import_dialog.exec()

            if result == QDialog.Accepted:
                # Import successful - get the configuration
                imported_config, warnings = import_dialog.get_imported_config()

                if imported_config:
                    # Apply imported configuration to UI tabs
                    self.apply_imported_configuration(imported_config)

                    # Log warnings if any
                    if warnings and self.advanced_tab:
                        for warning in warnings:
                            self.advanced_tab.add_system_log(f"Import warning: {warning}", "WARNING")

                    # Log success
                    param_count = sum(len(section) if isinstance(section, dict) else 1
                                    for section in imported_config.values())

                    if self.advanced_tab:
                        self.advanced_tab.add_system_log(f"CSV import completed: {param_count} parameters loaded", "CSV")

                    QMessageBox.information(self, "Import Complete",
                                          f"Successfully imported {param_count} parameters.\n\n"
                                          "Parameters have been applied to the UI tabs.")
                else:
                    QMessageBox.warning(self, "Import Error", "No valid configuration data was imported.")
            else:
                # Import cancelled
                if self.advanced_tab:
                    self.advanced_tab.add_system_log("CSV import cancelled by user", "CSV")

        except Exception as e:
            error_msg = f"Error opening CSV import dialog: {e}"
            QMessageBox.critical(self, "Import Error", error_msg)
            if self.advanced_tab:
                self.advanced_tab.add_system_log(f"CSV import error: {e}", "ERROR")

    def apply_imported_configuration(self, config):
        """
        Apply imported configuration to UI tabs.

        This populates the UI controls with imported parameter values
        but does not trigger generation - user can review and modify first.
        """
        try:
            # Apply to Basic Parameters tab
            if self.basic_tab and 'basic_parameters' in config:
                self.basic_tab.set_configuration(config['basic_parameters'])

            # Apply to Pickets tab
            if self.pickets_tab and 'picket_configuration' in config:
                self.pickets_tab.set_configuration(config['picket_configuration'])

            # Apply to Handrail tab
            if self.handrail_tab and 'handrail_configuration' in config:
                self.handrail_tab.set_configuration(config['handrail_configuration'])

            # Apply to Advanced Settings tab
            if self.advanced_tab and 'advanced_settings' in config:
                self.advanced_tab.set_configuration(config['advanced_settings'])

            # Apply any component settings
            if 'component_settings' in config:
                # These might be distributed across tabs
                self._apply_component_settings(config['component_settings'])

            # Log the application
            if self.advanced_tab:
                self.advanced_tab.add_system_log("Imported configuration applied to UI tabs", "CSV")

        except Exception as e:
            error_msg = f"Error applying imported configuration: {e}"
            if self.advanced_tab:
                self.advanced_tab.add_system_log(f"Configuration application error: {e}", "ERROR")
            raise

    def _apply_component_settings(self, component_settings):
        """Apply component-level settings to appropriate tabs."""
        # This method handles settings that might span multiple tabs
        # Each tab should have a set_configuration method to handle its portion
        pass

    def show_preferences_dialog(self):
        """Display the Preferences dialog."""
        try:
            # Create and show preferences dialog
            preferences_dialog = PreferencesDialog(self)

            # Connect the theme_changed signal to our handler
            preferences_dialog.theme_changed.connect(self.on_theme_changed)

            # Connect the status bar icons changed signal
            preferences_dialog.status_bar_icons_changed.connect(self.on_status_bar_icons_changed)

            # Log preferences dialog opening
            if self.advanced_tab:
                self.advanced_tab.add_system_log("Preferences dialog opened", "PARAMETER")

            # Show dialog
            result = preferences_dialog.exec()

            # Log result
            if self.advanced_tab:
                result_text = "applied" if result == QDialog.Accepted else "cancelled"
                self.advanced_tab.add_system_log(f"Preferences dialog {result_text}", "PARAMETER")

        except Exception as e:
            error_msg = f"Error opening preferences: {str(e)}"
            QMessageBox.critical(self, "Preferences Error", error_msg)
            if self.advanced_tab:
                self.advanced_tab.add_system_log(f"Preferences error: {str(e)}", "ERROR")

    def setup_status_bar(self):
        """Initialize the status bar manager and create the status bar."""
        self.status_bar_manager = StatusBarManager(self)
        self.status_bar_manager.create_status_bar()
        
        # Connect the status bar manager's signal to main UI handler
        self.status_bar_manager.connection_status_changed.connect(self.on_connection_status_changed)
        
    def on_theme_changed(self, is_dark):
        """Handle theme changes from Advanced Settings tab."""
        # Apply the appropriate stylesheet
        stylesheet = ThemeManager.get_stylesheet("dark" if is_dark else "light")
        app = QApplication.instance()
        if app:
            app.setStyleSheet(stylesheet)

        # Update logo for new theme
        self.update_logo()
        
        # Update status bar theme
        if self.status_bar_manager:
            self.status_bar_manager.on_theme_changed(is_dark)

        # Log theme change
        if self.advanced_tab:
            theme_name = "Dark" if is_dark else "Light"
            self.advanced_tab.add_system_log(f"Applied {theme_name} theme", "PARAMETER")

        print(f"Theme changed to: {'Dark' if is_dark else 'Light'} Mode")
        
    def on_connection_status_changed(self, status):
        """Handle connection status changes and synchronize with all UI components."""
        # Update status bar
        if self.status_bar_manager:
            self.status_bar_manager.on_connection_status_changed(status)
        
        # Synchronize with Advanced Settings tab
        if self.advanced_tab:
            try:
                # Convert status string to boolean for Advanced Settings
                is_mock_mode = "Mock Mode" in status
                # Update the mock mode checkbox in Advanced Settings using new method
                self.advanced_tab.set_mock_mode_from_status_bar(is_mock_mode)
                
                # Log the synchronization
                self.advanced_tab.add_system_log(f"Synchronized connection status from bottom bar: {status}", "SYNCHRONIZATION")
                
            except Exception as e:
                print(f"Failed to synchronize with Advanced Settings tab: {e}")

    def on_status_bar_icons_changed(self, visible):
        """Handle status bar icons visibility changes from preferences."""
        if self.status_bar_manager:
            self.status_bar_manager.toggle_icons_visibility(visible)

    def show_about_dialog(self):
        """Display the About dialog with application information."""
        about_text = """<div style=\"padding: 9px;\">
<h2>Spiral Stair Spec Calculator</h2>
<p><b>Version 1.0.6b</b></p>

<p>This software is a companion viewer for Mullet's Aluminum staff for 3d spiral stair design intended for aluminum fabrication and welding.</p>

<p><b>Features:</b></p>
<ul>
<li>Component customization</li>
<li>CSV export and import</li>
<li>IBC compliance checker</li>
<li>Mock mode for development</li>
</ul>

<p>A Python system consisting of a PySide6 UI with fault-isolated and independent modular architecture for reliable output.</p>

<p style=\"margin-top: 48px; text-align: left; margin-left: 72px;\"><i>...by  Barry Adams  2025</i></p>
</div>"""

        QMessageBox.about(self, "Mullet's Aluminum Products, INC", about_text)

    # All tab setup methods removed - now handled by component classes
    # This maintains the original structure while delegating to components




def main():
    # Validate environment for Git Bash requirements (based on Original_UnAltered proven pattern)
        app = QApplication(sys.argv)

        # Apply initial theme from saved settings
        initial_stylesheet = ThemeManager.get_stylesheet()
        app.setStyleSheet(initial_stylesheet)

        # Apply theme manager stylesheet instead of hardcoded styles
        # The theme manager will handle all styling including dark/light modes
        window = SpiralStairUI()
        window.show()
        sys.exit(app.exec())

if __name__ == "__main__":
    main()