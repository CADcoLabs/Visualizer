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

# Import managers
from .managers.viewer_manager import ViewerManager
from .managers.export_manager import ExportManager
from .managers.preferences_ui_manager import PreferencesUIManager
from .managers.config_builder import ConfigBuilder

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

        # Create preferences manager first (needed by other managers)
        self.preferences_manager = UserPreferencesManager()

        # Create viewer manager
        self.viewer_manager = ViewerManager(self, self.viewer_orchestrator, self.visualizer_interface, self.preferences_manager)

        # Create export manager
        self.export_manager = ExportManager(self, self.viewer_manager, None)  # We'll set config_builder after it's created

        # Create preferences UI manager
        self.preferences_ui_manager = PreferencesUIManager(self, self.preferences_manager)

        # Create config builder
        self.config_builder = ConfigBuilder(self)
        
        # Now that config_builder is created, update the export manager to reference it
        self.export_manager.config_builder = self.config_builder

        # Tab components
        self.basic_tab = None
        self.pickets_tab = None
        self.generate_tab = None
        self.handrail_tab = None
        self.advanced_tab = None
        
        # Status bar manager
        self.status_bar_manager = None
        
        # Viewer components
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
            QTimer.singleShot(100, self.viewer_manager.generate_default_preview)
    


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

        # Add small spacing between buttons
        buttons_layout.addSpacing(10)

        # Screenshot button
        self.screenshot_button = QPushButton()
        self.screenshot_button.setIcon(QIcon(os.path.join(os.path.dirname(__file__), "icons", "screenshot.png")))
        self.screenshot_button.setToolTip("Take a screenshot of the current view")
        self.screenshot_button.clicked.connect(self.on_screenshot_requested)
        buttons_layout.addWidget(self.screenshot_button)

        # Reset view button
        self.reset_view_button = QPushButton()
        self.reset_view_button.setIcon(QIcon(os.path.join(os.path.dirname(__file__), "icons", "reset_view.png")))
        self.reset_view_button.setToolTip("Reset the view to the default isometric position")
        self.reset_view_button.clicked.connect(self.on_reset_view_requested)
        buttons_layout.addWidget(self.reset_view_button)

        # Add stretch to push the buttons container to the center
        bottom_layout.addStretch()
        bottom_layout.addWidget(buttons_container)
        bottom_layout.addStretch()

        # Status label - pushed to the far right
        bottom_layout.addStretch()  # This pushes the status label to the right edge
        self.status_label = QLabel("Ready")
        bottom_layout.addWidget(self.status_label)

        return bottom_bar
    

    
    def connect_viewer_signals(self):
        """Connect signals from viewer controls and config changes."""

        # Viewer controls signals
        self.viewer_controls.view_changed.connect(self.on_view_changed)
        self.viewer_controls.material_changed.connect(self.on_material_changed)
        self.viewer_controls.lighting_changed.connect(self.on_lighting_changed)
        self.viewer_controls.wireframe_toggled.connect(self.on_wireframe_toggled)
        self.viewer_controls.shaded_with_edges_toggled.connect(self.on_shaded_with_edges_toggled)
        self.viewer_controls.background_color_changed.connect(self.on_background_color_changed)
        self.viewer_controls.mesh_color_changed.connect(self.on_mesh_color_changed)

        # Config change signal (if real-time mode enabled)
        # Assuming you have a config manager that emits a signal when config changes
        # self.config_manager.config_changed.connect(self.on_config_changed)
    
    def on_update_button_clicked(self):
        """Handle Update button click - generate and display preview."""
        # Get current configuration from all tabs
        config = self.get_full_configuration()
        
        # Delegate to ViewerManager
        self.viewer_manager.update_preview(config)
    
    def on_viewer_toggle_clicked(self, checked: bool):
        """Handle viewer visibility toggle."""
        # Delegate to ViewerManager
        self.viewer_manager.toggle_viewer_visibility(checked)
    
    def on_realtime_toggle_clicked(self, checked: bool):
        """Handle real-time update mode toggle."""
        # Delegate to ViewerManager
        self.viewer_manager.toggle_realtime_updates(checked)
    
    def on_config_changed_realtime(self):
        """Handle config changes in real-time mode - auto-update viewer."""
        # Delegate to ViewerManager
        self.viewer_manager.on_config_changed_realtime()
    
    def load_preferences(self):
        """Load user preferences and apply to UI."""
        # Delegate to PreferencesUIManager
        self.preferences_ui_manager.load_all_preferences()
    
    def load_viewer_options(self):
        """
        Load and apply viewer options from preferences.
        Only applies options if viewer is already initialized (lazy load optimization).
        """
        # Delegate to ViewerManager
        self.viewer_manager.load_viewer_options()

    # Helper methods are now handled by ViewerManager but we need to keep these for now
    # as they may be called from main_ui directly
    def _set_bg_combo_from_color(self, color):
        """Helper to set background combo based on color value."""
        # Delegate to PreferencesUIManager, which calls ViewerManager
        self.preferences_ui_manager._set_bg_combo_from_color(color)

    def _set_mesh_combo_from_color(self, color):
        """Helper to set mesh combo based on color value."""
        # Delegate to PreferencesUIManager, which calls ViewerManager
        self.preferences_ui_manager._set_mesh_combo_from_color(color)

    def save_preferences(self):
        """Save current UI state to preferences."""
        # Delegate to PreferencesUIManager
        self.preferences_ui_manager.save_all_preferences()
    
    def closeEvent(self, event):
        """
        Handle application close - save preferences and cleanup resources.

        CRITICAL: This cleanup prevents zombie processes by properly shutting down
        PyVista's rendering threads and releasing VTK/OpenGL resources.

        We use os._exit(0) to forcefully terminate the process after cleanup to
        avoid Qt's widget destruction attempting to free already-freed VTK/OpenGL
        resources (which causes segmentation faults).
        """
        # Save user preferences first
        self.save_preferences()

        # Clean up PyVista/VTK resources to prevent zombie processes
        if hasattr(self, 'viewer_manager') and self.viewer_manager:
            print("Cleaning up viewer resources...")
            self.viewer_manager.cleanup()

        # Accept the close event
        event.accept()

        # Force immediate process termination to avoid Qt double-free issues
        # This bypasses Qt's normal shutdown sequence which can cause segfaults
        # when trying to clean up already-freed VTK/OpenGL resources
        print("Exiting application...")
        os._exit(0)  # Forceful exit - no cleanup handlers, immediate termination
    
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
        self.viewer_manager.clear_viewer()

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
        # Delegate to ViewerManager
        self.viewer_manager.set_view(view)

    def on_material_changed(self, material):
        """Handle material change from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.set_material(material)

    def on_lighting_changed(self, lighting_preset):
        """Handle lighting preset change from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.set_lighting_preset(lighting_preset)

    def on_screenshot_requested(self):
        """Handle screenshot request from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.on_screenshot_requested()

    def on_reset_view_requested(self):
        """Handle reset view request from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.reset_view()

    def on_wireframe_toggled(self, enabled: bool):
        """Handle wireframe mode toggle from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.set_wireframe_mode(enabled)
        
    def on_shaded_with_edges_toggled(self, enabled: bool):
        """Handle shaded with edges mode toggle from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.set_shaded_with_edges_mode(enabled)

    def on_background_color_changed(self, color: str):
        """Handle background color change from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.set_background_color(color)

    def on_mesh_color_changed(self, color: str):
        """Handle mesh color change from viewer controls."""
        # Delegate to ViewerManager
        self.viewer_manager.set_mesh_color(color)


    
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
        # Delegate to ConfigBuilder
        return self.config_builder.get_full_configuration()
    

    def setup_menu(self):
        """Setup the menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = QMenu("File", self)

        # CSV Import/Export actions
        self.export_csv_action = file_menu.addAction("Export to CSV...")
        self.export_csv_action.setToolTip("Export current parameters to CSV file")
        self.export_csv_action.triggered.connect(lambda: self.export_manager.export_csv())

        self.import_csv_action = file_menu.addAction("Import from CSV...")
        self.import_csv_action.setToolTip("Import parameters from CSV file")
        self.import_csv_action.triggered.connect(self.on_import_csv)

        file_menu.addSeparator()

        # Export submenu for 3D content
        export_submenu = file_menu.addMenu("Export")
        
        screenshot_action = export_submenu.addAction("Export Screenshot...")
        screenshot_action.setToolTip("Export current viewer screenshot (PNG/JPEG)")
        screenshot_action.triggered.connect(lambda: self.export_manager.export_screenshot())
        
        export_submenu.addSeparator()
        
        export_stl_action = export_submenu.addAction("Export 3D Model (STL)...")
        export_stl_action.setToolTip("Export current stair model as STL file")
        export_stl_action.triggered.connect(lambda: self.export_manager.export_3d_model("stl"))
        
        export_obj_action = export_submenu.addAction("Export 3D Model (OBJ)...")
        export_obj_action.setToolTip("Export current stair model as OBJ file")
        export_obj_action.triggered.connect(lambda: self.export_manager.export_3d_model("obj"))
        
        export_ply_action = export_submenu.addAction("Export 3D Model (PLY)...")
        export_ply_action.setToolTip("Export current stair model as PLY file")
        export_ply_action.triggered.connect(lambda: self.export_manager.export_3d_model("ply"))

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



    def on_import_csv(self):
        """Handle CSV import request from File menu."""
        # Delegate to ConfigBuilder
        self.config_builder.import_csv_configuration()

    def apply_imported_configuration(self, config):
        """
        Apply imported configuration to UI tabs.

        This populates the UI controls with imported parameter values
        but does not trigger generation - user can review and modify first.
        """
        # Delegate to ConfigBuilder
        self.config_builder.apply_imported_configuration(config)

    def _apply_component_settings(self, component_settings):
        """Apply component-level settings to appropriate tabs."""
        # Delegate to ConfigBuilder
        self.config_builder._apply_component_settings(component_settings)

    def show_preferences_dialog(self):
        """Display the Preferences dialog."""
        # Delegate to PreferencesUIManager
        self.preferences_ui_manager.show_preferences_dialog()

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

    def on_material_changed(self, material_name):
        """Handle material selection changes from preferences."""
        # Forward to viewer manager
        if self.viewer_manager:
            self.viewer_manager.set_material(material_name)
            
        # Log the change
        if self.advanced_tab:
            self.advanced_tab.add_system_log(f"Material changed to: {material_name}", "PARAMETER")

    def on_lighting_changed(self, lighting_name):
        """Handle lighting selection changes from preferences."""
        # Forward to viewer manager
        if self.viewer_manager:
            self.viewer_manager.set_lighting_preset(lighting_name)
            
        # Log the change
        if self.advanced_tab:
            self.advanced_tab.add_system_log(f"Lighting changed to: {lighting_name}", "PARAMETER")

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