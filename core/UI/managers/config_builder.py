"""
Manager for configuration building operations.

Assembles complete stair configuration from all UI tabs.
"""
from typing import Dict, Any, Tuple
from PySide6.QtWidgets import QMainWindow, QMessageBox, QDialog


class ConfigBuilder:
    """
    Builds complete stair configuration from UI tab inputs.
    Handles configuration import/export and validation.
    """

    def __init__(self, parent_window):
        """
        Initialize the ConfigBuilder.
        
        Args:
            parent_window: The main UI window that owns this manager
        """
        self.parent_window = parent_window

    def get_full_configuration(self) -> Dict[str, Any]:
        """Get the full stair configuration from all tabs."""
        config = {}
        
        try:
            if self.parent_window.basic_tab:
                basic_config = self.parent_window.basic_tab.get_configuration()
                config.update(basic_config)
            
            if self.parent_window.pickets_tab:
                pickets_config = self.parent_window.pickets_tab.get_configuration()
                config.update(pickets_config)
            
            if self.parent_window.handrail_tab:
                handrail_config = self.parent_window.handrail_tab.get_configuration()
                config.update(handrail_config)
            
            if self.parent_window.advanced_tab:
                advanced_config = self.parent_window.advanced_tab.get_configuration()
                config.update(advanced_config)
                
            return config
            
        except Exception as e:
            print(f"Error collecting configuration: {e}")
            return {}

    def import_csv_configuration(self) -> None:
        """Import configuration from CSV file."""
        try:
            # Import CSV import dialog here to avoid circular imports
            from .csv_import_dialog import CSVImportDialog
            # Create and show import dialog
            import_dialog = CSVImportDialog(self.parent_window)

            # Log import attempt
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log("CSV import dialog opened", "CSV")

            result = import_dialog.exec()

            if result == QDialog.Accepted:
                # Import successful - get the configuration
                imported_config, warnings = import_dialog.get_imported_config()

                if imported_config:
                    # Apply imported configuration to UI tabs
                    self.apply_imported_configuration(imported_config)

                    # Log warnings if any
                    if warnings and self.parent_window.advanced_tab:
                        for warning in warnings:
                            self.parent_window.advanced_tab.add_system_log(f"Import warning: {warning}", "WARNING")

                    # Log success
                    param_count = sum(len(section) if isinstance(section, dict) else 1
                                    for section in imported_config.values())

                    if self.parent_window.advanced_tab:
                        self.parent_window.advanced_tab.add_system_log(f"CSV import completed: {param_count} parameters loaded", "CSV")

                    QMessageBox.information(self.parent_window, "Import Complete",
                                          f"Successfully imported {param_count} parameters.\n\n"
                                          "Parameters have been applied to the UI tabs.")
                else:
                    QMessageBox.warning(self.parent_window, "Import Error", "No valid configuration data was imported.")
            else:
                # Import cancelled
                if self.parent_window.advanced_tab:
                    self.parent_window.advanced_tab.add_system_log("CSV import cancelled by user", "CSV")

        except Exception as e:
            error_msg = f"Error opening CSV import dialog: {e}"
            QMessageBox.critical(self.parent_window, "Import Error", error_msg)
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log(f"CSV import error: {e}", "ERROR")

    def apply_imported_configuration(self, config: Dict[str, Any]) -> None:
        """
        Apply imported configuration to UI tabs.

        This populates the UI controls with imported parameter values
        but does not trigger generation - user can review and modify first.
        """
        try:
            # Apply to Basic Parameters tab
            if self.parent_window.basic_tab and 'basic_parameters' in config:
                self.parent_window.basic_tab.set_configuration(config['basic_parameters'])

            # Apply to Pickets tab
            if self.parent_window.pickets_tab and 'picket_configuration' in config:
                self.parent_window.pickets_tab.set_configuration(config['picket_configuration'])

            # Apply to Handrail tab
            if self.parent_window.handrail_tab and 'handrail_configuration' in config:
                self.parent_window.handrail_tab.set_configuration(config['handrail_configuration'])

            # Apply to Advanced Settings tab
            if self.parent_window.advanced_tab and 'advanced_settings' in config:
                self.parent_window.advanced_tab.set_configuration(config['advanced_settings'])

            # Apply any component settings
            if 'component_settings' in config:
                # These might be distributed across tabs
                self._apply_component_settings(config['component_settings'])

            # Log the application
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log("Imported configuration applied to UI tabs", "CSV")

        except Exception as e:
            error_msg = f"Error applying imported configuration: {e}"
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log(f"Configuration application error: {e}", "ERROR")
            raise

    def _apply_component_settings(self, component_settings: Dict) -> None:
        """Apply component-level settings to appropriate tabs."""
        # This method handles settings that might span multiple tabs
        # Each tab should have a set_configuration method to handle its portion
        pass

    def _get_basic_parameters(self) -> Dict:
        """Get basic parameters from UI."""
        if self.parent_window.basic_tab:
            return self.parent_window.basic_tab.get_configuration()
        return {}

    def _get_handrail_configuration(self) -> Dict:
        """Get handrail configuration from UI."""
        if self.parent_window.handrail_tab:
            return self.parent_window.handrail_tab.get_configuration()
        return {}

    def _get_pickets_configuration(self) -> Dict:
        """Get pickets configuration from UI."""
        if self.parent_window.pickets_tab:
            return self.parent_window.pickets_tab.get_configuration()
        return {}

    def _get_advanced_settings(self) -> Dict:
        """Get advanced settings from UI."""
        if self.parent_window.advanced_tab:
            return self.parent_window.advanced_tab.get_configuration()
        return {}