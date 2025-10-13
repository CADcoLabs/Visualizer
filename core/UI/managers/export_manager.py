"""
Manager for export operations.

Handles export operations for screenshots, 3D models, and CSV configurations.
"""
from typing import Dict, Optional
from PySide6.QtWidgets import QMainWindow, QFileDialog, QMessageBox, QDialog
from datetime import datetime


class ExportManager:
    """
    Manages export operations for screenshots, 3D models, and CSV configurations.
    """

    def __init__(self, parent_window, viewer_manager, config_builder):
        """
        Initialize the ExportManager.
        
        Args:
            parent_window: The main UI window that owns this manager
            viewer_manager: Manager for 3D viewer functionality
            config_builder: Manager for building stair configurations
        """
        self.parent_window = parent_window
        self.viewer_manager = viewer_manager
        self.config_builder = config_builder

    def export_screenshot(self, format_type: Optional[str] = None) -> bool:
        """Export a screenshot of the current view."""
        # Ensure viewer is initialized
        self.viewer_manager.ensure_viewer_initialized()

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath, _ = QFileDialog.getSaveFileName(
            self.parent_window,
            "Export Screenshot",
            f"spiral_stair_preview_{timestamp}.png",
            "PNG Images (*.png);;JPEG Images (*.jpg *.jpeg)"
        )

        if filepath:
            success = self.parent_window.viewer_widget.save_screenshot(filepath)
            if success:
                self.parent_window.status_label.setText(f"Screenshot saved: {filepath}")
                return True
            else:
                self.parent_window.status_label.setText("Screenshot failed")
                QMessageBox.critical(self.parent_window, "Export Error", f"Failed to save screenshot:\n{filepath}")
                return False
        return False

    def export_3d_model(self, format_type: str) -> bool:
        """Export a 3D model in the specified format."""
        from PySide6.QtWidgets import QFileDialog
        from datetime import datetime
        
        # Get the current configuration
        config = self.config_builder.get_full_configuration()
        
        # Generate assembly
        try:
            assembly = self.parent_window.viewer_orchestrator.generate_complete_stair(config)
        except Exception as e:
            QMessageBox.critical(self.parent_window, "Export Error", f"Failed to generate model for export:\n{str(e)}")
            return False
        
        # Create file dialog with appropriate filter
        format_filters = {
            "stl": "STL Files (*.stl)",
            "obj": "OBJ Files (*.obj)",
            "ply": "PLY Files (*.ply)"
        }
        
        default_filter = format_filters.get(format_type, "STL Files (*.stl)")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filepath, _ = QFileDialog.getSaveFileName(
            self.parent_window,
            f"Export 3D Model ({format_type.upper()})",
            f"spiral_stair_model_{timestamp}.{format_type}",
            f"{format_filters[format_type]};;All Files (*)"
        )
        
        if filepath:
            try:
                # Use cadquery to export
                import cadquery as cq
                cq.exporters.export(assembly, filepath)
                
                self.parent_window.status_label.setText(f"3D model exported: {filepath}")
                QMessageBox.information(self.parent_window, "Export Success", f"3D model exported successfully:\n{filepath}")
                return True
            except Exception as e:
                self.parent_window.status_label.setText("3D export failed")
                QMessageBox.critical(self.parent_window, "Export Error", f"Failed to export 3D model:\n{str(e)}")
                return False
        return False

    def export_csv(self) -> bool:
        """Export the current configuration to CSV."""
        try:
            # Get current configuration from all tabs
            config = self.config_builder.get_full_configuration()

            if not config:
                QMessageBox.warning(self.parent_window, "Export Error", "No configuration data available for export.")
                return False

            # Import CSV export dialog here to avoid circular imports
            from .csv_export_dialog import CSVExportDialog
            # Create and show export dialog
            export_dialog = CSVExportDialog(self.parent_window)
            export_dialog.set_config(config)

            # Log export attempt
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log("CSV export dialog opened", "CSV")

            result = export_dialog.exec()

            if result == QDialog.Accepted:
                # Export successful
                if self.parent_window.advanced_tab:
                    self.parent_window.advanced_tab.add_system_log("CSV export completed successfully", "CSV")
            else:
                # Export cancelled
                if self.parent_window.advanced_tab:
                    self.parent_window.advanced_tab.add_system_log("CSV export cancelled by user", "CSV")

            return result == QDialog.Accepted

        except Exception as e:
            error_msg = f"Error opening CSV export dialog: {e}"
            QMessageBox.critical(self.parent_window, "Export Error", error_msg)
            if self.parent_window.advanced_tab:
                self.parent_window.advanced_tab.add_system_log(f"CSV export error: {e}", "ERROR")
            return False

    def _get_save_filepath(self, title: str, default_name: str, file_filter: str) -> Optional[str]:
        """Get a file path for saving export files."""
        filepath, _ = QFileDialog.getSaveFileName(
            self.parent_window,
            title,
            default_name,
            file_filter
        )
        return filepath if filepath else None

    def _show_export_success(self, filepath: str, export_type: str) -> None:
        """Show a success message for export operations."""
        self.parent_window.status_label.setText(f"{export_type} exported: {filepath}")
        QMessageBox.information(self.parent_window, "Export Success", f"{export_type} exported successfully:\n{filepath}")

    def _show_export_error(self, error_msg: str, export_type: str) -> None:
        """Show an error message for failed export operations."""
        self.parent_window.status_label.setText(f"{export_type} export failed")
        QMessageBox.critical(self.parent_window, "Export Error", f"Failed to export {export_type}:\n{error_msg}")