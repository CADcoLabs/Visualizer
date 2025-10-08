"""
CSV Import Dialog for Spiral Stair Creator

Provides user interface for importing app parameters from CSV format.
Populates UI parameters and validates data with graceful error handling.
"""

import os
from typing import Dict, Any, List, Tuple
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QLineEdit, QTextEdit, QProgressBar, QMessageBox,
    QGroupBox, QTableWidget, QTableWidgetItem, QCheckBox, QScrollArea
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont

from ..csv_manager import CSVManager, CSVManagerError
from ..logging_config import get_logger


class CSVImportWorker(QThread):
    """Background worker for CSV import operations."""

    progress_updated = Signal(int)
    status_updated = Signal(str)
    import_completed = Signal(bool, dict, list)  # success, config, warnings

    def __init__(self, csv_manager: CSVManager, file_path: str):
        super().__init__()
        self.csv_manager = csv_manager
        self.file_path = file_path
        self.logger = get_logger(__name__)

    def run(self):
        """Execute CSV import in background thread."""
        try:
            self.status_updated.emit("Validating CSV file...")
            self.progress_updated.emit(25)

            # Validate file first
            is_valid, errors = self.csv_manager.validate_csv_file(self.file_path)
            if not is_valid:
                self.import_completed.emit(False, {}, errors)
                return

            self.status_updated.emit("Reading parameter data...")
            self.progress_updated.emit(50)

            # Import parameters
            config, warnings = self.csv_manager.import_app_parameters(self.file_path)

            self.progress_updated.emit(100)
            self.status_updated.emit("Import completed")

            self.import_completed.emit(True, config, warnings)

        except CSVManagerError as e:
            self.logger.error(f"CSV import error: {e}")
            self.import_completed.emit(False, {}, [str(e)])
        except Exception as e:
            self.logger.error(f"Unexpected import error: {e}")
            self.import_completed.emit(False, {}, [f"Unexpected error: {str(e)}"])


class CSVImportDialog(QDialog):
    """
    Dialog for importing Spiral Stair parameters from CSV format.

    Features:
    - File selection with validation
    - Parameter preview
    - Warning display for unknown parameters
    - Configuration data return for UI population
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.csv_manager = CSVManager()
        self.logger = get_logger(__name__)
        self.imported_config = {}
        self.import_warnings = []
        self.import_worker = None

        self.setWindowTitle("Import Parameters from CSV")
        self.setFixedSize(600, 500)
        self.setModal(True)

        self.setup_ui()
        self.setup_connections()

    def setup_ui(self):
        """Setup the dialog UI components."""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Import Spiral Stair Parameters")
        title_font = QFont()
        title_font.setPointSize(12)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # File selection
        file_group = QGroupBox("Select CSV File")
        file_layout = QVBoxLayout(file_group)

        file_info = QLabel("Choose a CSV file exported from Spiral Stair Creator")
        file_info.setStyleSheet("color: #666666; font-style: italic;")
        file_layout.addWidget(file_info)

        file_select_layout = QHBoxLayout()
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setPlaceholderText("Click Browse to select CSV file...")
        self.file_path_edit.setReadOnly(True)

        self.browse_button = QPushButton("Browse...")
        self.browse_button.setMinimumSize(80, 30)
        self.browse_button.setMaximumWidth(100)

        file_select_layout.addWidget(self.file_path_edit)
        file_select_layout.addWidget(self.browse_button)
        file_layout.addLayout(file_select_layout)

        layout.addWidget(file_group)

        # Preview and warnings area
        preview_group = QGroupBox("Import Preview")
        preview_layout = QVBoxLayout(preview_group)

        # Parameter count info
        self.param_info_label = QLabel("Select a file to preview parameters")
        self.param_info_label.setStyleSheet("color: #666666;")
        preview_layout.addWidget(self.param_info_label)

        # Warnings display
        self.warnings_text = QTextEdit()
        self.warnings_text.setMaximumHeight(100)
        self.warnings_text.setPlaceholderText("Import warnings will appear here...")
        self.warnings_text.setVisible(False)
        preview_layout.addWidget(self.warnings_text)

        layout.addWidget(preview_group)

        # Import options
        options_group = QGroupBox("Import Options")
        options_layout = QVBoxLayout(options_group)

        self.replace_all_checkbox = QCheckBox("Replace all current parameters")
        self.replace_all_checkbox.setChecked(True)
        self.replace_all_checkbox.setToolTip("Clear current UI settings and replace with imported values")
        options_layout.addWidget(self.replace_all_checkbox)

        self.ignore_unknowns_checkbox = QCheckBox("Ignore unknown parameters (recommended)")
        self.ignore_unknowns_checkbox.setChecked(True)
        self.ignore_unknowns_checkbox.setToolTip("Skip parameters not recognized by this app version")
        options_layout.addWidget(self.ignore_unknowns_checkbox)

        layout.addWidget(options_group)

        # Progress and status
        progress_group = QGroupBox("Import Progress")
        progress_layout = QVBoxLayout(progress_group)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        progress_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Ready to import")
        self.status_label.setStyleSheet("color: #666666;")
        progress_layout.addWidget(self.status_label)

        layout.addWidget(progress_group)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        self.import_button = QPushButton("Import")
        self.import_button.setMinimumSize(80, 32)
        self.import_button.setDefault(True)
        self.import_button.setEnabled(False)  # Disabled until file selected

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setMinimumSize(80, 32)

        button_layout.addWidget(self.import_button)
        button_layout.addWidget(self.cancel_button)

        layout.addLayout(button_layout)

    def setup_connections(self):
        """Setup signal connections."""
        self.browse_button.clicked.connect(self.browse_file)
        self.import_button.clicked.connect(self.start_import)
        self.cancel_button.clicked.connect(self.reject)
        self.file_path_edit.textChanged.connect(self.on_file_selected)

    def browse_file(self):
        """Open file dialog to select CSV file."""
        try:
            # Start from Desktop by default
            start_path = self.csv_manager._desktop_path

            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Select CSV File to Import",
                start_path,
                "CSV Files (*.csv);;All Files (*)"
            )

            if file_path:
                self.file_path_edit.setText(file_path)
                self.preview_file(file_path)

        except Exception as e:
            self.logger.error(f"Error in file browser: {e}")
            QMessageBox.warning(self, "Error", f"Error opening file browser:\n{str(e)}")

    def on_file_selected(self):
        """Handle file path change."""
        file_path = self.file_path_edit.text().strip()
        self.import_button.setEnabled(bool(file_path and os.path.exists(file_path)))

    def preview_file(self, file_path: str):
        """Preview CSV file content and validate."""
        try:
            # Validate file
            is_valid, errors = self.csv_manager.validate_csv_file(file_path)

            if not is_valid:
                self.param_info_label.setText("⚠ Invalid CSV file")
                self.param_info_label.setStyleSheet("color: #cc0000;")
                self.warnings_text.setPlainText("\n".join(errors))
                self.warnings_text.setVisible(True)
                self.import_button.setEnabled(False)
                return

            # Quick preview of parameters
            config, warnings = self.csv_manager.import_app_parameters(file_path)

            # Count parameters
            param_count = sum(len(section) if isinstance(section, dict) else 1
                            for section in config.values())

            self.param_info_label.setText(f"✓ Found {param_count} parameters in {len(config)} sections")
            self.param_info_label.setStyleSheet("color: #00aa00;")

            # Show warnings if any
            if warnings:
                self.warnings_text.setPlainText("\n".join(warnings))
                self.warnings_text.setVisible(True)
            else:
                self.warnings_text.setVisible(False)

            self.import_button.setEnabled(True)

        except Exception as e:
            self.logger.error(f"Error previewing file: {e}")
            self.param_info_label.setText("⚠ Error reading file")
            self.param_info_label.setStyleSheet("color: #cc0000;")
            self.warnings_text.setPlainText(f"Error: {str(e)}")
            self.warnings_text.setVisible(True)
            self.import_button.setEnabled(False)

    def start_import(self):
        """Start the CSV import process."""
        try:
            file_path = self.file_path_edit.text().strip()
            if not file_path or not os.path.exists(file_path):
                QMessageBox.warning(self, "Error", "Please select a valid CSV file.")
                return

            # Confirm import if replace all is selected
            if self.replace_all_checkbox.isChecked():
                reply = QMessageBox.question(
                    self,
                    "Replace Parameters",
                    "This will replace all current parameter values with imported data.\n\nDo you want to continue?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.Yes
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

            # Setup UI for import
            self.import_button.setEnabled(False)
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)

            # Start import worker
            self.import_worker = CSVImportWorker(self.csv_manager, file_path)
            self.import_worker.progress_updated.connect(self.progress_bar.setValue)
            self.import_worker.status_updated.connect(self.status_label.setText)
            self.import_worker.import_completed.connect(self.on_import_completed)
            self.import_worker.start()

        except Exception as e:
            self.logger.error(f"Error starting import: {e}")
            QMessageBox.critical(self, "Error", f"Failed to start import:\n{str(e)}")
            self.reset_ui()

    def on_import_completed(self, success: bool, config: Dict[str, Any], warnings: List[str]):
        """Handle import completion."""
        self.reset_ui()

        if success:
            self.imported_config = config
            self.import_warnings = warnings

            # Show summary
            param_count = sum(len(section) if isinstance(section, dict) else 1
                            for section in config.values())

            message = f"Successfully imported {param_count} parameters."
            if warnings:
                message += f"\n\n{len(warnings)} warnings (see details in Advanced Settings log)."

            QMessageBox.information(self, "Import Successful", message)
            self.accept()  # Close dialog with success

        else:
            # warnings list contains error messages in this case
            error_msg = "\n".join(warnings) if warnings else "Unknown import error"
            QMessageBox.critical(self, "Import Failed", f"Failed to import parameters:\n\n{error_msg}")

    def get_imported_config(self) -> Tuple[Dict[str, Any], List[str]]:
        """Get the imported configuration and warnings."""
        return self.imported_config, self.import_warnings

    def reset_ui(self):
        """Reset UI to initial state."""
        self.import_button.setEnabled(bool(self.file_path_edit.text().strip()))
        self.progress_bar.setVisible(False)
        self.status_label.setText("Ready to import")

    def closeEvent(self, event):
        """Handle dialog close event."""
        if self.import_worker and self.import_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Import in Progress",
                "Import is currently running. Are you sure you want to cancel?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                if self.import_worker:
                    self.import_worker.terminate()
                    self.import_worker.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()