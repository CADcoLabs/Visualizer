"""
CSV Export Dialog for Spiral Stair Creator

Provides user interface for exporting app parameters to CSV format.
Follows established UI patterns and integrates with CSV manager.
"""

import os
from typing import Dict, Any, Optional
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QLineEdit, QTextEdit, QProgressBar, QMessageBox,
    QGroupBox, QRadioButton, QCheckBox
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ..csv_manager import CSVManager, CSVManagerError
from ..logging_config import get_logger


class CSVExportWorker(QThread):
    """Background worker for CSV export operations."""

    progress_updated = Signal(int)
    status_updated = Signal(str)
    export_completed = Signal(bool, str)  # success, message

    def __init__(self, csv_manager: CSVManager, config: Dict[str, Any], file_path: str):
        super().__init__()
        self.csv_manager = csv_manager
        self.config = config
        self.file_path = file_path
        self.logger = get_logger(__name__)

    def run(self):
        """Execute CSV export in background thread."""
        try:
            self.status_updated.emit("Preparing export data...")
            self.progress_updated.emit(25)

            self.status_updated.emit("Writing CSV file...")
            self.progress_updated.emit(50)

            success = self.csv_manager.export_app_parameters(self.config, self.file_path)

            self.progress_updated.emit(100)

            if success:
                self.status_updated.emit("Export completed successfully")
                self.export_completed.emit(True, f"Parameters exported to:\n{self.file_path}")
            else:
                self.status_updated.emit("Export failed")
                self.export_completed.emit(False, "Export operation failed")

        except CSVManagerError as e:
            self.logger.error(f"CSV export error: {e}")
            self.export_completed.emit(False, f"Export failed:\n{str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected export error: {e}")
            self.export_completed.emit(False, f"Unexpected error:\n{str(e)}")


class CSVExportDialog(QDialog):
    """
    Dialog for exporting Spiral Stair parameters to CSV format.

    Features:
    - Desktop default file location
    - App parameter format
    - Progress feedback
    - File path selection
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.csv_manager = CSVManager()
        self.logger = get_logger(__name__)
        self.config = {}
        self.export_worker = None

        self.setWindowTitle("Export Parameters to CSV")
        self.setFixedSize(500, 400)
        self.setModal(True)

        self.setup_ui()
        self.setup_connections()

    def setup_ui(self):
        """Setup the dialog UI components."""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Export Spiral Stair Parameters")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Format selection group
        format_group = QGroupBox("Export Format")
        format_layout = QVBoxLayout(format_group)

        self.app_format_radio = QRadioButton("App Parameter Format")
        self.app_format_radio.setChecked(True)  # Default selection
        self.app_format_radio.setToolTip("Export UI parameters for import into another Spiral Creator instance")
        format_layout.addWidget(self.app_format_radio)

        # Future: AutoCAD format option
        self.autocad_format_radio = QRadioButton("AutoCAD Geometry Format (Coming Soon)")
        self.autocad_format_radio.setEnabled(False)
        self.autocad_format_radio.setToolTip("Export geometry data for AutoCAD import (future feature)")
        format_layout.addWidget(self.autocad_format_radio)

        layout.addWidget(format_group)

        # File path selection
        path_group = QGroupBox("Export Location")
        path_layout = QVBoxLayout(path_group)

        path_info = QLabel("Default location: Desktop")
        path_info.setStyleSheet("color: #666666; font-style: italic;")
        path_layout.addWidget(path_info)

        file_layout = QHBoxLayout()
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Click Browse to select file location...")

        # Set default path
        default_path = self.csv_manager.get_default_export_path()
        self.file_path_edit.setText(default_path)

        self.browse_button = QPushButton("Browse...")
        self.browse_button.setMinimumSize(80, 30)
        self.browse_button.setMaximumWidth(100)

        file_layout.addWidget(self.file_path_edit)
        file_layout.addWidget(self.browse_button)
        path_layout.addLayout(file_layout)

        layout.addWidget(path_group)

        # Export options
        options_group = QGroupBox("Export Options")
        options_layout = QVBoxLayout(options_group)

        self.include_descriptions = QCheckBox("Include parameter descriptions")
        self.include_descriptions.setChecked(True)
        self.include_descriptions.setToolTip("Add descriptive text for each parameter")
        options_layout.addWidget(self.include_descriptions)

        layout.addWidget(options_group)

        # Progress and status
        progress_group = QGroupBox("Export Progress")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready to export")
        self.status_label.setStyleSheet("color: #666666;")
        progress_layout.addWidget(self.status_label)

        layout.addWidget(progress_group)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.export_button = QPushButton("Export")
        self.export_button.setMinimumSize(80, 32)
        self.export_button.setDefault(True)

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setMinimumSize(80, 32)

        button_layout.addWidget(self.export_button)
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

    def setup_connections(self):
        """Setup signal connections."""
        self.browse_button.clicked.connect(self.browse_file_location)
        self.export_button.clicked.connect(self.start_export)
        self.cancel_button.clicked.connect(self.reject)

    def browse_file_location(self):
        """Open file dialog to select export location."""
        try:
            current_path = self.file_path_edit.text()
            if not current_path:
                current_path = self.csv_manager.get_default_export_path()

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export Parameters to CSV",
                current_path,
                "CSV Files (*.csv);;All Files (*)"
            )

            if file_path:
                # Ensure .csv extension
                if not file_path.lower().endswith('.csv'):
                    file_path += '.csv'

                self.file_path_edit.setText(file_path)

        except Exception as e:
            self.logger.error(f"Error in file browser: {e}")
            QMessageBox.warning(self, "Error", f"Error opening file browser:\n{str(e)}")

    def set_config(self, config: Dict[str, Any]):
        """Set the configuration data to export."""
        self.config = config
        self.logger.info(f"Config set for export: {len(config)} sections")

    def start_export(self):
        """Start the CSV export process."""
        try:
            # Validate inputs
            file_path = self.file_path_edit.text().strip()
            if not file_path:
                QMessageBox.warning(self, "Error", "Please select a file location for export.")
                return

            if not self.config:
                QMessageBox.warning(self, "Error", "No configuration data available for export.")
                return

            # Confirm overwrite if file exists
            if os.path.exists(file_path):
                reply = QMessageBox.question(
                    self,
                    "File Exists",
                    f"The file '{os.path.basename(file_path)}' already exists.\n\nDo you want to overwrite it?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

            # Setup UI for export
            self.export_button.setEnabled(False)
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)

            # Start export worker
            self.export_worker = CSVExportWorker(self.csv_manager, self.config, file_path)
            self.export_worker.progress_updated.connect(self.progress_bar.setValue)
            self.export_worker.status_updated.connect(self.status_label.setText)
            self.export_worker.export_completed.connect(self.on_export_completed)
            self.export_worker.start()

        except Exception as e:
            self.logger.error(f"Error starting export: {e}")
            QMessageBox.critical(self, "Error", f"Failed to start export:\n{str(e)}")
            self.reset_ui()

    def on_export_completed(self, success: bool, message: str):
        """Handle export completion."""
        self.reset_ui()

        if success:
            QMessageBox.information(self, "Export Successful", message)
            self.accept()  # Close dialog
        else:
            QMessageBox.critical(self, "Export Failed", message)

    def reset_ui(self):
        """Reset UI to initial state."""
        self.export_button.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_label.setText("Ready to export")

    def closeEvent(self, event):
        """Handle dialog close event."""
        if self.export_worker and self.export_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Export in Progress",
                "Export is currently running. Are you sure you want to cancel?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                if self.export_worker:
                    self.export_worker.terminate()
                    self.export_worker.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()