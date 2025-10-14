from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                               QGroupBox, QPushButton, QTextEdit, QHBoxLayout)
from PySide6.QtCore import Signal
from PySide6.QtGui import QFont
import sys
from io import StringIO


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

        # Details group - expanded to fill the space left by removed System Settings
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
        # Remove maximum height to allow it to expand vertically
        details_layout.addWidget(self.advanced_details_text)

        layout.addWidget(details_group, 1)  # Expand to fill available space
    
    def connect_signals(self):
        """Connect all input field signals to change notification."""
        # Note: IBC checkbox moved to Basic Parameters tab

        # Button connections for logging area
        self.clear_btn.clicked.connect(self.clear_details)
        self.show_hide_btn.clicked.connect(self.toggle_details_visibility)
    


    

    

    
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
        # Return default value since mock_radio no longer exists
        return True  # Default to mock mode
    
    def set_mock_mode_from_status_bar(self, is_mock_mode):
        """Set mock mode from status bar synchronization."""
        # Prevent recursion loops
        # Do nothing since mock_radio no longer exists
        pass
    
    def get_configuration(self):
        """Extract configuration from UI inputs."""
        try:
            return {
                "compliance_settings": {
                    "ibc_compliance_enabled": True,  # IBC toggle moved to Basic Parameters tab
                    "regional_code": "IBC_2021"
                },
                "advanced_settings": {
                    # Return default values since system settings are removed
                    "mock_mode": True,  # Default to mock mode
                    "generation_timeout": 120  # Default timeout
                }
            }
            
        except Exception as e:
            raise ValueError(f"Error extracting advanced settings configuration: {str(e)}")
    
    def reset_to_defaults(self):
        """Reset all controls to their default values."""
        # Note: IBC checkbox moved to Basic Parameters tab
        
        # Clear details
        self.advanced_details_text.clear()
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.advanced_details_text.append(f"[{timestamp}] Interface logging reset. Generation details will appear here when spiral stair generation begins...\n")
    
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