from PySide6.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel, QLineEdit, 
                               QCheckBox, QGroupBox, QPushButton, QTextEdit, QHBoxLayout, 
                               QRadioButton, QButtonGroup)
from PySide6.QtCore import Qt, Signal, QEvent
from PySide6.QtGui import QFont, QIntValidator
import sys
from io import StringIO

# AutoCAD connection will be handled with dynamic imports to avoid import errors


class AdvancedSettingsTab(QWidget):
    """Advanced Settings tab component for the Spiral Stair UI."""
    
    # Signals for communicating with main UI
    parameters_changed = Signal()  # Emitted when any parameter changes
    mock_mode_changed = Signal(bool)  # Emitted when mock mode changes
    theme_changed = Signal(bool)  # Emitted when dark mode is toggled (bool = is_dark)
    
    # Class variable to hold the singleton instance for global access
    _instance = None
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # Set the class instance for global access
        AdvancedSettingsTab._instance = self
        self._sync_in_progress = False  # Prevent recursion loops
        self.setup_ui()
        self.connect_signals()
        self.setup_logging_capture()
    
    def setup_ui(self):
        """Setup the Advanced Settings tab UI."""
        layout = QVBoxLayout(self)

        # Note: IBC Compliance toggle moved to Basic Parameters tab Components box for better UX

        # System group (compact)
        system_group = QGroupBox("System Settings")
        system_layout = QGridLayout(system_group)
        system_layout.setSpacing(8)

        # Interface selection radio buttons (centered)
        self.mock_radio = QRadioButton("Mock AutoCAD")
        self.live_radio = QRadioButton("Live AutoCAD")
        self.mock_radio.setChecked(True)  # Default to mock mode
        
        # Create button group to ensure only one can be selected
        self.interface_group = QButtonGroup()
        self.interface_group.addButton(self.mock_radio)
        self.interface_group.addButton(self.live_radio)
        
        # Create horizontal layout for radio buttons (left-aligned)
        radio_layout = QHBoxLayout()
        radio_layout.addWidget(self.mock_radio)
        radio_layout.addWidget(self.live_radio)
        radio_layout.addStretch()  # Push everything to the left
        radio_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create widget to hold the radio layout
        radio_widget = QWidget()
        radio_widget.setLayout(radio_layout)
        system_layout.addWidget(radio_widget, 0, 0, 1, 3)  # Span across all columns


        # Test button and results
        self.test_btn = QPushButton("Test")
        self.test_btn.setMaximumWidth(60)  # Make test button much smaller
        # Apply neutral styling
        self.test_btn.setStyleSheet("""
            QPushButton {
                background-color: #8c8c8c;
                color: #ffffff;
                border: 1px solid #7a7a7a;
                border-radius: 3px;
                font-weight: normal;
                font-size: 9pt;
                padding: 2px 8px;
            }
            QPushButton:hover {
                background-color: #7a7a7a;
            }
            QPushButton:pressed {
                background-color: #6a6a6a;
            }
        """)
        self.test_results_edit = QLineEdit("Ready to test interface...")
        self.test_results_edit.setReadOnly(True)

        system_layout.addWidget(self.test_btn, 1, 0)
        system_layout.addWidget(self.test_results_edit, 1, 1, 1, 2)  # Span 2 columns
        
        # Set column stretch to make results textbox take most of the space
        system_layout.setColumnStretch(0, 0)  # Test button column - no stretch
        system_layout.setColumnStretch(1, 1)  # Results column - stretch
        system_layout.setColumnStretch(2, 1)  # Results column continuation - stretch

        # Timeout setting (left-aligned)
        timeout_layout = QHBoxLayout()
        timeout_label = QLabel("Timeout:")
        self.timeout_edit = QLineEdit("120")
        self.timeout_edit.setAlignment(Qt.AlignCenter)
        self.timeout_edit.setMaximumWidth(80)  # Make narrower
        timeout_validator = QIntValidator(30, 600)  # 30 - 600 seconds
        self.timeout_edit.setValidator(timeout_validator)
        timeout_unit = QLabel("seconds")
        
        timeout_layout.addWidget(timeout_label)
        timeout_layout.addWidget(self.timeout_edit)
        timeout_layout.addWidget(timeout_unit)
        timeout_layout.addStretch()  # Push everything to the left
        timeout_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create widget to hold timeout layout
        timeout_widget = QWidget()
        timeout_widget.setLayout(timeout_layout)
        system_layout.addWidget(timeout_widget, 2, 0, 1, 3)  # Span across all columns

        layout.addWidget(system_group)

        # Details group
        details_group = QGroupBox("Generation Details")
        details_layout = QVBoxLayout(details_group)
        details_layout.setSpacing(4)  # Tighter spacing

        # Move Interface Logging header and buttons to the very top
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_label = QLabel("Interface Logging:")
        header_label.setFont(QFont("Arial", 10, QFont.Bold))
        header_layout.addWidget(header_label)

        self.show_hide_btn = QPushButton("Hide")
        self.clear_btn = QPushButton("Clear")
        # Move buttons right after the label with minimal stretch
        header_layout.addStretch()
        header_layout.addWidget(self.show_hide_btn)
        header_layout.addWidget(self.clear_btn)

        details_layout.addLayout(header_layout)

        self.advanced_details_text = QTextEdit()
        from datetime import datetime
        initial_timestamp = datetime.now().strftime("%H:%M:%S")
        self.advanced_details_text.setPlainText(f"[{initial_timestamp}] Interface logging initialized. Generation details will appear here when spiral stair generation begins...\n")
        self.advanced_details_text.setReadOnly(True)
        self.advanced_details_text.setMaximumHeight(200)  # Approximate height=12
        details_layout.addWidget(self.advanced_details_text)

        layout.addWidget(details_group, 1)  # Expand
    
    def connect_signals(self):
        """Connect all input field signals to change notification."""
        # Note: IBC checkbox moved to Basic Parameters tab

        # System settings
        self.mock_radio.toggled.connect(self.update_interface_mode)
        self.live_radio.toggled.connect(self.update_interface_mode)
        self.timeout_edit.textChanged.connect(self.parameters_changed.emit)


        # Test button connection
        self.test_btn.clicked.connect(self.test_interface)

        # Button connections
        self.clear_btn.clicked.connect(self.clear_details)
        self.show_hide_btn.clicked.connect(self.toggle_details_visibility)
    
    def update_interface_mode(self):
        """Update interface mode when radio button changes."""
        mock_mode = self.mock_radio.isChecked()
        mode_text = "Mock AutoCAD" if mock_mode else "Live AutoCAD"
        self.test_results_edit.setText(f"Ready to test {mode_text}...")

        # Log interface mode change
        self.add_system_log(f"Interface mode changed to: {mode_text}", "PARAMETER")

        # Emit signal for main UI (only if not syncing)
        if not self._sync_in_progress:
            self.mock_mode_changed.emit(mock_mode)
            self.parameters_changed.emit()

        print(f"Interface mode: {'Mock' if mock_mode else 'Live'} AutoCAD")

    
    def test_interface(self):
        """Test the currently selected interface."""
        if self.mock_radio.isChecked():
            # Test mock interface
            self.add_system_log("Starting Mock AutoCAD interface test", "TEST")
            self.test_results_edit.setText("Mock AutoCAD: Connection successful")
            self.add_system_log("Mock AutoCAD test completed successfully", "TEST")
            print("Testing Mock AutoCAD interface...")
        else:
            # Test live AutoCAD interface
            self.add_system_log("Starting Live AutoCAD connection test", "TEST")
            self.test_results_edit.setText("Live AutoCAD: Testing connection...")
            self.test_autocad_connection()
    
    def test_autocad_connection(self):
        """Test connection to live AutoCAD using COM interface."""
        try:
            # Import win32com for COM interface
            import win32com.client
            self.add_system_log("win32com.client imported successfully", "TEST")
            
            # Get timeout value
            try:
                timeout = int(self.timeout_edit.text())
                self.add_system_log(f"Using timeout value: {timeout}s", "TEST")
            except ValueError:
                timeout = 120
                self.add_system_log(f"Invalid timeout, using default: {timeout}s", "WARNING")
            
            print(f"Attempting to connect to AutoCAD with {timeout}s timeout...")
            self.add_system_log(f"Attempting AutoCAD connection with {timeout}s timeout", "TEST")
            
            # Try to connect to existing AutoCAD instance
            try:
                self.add_system_log("Searching for existing AutoCAD instance", "TEST")
                acad_app = win32com.client.GetActiveObject("AutoCAD.Application")
                acad_doc = acad_app.ActiveDocument
                
                # Test basic functionality
                app_name = acad_app.Name
                doc_name = acad_doc.Name
                
                success_msg = f"Live AutoCAD: Connected to {app_name} - Document: {doc_name}"
                self.test_results_edit.setText(success_msg)
                self.add_system_log(f"Connected to existing AutoCAD: {app_name}", "TEST")
                self.add_system_log(f"Active document: {doc_name}", "TEST")
                print(f"✓ AutoCAD connection successful: {app_name}")
                
            except Exception as e1:
                self.add_system_log(f"No active AutoCAD instance found: {str(e1)}", "TEST")
                print(f"No active AutoCAD instance found: {e1}")
                
                # Try to start new AutoCAD instance
                try:
                    self.add_system_log("Attempting to start new AutoCAD instance", "TEST")
                    acad_app = win32com.client.Dispatch("AutoCAD.Application")
                    acad_app.Visible = True
                    
                    # Wait a moment for AutoCAD to initialize
                    self.add_system_log("Waiting for AutoCAD to initialize (2s)", "TEST")
                    import time
                    time.sleep(2)
                    
                    app_name = acad_app.Name
                    success_msg = f"Live AutoCAD: Started new instance - {app_name}"
                    self.test_results_edit.setText(success_msg)
                    self.add_system_log(f"New AutoCAD instance started: {app_name}", "TEST")
                    print(f"✓ AutoCAD started successfully: {app_name}")
                    
                except Exception as e2:
                    error_msg = f"Live AutoCAD: Failed to start - {str(e2)}"
                    self.test_results_edit.setText(error_msg)
                    self.add_system_log(f"Failed to start AutoCAD: {str(e2)}", "ERROR")
                    print(f"✗ AutoCAD connection failed: {e2}")
                    
        except ImportError:
            # win32com not available
            error_msg = "Live AutoCAD: win32com module not available"
            self.test_results_edit.setText(error_msg)
            self.add_system_log("win32com.client module not available", "ERROR")
            print("✗ win32com.client not available for AutoCAD connection")
            
        except Exception as e:
            # General error
            error_msg = f"Live AutoCAD: Connection error - {str(e)}"
            self.test_results_edit.setText(error_msg)
            self.add_system_log(f"AutoCAD connection error: {str(e)}", "ERROR")
            print(f"✗ AutoCAD connection error: {e}")
            
        # Log test completion
        self.add_system_log("Live AutoCAD connection test completed", "TEST")
    
    def clear_details(self):
        """Clear the details text area."""
        self.advanced_details_text.clear()
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.advanced_details_text.append(f"[{timestamp}] Details cleared.\n")
    
    def toggle_details_visibility(self):
        """Toggle the visibility of the details text area."""
        if self.advanced_details_text.isVisible():
            self.advanced_details_text.hide()
            self.show_hide_btn.setText("Show")
        else:
            self.advanced_details_text.show()
            self.show_hide_btn.setText("Hide")
    
    def add_detail_message(self, message):
        """Add a message to the details text area with timestamp."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        self.advanced_details_text.append(formatted_message)
    
    def get_mock_mode(self):
        """Get current mock mode state."""
        return self.mock_radio.isChecked()
    
    def set_mock_mode_from_status_bar(self, is_mock_mode):
        """Set mock mode from status bar synchronization."""
        # Prevent recursion loops
        if self._sync_in_progress:
            return
        
        self._sync_in_progress = True
        try:
            self.mock_radio.setChecked(is_mock_mode)
            self.update_interface_mode()
        finally:
            self._sync_in_progress = False
    
    def get_configuration(self):
        """Extract configuration from UI inputs."""
        try:
            # Get timeout value
            timeout = 120  # Default
            try:
                timeout = int(self.timeout_edit.text())
            except ValueError:
                pass

            return {
                "compliance_settings": {
                    "ibc_compliance_enabled": True,  # IBC toggle moved to Basic Parameters tab
                    "regional_code": "IBC_2021"
                },
                "advanced_settings": {
                    "mock_mode": self.mock_radio.isChecked(),
                    "generation_timeout": timeout
                }
            }
            
        except Exception as e:
            raise ValueError(f"Error extracting advanced settings configuration: {str(e)}")
    
    def reset_to_defaults(self):
        """Reset all controls to their default values."""
        # Note: IBC checkbox moved to Basic Parameters tab
        
        # System settings
        self.mock_radio.setChecked(True)
        self.timeout_edit.setText("120")
        self.test_results_edit.setText("Ready to test Mock AutoCAD...")
        
        # Clear details
        self.advanced_details_text.clear()
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.advanced_details_text.append(f"[{timestamp}] Interface logging reset. Generation details will appear here when spiral stair generation begins...\n")
        
        # Update interface mode
        self.update_interface_mode()
    
    def setup_logging_capture(self):
        """Setup system to capture all print statements and system events."""
        # Store original stdout and stderr
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        
        # Don't redirect stdout/stderr immediately - let main UI handle it
        # But provide methods for other components to log here
        pass
    

    @classmethod
    def log_system_event(cls, message, event_type="INFO"):
        """Class method to log system events from anywhere in the application."""
        if cls._instance:
            cls._instance.add_system_log(message, event_type)
    
    def add_system_log(self, message, event_type="INFO"):
        """Add a system log message with event type."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Format message based on event type
        if event_type == "PARAMETER":
            formatted_message = f"[{timestamp}] 🔧 PARAMETER: {message}"
        elif event_type == "TEST":
            formatted_message = f"[{timestamp}] 🧪 TEST: {message}"
        elif event_type == "VALIDATION":
            formatted_message = f"[{timestamp}] ✅ VALIDATION: {message}"
        elif event_type == "ERROR":
            formatted_message = f"[{timestamp}] ❌ ERROR: {message}"
        elif event_type == "WARNING":
            formatted_message = f"[{timestamp}] ⚠️  WARNING: {message}"
        elif event_type == "MOCK":
            formatted_message = f"[{timestamp}] 🎭 MOCK: {message}"
        elif event_type == "GENERATION":
            formatted_message = f"[{timestamp}] ⚙️ GENERATION: {message}"
        else:
            formatted_message = f"[{timestamp}] ℹ️  {event_type}: {message}"
        
        self.advanced_details_text.append(formatted_message)