import sys
import os
import logging
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget, QWidget, QVBoxLayout, QMenuBar, QMenu, QLabel, QMessageBox, QDialog
from PySide6.QtCore import QCoreApplication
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
        self.setFixedSize(1000, 700)  # Fixed size matching Tkinter geometry
        
        # Create a single orchestrator instance to be reused
        from core.orchestrator import MasterStairOrchestrator
        self.orchestrator = MasterStairOrchestrator()

        # Tab components
        self.basic_tab = None
        self.pickets_tab = None
        self.generate_tab = None
        self.handrail_tab = None
        self.advanced_tab = None
        
        # Status bar manager
        self.status_bar_manager = None
        
        self.setup_ui()
        self.connect_tab_signals()
        
        # Apply the saved theme after UI is initialized
        is_dark = ThemeManager.is_dark_mode()
        self.on_theme_changed(is_dark)
    
    def setup_ui(self):
        """Setup the main UI structure."""
        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 0, 15, 2)  # Add minimal bottom margin for status bar
        # Logo - positioned tight to menu bar
        self.logo_label = QLabel()
        self.update_logo()  # Set initial logo based on current theme
        self.logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.logo_label)

        # Add small breathing room below logo (approximately 1-2mm or 0.0625")
        main_layout.addSpacing(5)

        # Tab widget
        self.tabs = QTabWidget()
        # Tab styling is handled by ThemeManager - no hardcoded styles
        main_layout.addWidget(self.tabs, 1)  # Expand to fill remaining space
        self.setup_tab_components()

        # Menu bar
        self.setup_menu()
        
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
            self.basic_tab.reset_all_defaults.connect(self.on_reset_all_defaults)

        if self.pickets_tab:
            self.pickets_tab.parameters_changed.connect(self.on_parameters_changed)

        if self.handrail_tab:
            self.handrail_tab.parameters_changed.connect(self.on_parameters_changed)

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