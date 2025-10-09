"""
Status Bar Manager for Spiral Stair UI
Handles bottom status bar with theme toggle, connection status, and AutoCAD controls.
"""
import logging
from PySide6.QtWidgets import QStatusBar, QPushButton, QLabel, QWidget, QSizePolicy
from PySide6.QtCore import Qt, Signal, QEvent, QObject
from PySide6.QtGui import QFont, QIcon

from .theme_manager import ThemeManager


class StatusBarWidget(QStatusBar):
    """Custom status bar widget with theme toggle, connection status, and AutoCAD controls."""
    
    # Signals
    theme_toggle_requested = Signal()
    new_drawing_requested = Signal()
    connection_toggle_requested = Signal()
    connection_status_changed = Signal(str)  # Emitted when connection status changes
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.theme_manager = ThemeManager()
        self.logger = logging.getLogger(__name__)
        self._sync_in_progress = False  # Prevent recursion loops
        
        # Connection state management
        self.connection_state = "not_tested"  # not_tested, testing, connected, failed
        self.current_mode = "mock"  # mock, live
        self.last_test_result = None  # success, failure, None
        
        self.setup_ui()
        self.apply_current_theme()
        self.update_connection_display()
        
    def setup_ui(self):
        """Initialize all status bar components."""
        # Theme toggle button (left side)
        self.theme_toggle_btn = QPushButton()
        self.theme_toggle_btn.setToolTip("Toggle between light and dark themes")
        self.theme_toggle_btn.setFlat(True)
        self.theme_toggle_btn.clicked.connect(self.theme_toggle_requested.emit)
        self.theme_toggle_btn.setFixedSize(30, 20)
        self.update_theme_toggle_icon()
        
        # New drawing button with document icon (center-left)
        self.new_drawing_btn = QPushButton()
        self.new_drawing_btn.setToolTip("Start new AutoCAD DWG")
        self.new_drawing_btn.setFlat(True)
        self.new_drawing_btn.clicked.connect(self.new_drawing_requested.emit)
        self.new_drawing_btn.setFixedSize(30, 20)
        # Use Unicode document icon for now, can replace with actual icon file later
        self.new_drawing_btn.setText("📄")
        self.new_drawing_btn.hide()  # Initially hidden, only show when connected to Live AutoCAD
        
        # Spacer to push everything to the right
        self.spacer = QWidget()
        self.spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        
        # Connection status label (right side, clickable)
        self.connection_status_label = QLabel("Connection: Not Tested")
        self.connection_status_label.setFont(QFont("Arial", 9))
        self.connection_status_label.setCursor(Qt.CursorShape.PointingHandCursor)
        self.connection_status_label.setMinimumWidth(220)  # Wider for more text
        self.connection_status_label.setMaximumWidth(220)  # Static width to prevent resizing
        self.connection_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)  # Center justify text
        
        # Test connection button (right of connection status)
        self.test_connection_btn = QPushButton()
        self.test_connection_btn.setToolTip("Test AutoCAD connection")
        self.test_connection_btn.setFlat(True)
        self.test_connection_btn.clicked.connect(self.test_connection)
        self.test_connection_btn.setFixedSize(40, 20)
        self.test_connection_btn.setText("TEST")  # Text instead of icon
        self.test_connection_btn.show()  # Always visible for testing
        
        # Connection status icon (far right)
        self.connection_icon_btn = QPushButton()
        self.connection_icon_btn.setFlat(True)
        self.connection_icon_btn.setEnabled(False)  # Not clickable, just visual
        self.connection_icon_btn.setFixedSize(20, 20)
        self.connection_icon_btn.setText("⚪")  # White/gray circle for not tested
        self.connection_icon_btn.setToolTip("Connection status - not tested")
        self.connection_icon_btn.show()
        
        # Add widgets to status bar - theme on left, document/connection/test/icon on right
        self.addWidget(self.theme_toggle_btn)
        self.addWidget(self.spacer)
        self.addPermanentWidget(self.new_drawing_btn)
        self.addPermanentWidget(self.connection_status_label)
        self.addPermanentWidget(self.test_connection_btn)
        self.addPermanentWidget(self.connection_icon_btn)
        
        # Connect mouse events for clickable connection status
        self.connection_status_label.mousePressEvent = self.on_connection_status_clicked
        
        # Add right-click context menu for connection status
        self.connection_status_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.connection_status_label.customContextMenuRequested.connect(self.show_connection_context_menu)
        
    def update_theme_toggle_icon(self):
        """Update theme toggle icon based on current theme."""
        if ThemeManager.is_dark_mode():
            self.theme_toggle_btn.setText("☀️")
        else:
            self.theme_toggle_btn.setText("🌙")
            
    def on_connection_status_clicked(self, event):
        """Handle connection status click to toggle between Mock and Live modes."""
        # Left click toggles connection mode
        if event.button() == Qt.MouseButton.LeftButton:
            self.connection_toggle_requested.emit()
            
    def show_connection_context_menu(self, position):
        """Show context menu for connection status."""
        from PySide6.QtWidgets import QMenu
        
        menu = QMenu(self)
        
        # Add test connection action
        test_action = menu.addAction("Test Connection")
        test_action.triggered.connect(self.test_connection)
        
        # Add toggle connection action
        toggle_action = menu.addAction("Toggle Connection Mode")
        toggle_action.triggered.connect(self.connection_toggle_requested.emit)
        
        # Show menu
        menu.exec(self.connection_status_label.mapToGlobal(position))
        
    def test_connection(self):
        """Test the current AutoCAD connection."""
        try:
            # Set testing state
            self.connection_state = "testing"
            self.update_connection_display()
            
            # Update test button status
            self.test_connection_btn.setText("⏳")  # Loading icon
            self.test_connection_btn.setEnabled(False)
            
            # Get current orchestrator via the StatusBarManager
            status_bar_manager = self.parent()
            if hasattr(status_bar_manager, 'main_window'):
                main_window = status_bar_manager.main_window
                orchestrator = main_window.orchestrator
            else:
                self.logger.error("Cannot find main_window in status bar manager")
                self.connection_state = "failed"
                self.last_test_result = "failure"
                self.test_connection_btn.setText("❌")
                self.update_connection_display()
                return
            if hasattr(orchestrator, 'autocad_interface') and orchestrator.autocad_interface:
                interface = orchestrator.autocad_interface
                
                if hasattr(interface, 'mock_mode') and interface.mock_mode:
                    # Test mock connection
                    self.current_mode = "mock"
                    if interface.is_connected():
                        # Success
                        self.connection_state = "connected"
                        self.last_test_result = "success"
                        self.test_connection_btn.setText("✅")
                        self.logger.info("Mock Mode connection test successful")
                    else:
                        # Failure
                        self.connection_state = "failed"
                        self.last_test_result = "failure"
                        self.test_connection_btn.setText("❌")
                        self.logger.warning("Mock Mode connection test failed")
                else:
                    # Test real AutoCAD connection
                    self.current_mode = "live"
                    if interface.is_connected():
                        # Success - AutoCAD is running with active document
                        self.connection_state = "connected"
                        self.last_test_result = "success"
                        self.test_connection_btn.setText("✅")
                        self.logger.info("Live AutoCAD connection test successful - active document found")
                    else:
                        # Check if AutoCAD was started but no document is open
                        try:
                            # Try to get AutoCAD application to see if it's running
                            import win32com.client
                            acad_app = win32com.client.GetActiveObject("AutoCAD.Application")
                            if acad_app:
                                # AutoCAD is running but no active document
                                self.connection_state = "connected"
                                self.last_test_result = "success"
                                self.test_connection_btn.setText("✅")
                                self.logger.info("Live AutoCAD connection test successful - AutoCAD running (no active document)")
                            else:
                                # AutoCAD not running
                                self.connection_state = "failed"
                                self.last_test_result = "failure"
                                self.test_connection_btn.setText("❌")
                                self.logger.warning("Live AutoCAD connection test failed - AutoCAD not running")
                        except Exception:
                            # AutoCAD not accessible
                            self.connection_state = "failed"
                            self.last_test_result = "failure"
                            self.test_connection_btn.setText("❌")
                            self.logger.warning("Live AutoCAD connection test failed - cannot access AutoCAD")
            else:
                # No interface available
                self.connection_state = "failed"
                self.last_test_result = "failure"
                self.test_connection_btn.setText("❌")
                self.logger.error("No AutoCAD interface available for testing")
                
            # Update display after test completion
            self.update_connection_display()
                
            # Reset test button after delay
            from PySide6.QtCore import QTimer
            QTimer.singleShot(3000, self.reset_test_button)
            
        except Exception as e:
            # Test error
            self.connection_state = "failed"
            self.last_test_result = "failure"
            self.test_connection_btn.setText("❌")
            self.logger.error(f"Connection test error: {str(e)}")
            
            # Update display after test completion
            self.update_connection_display()
            
            from PySide6.QtCore import QTimer
            QTimer.singleShot(3000, self.reset_test_button)
            
    def reset_test_button(self):
        """Reset the test connection button to normal state."""
        self.test_connection_btn.setText("TEST")
        self.test_connection_btn.setEnabled(True)
        
    
        
    def update_connection_status(self, status):
        """Update connection status display and show/hide new drawing button."""
        # Parse the status to determine mode and connection state
        if "Mock Mode" in status:
            self.current_mode = "mock"
            if self.last_test_result == "success":
                self.connection_state = "connected"
            elif self.last_test_result == "failure":
                self.connection_state = "failed"
            else:
                self.connection_state = "not_tested"
        elif "Live AutoCAD" in status:
            self.current_mode = "live"
            if self.last_test_result == "success":
                self.connection_state = "connected"
            elif self.last_test_result == "failure":
                self.connection_state = "failed"
            else:
                self.connection_state = "not_tested"
        else:
            self.connection_state = "not_tested"
        
        # Update the display
        self.update_connection_display()
        
        # Show/hide new drawing button based on connection type and state
        if self.connection_state == "connected" and self.current_mode == "live":
            self.new_drawing_btn.show()
        else:
            self.new_drawing_btn.hide()
        
        # Emit signal for synchronization with Advanced Settings (only if not already syncing)
        if not self._sync_in_progress:
            self.connection_status_changed.emit(status)
        
    
    
    def update_connection_display(self):
        """Update the connection status display based on current state."""
        if self.connection_state == "not_tested":
            # Not tested state - neutral gray
            self.connection_status_label.setText("Connection: Not Tested")
            self.connection_icon_btn.setText("⚪")
            self.connection_icon_btn.setToolTip("Connection status - not tested")
            color = "#999999" if ThemeManager.is_dark_mode() else "#666666"
            hover_color = "#777777" if ThemeManager.is_dark_mode() else "#555555"
            
        elif self.connection_state == "testing":
            # Testing state - blue
            mode_text = "Mock AutoCAD" if self.current_mode == "mock" else "Live AutoCAD"
            self.connection_status_label.setText(f"Testing {mode_text}...")
            self.connection_icon_btn.setText("🔄")
            self.connection_icon_btn.setToolTip("Testing connection...")
            color = "#4fc3f7" if ThemeManager.is_dark_mode() else "#0078d4"
            hover_color = "#29b6f6" if ThemeManager.is_dark_mode() else "#106ebe"
            
        elif self.connection_state == "connected":
            # Connected state - green
            if self.current_mode == "mock":
                mode_text = "Mock Mode"
                self.connection_status_label.setText(f"Connected to: {mode_text}")
                self.connection_icon_btn.setText("🟢")
                self.connection_icon_btn.setToolTip(f"Successfully connected to {mode_text}")
            else:
                # For Live AutoCAD, check if we have a drawing open
                try:
                    main_window = self.parent().main_window
                    orchestrator = main_window.orchestrator
                    if hasattr(orchestrator, 'autocad_interface') and orchestrator.autocad_interface:
                        interface = orchestrator.autocad_interface
                        if hasattr(interface, 'mock_mode') and not interface.mock_mode:
                            if interface.is_connected():
                                mode_text = "Live AutoCAD"
                                self.connection_status_label.setText(f"Connected to: {mode_text}")
                                self.connection_icon_btn.setText("🟢")
                                self.connection_icon_btn.setToolTip(f"Successfully connected to {mode_text} with active drawing")
                            else:
                                # AutoCAD running but no active drawing
                                mode_text = "Live AutoCAD (no drawing)"
                                self.connection_status_label.setText(f"Connected to: {mode_text}")
                                self.connection_icon_btn.setText("🟡")  # Yellow for partial connection
                                self.connection_icon_btn.setToolTip(f"AutoCAD running but no active drawing open")
                except:
                    mode_text = "Live AutoCAD"
                    self.connection_status_label.setText(f"Connected to: {mode_text}")
                    self.connection_icon_btn.setText("🟢")
                    self.connection_icon_btn.setToolTip(f"Successfully connected to {mode_text}")
            
            color = "#66bb6a" if ThemeManager.is_dark_mode() else "#2e7d32"
            hover_color = "#4caf50" if ThemeManager.is_dark_mode() else "#388e3c"
            
        elif self.connection_state == "failed":
            # Failed state - red
            mode_text = "Mock AutoCAD" if self.current_mode == "mock" else "Live AutoCAD"
            self.connection_status_label.setText(f"Failed: {mode_text}")
            self.connection_icon_btn.setText("🔴")
            self.connection_icon_btn.setToolTip(f"Failed to connect to {mode_text}")
            color = "#ef5350" if ThemeManager.is_dark_mode() else "#c62828"
            hover_color = "#e53935" if ThemeManager.is_dark_mode() else "#d32f2f"
            
        # Apply the styling
        self.connection_status_label.setStyleSheet(
            f"QLabel {{ color: {color}; }} "
            f"QLabel:hover {{ color: {hover_color}; text-decoration: underline; }}"
        )
    
    def set_connection_mode(self, mode):
        """Set the connection mode (mock/live) without testing."""
        if mode in ["mock", "live"]:
            self.current_mode = mode
            # If we haven't tested yet, keep the not_tested state
            if self.connection_state == "not_tested":
                self.update_connection_display()
            # If we had a previous test result, update the display to reflect the new mode
            elif self.connection_state in ["connected", "failed"]:
                self.update_connection_display()
    
    def set_icons_visibility(self, visible: bool):
        """Show or hide all icons except the theme toggle button.
        
        When visible is False (status bar is disabled), only the theme toggle button
        remains visible in the lower-left corner. When visible is True (status bar enabled),
        all icons are shown as normal.
        """
        # The theme toggle button should always be visible
        self.theme_toggle_btn.setVisible(True)
        
        # For all other status bar items, use the visibility setting
        self.new_drawing_btn.setVisible(visible)
        self.connection_status_label.setVisible(visible)
        self.test_connection_btn.setVisible(visible)
        self.connection_icon_btn.setVisible(visible)
        
        # The spacer visibility should match the other items when they're hidden
        # For this implementation, we will just control the visibility of the individual widgets
        # The positioning remains the same as originally designed, but we hide the appropriate widgets

    def apply_current_theme(self):
        """Apply current theme to status bar components."""
        if ThemeManager.is_dark_mode():
            # Dark theme styling
            self.setStyleSheet("""
                QStatusBar {
                    background-color: #2b2b2b;
                    color: #ffffff;
                    border-top: 1px solid #555555;
                }
                QPushButton {
                    background-color: transparent;
                    color: #ffffff;
                    border: none;
                    padding: 2px;
                }
                QPushButton:hover {
                    background-color: #444444;
                }
                QLabel {
                    color: #ffffff;
                }
                #connection_status_label {
                    color: #4fc3f7;
                }
                #connection_status_label:hover {
                    color: #29b6f6;
                    text-decoration: underline;
                }
                #test_connection_btn {
                    background-color: #6e6e6e;
                    color: #ffffff;
                    border: 1px solid #5a5a5a;
                    border-radius: 3px;
                    font-weight: normal;
                    font-size: 8pt;
                    padding: 2px 6px;
                }
                #test_connection_btn:hover {
                    background-color: #5a5a5a;
                }
                #test_connection_btn:pressed {
                    background-color: #4a4a4a;
                }
                #connection_icon_btn {
                    background-color: transparent;
                    border: none;
                }
            """)
        else:
            # Light theme styling
            self.setStyleSheet("""
                QStatusBar {
                    background-color: #e0e0e0;
                    color: #333333;
                    border-top: 1px solid #cccccc;
                }
                QPushButton {
                    background-color: transparent;
                    color: #333333;
                    border: none;
                    padding: 2px;
                }
                QPushButton:hover {
                    background-color: #d0d0d0;
                }
                QLabel {
                    color: #333333;
                }
                #connection_status_label {
                    color: #0078d4;
                }
                #connection_status_label:hover {
                    color: #106ebe;
                    text-decoration: underline;
                }
                #test_connection_btn {
                    background-color: #8c8c8c;
                    color: #ffffff;
                    border: 1px solid #7a7a7a;
                    border-radius: 3px;
                    font-weight: normal;
                    font-size: 8pt;
                    padding: 2px 6px;
                }
                #test_connection_btn:hover {
                    background-color: #7a7a7a;
                }
                #test_connection_btn:pressed {
                    background-color: #6a6a6a;
                }
                #connection_icon_btn {
                    background-color: transparent;
                    border: none;
                }
            """)
        # Set object names for specific styling
        self.connection_status_label.setObjectName("connection_status_label")
        self.test_connection_btn.setObjectName("test_connection_btn")
        self.connection_icon_btn.setObjectName("connection_icon_btn")


class StatusBarManager(QObject):
    """Manages the status bar lifecycle and interactions."""
    
    # Signals
    connection_status_changed = Signal(str)  # Emitted when connection status changes
    
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.status_bar = None
        self.is_visible = True
        self.logger = logging.getLogger(__name__)
        self._sync_in_progress = False  # Prevent recursion loops
        self._suppress_sync = False  # Prevent redundant synchronization calls
        
    def create_status_bar(self):
        """Create and initialize the status bar."""
        if self.status_bar is None:
            self.status_bar = StatusBarWidget(self.main_window)
            
            # Connect signals
            self.status_bar.theme_toggle_requested.connect(self.toggle_theme)
            self.status_bar.new_drawing_requested.connect(self.start_new_drawing)
            self.status_bar.connection_toggle_requested.connect(self.toggle_connection_mode)
            # Forward connection status changes from status bar widget
            self.status_bar.connection_status_changed.connect(self.on_status_bar_connection_changed)
            
            # Set initial connection status from orchestrator
            self.update_connection_status_from_orchestrator()
            
            # Set status bar on main window
            self.main_window.setStatusBar(self.status_bar)
            
            # Apply initial visibility setting for icons
            from .preferences_dialog import PreferencesDialog
            icons_enabled = PreferencesDialog.get_status_bar_icons_enabled()
            self.toggle_icons_visibility(icons_enabled)

            # Apply initial visibility setting for the entire bar
            self.update_visibility()
            
        self.logger.info("Status bar created successfully")
        
    def toggle_theme(self):
        """Handle theme toggle request."""
        # Toggle theme using ThemeManager
        new_theme = ThemeManager.toggle_theme()
        is_dark = (new_theme == ThemeManager.DARK_THEME)
        
        # Update status bar components
        self.status_bar.update_theme_toggle_icon()
        self.status_bar.apply_current_theme()
        
        # Apply theme to entire UI by calling main window's theme change method
        self.main_window.on_theme_changed(is_dark)
        
        self.logger.info(f"Theme toggled from status bar to {'Dark' if is_dark else 'Light'} Mode")
        
    def start_new_drawing(self):
        """Handle new drawing request."""
        try:
            orchestrator = self.main_window.orchestrator
            if hasattr(orchestrator, 'autocad_interface') and orchestrator.autocad_interface:
                orchestrator.autocad_interface.new_drawing()
                self.logger.info("New AutoCAD drawing created")
            else:
                self.logger.warning("AutoCAD interface not available - connect to AutoCAD first")
        except Exception as e:
            self.logger.error(f"Error creating new drawing: {e}")
            
    def toggle_connection_mode(self):
        """Toggle between Mock and Live AutoCAD connection modes."""
        try:
            orchestrator = self.main_window.orchestrator
            if hasattr(orchestrator, 'toggle_connection_mode'):
                orchestrator.toggle_connection_mode()
                self.update_connection_status_from_orchestrator()
                self.logger.info("Toggled AutoCAD connection mode")
            else:
                # For now, just toggle the mock mode environment variable
                import os
                current_mode = os.environ.get('AUTOCAD_MOCK_MODE', 'false').lower()
                new_mode = 'true' if current_mode == 'false' else 'false'
                os.environ['AUTOCAD_MOCK_MODE'] = new_mode
                
                # Update status display
                if new_mode == 'true':
                    new_status = "Mock Mode"
                else:
                    new_status = "Live AutoCAD"
                    
                self.status_bar.update_connection_status(new_status)
                self.connection_status_changed.emit(new_status)
                    
                self.logger.info(f"Toggled to {new_mode} mode")
        except Exception as e:
            self.logger.error(f"Error toggling connection mode: {e}")
            
    def update_connection_status_from_orchestrator(self):
        """Update connection status based on orchestrator state."""
        # Temporarily suppress synchronization to prevent duplicate calls
        self._suppress_sync = True
        try:
            if hasattr(self.main_window, 'orchestrator'):
                orchestrator = self.main_window.orchestrator
                if hasattr(orchestrator, 'autocad_interface'):
                    interface = orchestrator.autocad_interface
                    if hasattr(interface, 'mock_mode') and interface.mock_mode:
                        self.status_bar.set_connection_mode("mock")
                    else:
                        self.status_bar.set_connection_mode("live")
                else:
                    # No interface available - keep not_tested state
                    self.status_bar.connection_state = "not_tested"
                    self.status_bar.update_connection_display()
            else:
                # No orchestrator - keep not_tested state
                self.status_bar.connection_state = "not_tested"
                self.status_bar.update_connection_display()
        finally:
            self._suppress_sync = False
            
    def update_visibility(self):
        """Update status bar visibility based on user preference."""
        if self.status_bar:
            # Check user preference from QSettings
            from PySide6.QtCore import QSettings
            settings = QSettings()
            show_status_bar = settings.value("ui/show_status_bar", True, type=bool)
            
            if show_status_bar:
                self.status_bar.show()
            else:
                self.status_bar.hide()
                
            self.is_visible = show_status_bar
            self.logger.info(f"Status bar visibility set to: {show_status_bar}")
            
    def toggle_visibility(self, visible):
        """Toggle status bar visibility and save preference."""
        from PySide6.QtCore import QSettings
        settings = QSettings()
        settings.setValue("ui/show_status_bar", visible)
        
        if self.status_bar:
            if visible:
                self.status_bar.show()
            else:
                self.status_bar.hide()
                
        self.is_visible = visible
        self.logger.info(f"Status bar visibility toggled to: {visible}")
        
    def toggle_icons_visibility(self, visible: bool):
        """Toggle the visibility of status bar icons."""
        if self.status_bar:
            self.status_bar.set_icons_visibility(visible)
            self.logger.info(f"Status bar icons visibility set to: {visible}")

    def on_theme_changed(self, is_dark):
        """Handle theme change events."""
        if self.status_bar:
            self.status_bar.update_theme_toggle_icon()
            self.status_bar.apply_current_theme()
            
    def on_connection_status_changed(self, status):
        """Handle connection status changes."""
        if self.status_bar:
            self.status_bar.update_connection_status(status)

    def on_status_bar_connection_changed(self, status):
        """Handle connection status changes from status bar and synchronize with main UI."""
        # Prevent recursion loops and redundant synchronization
        if self._sync_in_progress or self._suppress_sync:
            return
        
        self._sync_in_progress = True
        try:
            # Update Advanced Settings tab if available
            if hasattr(self.main_window, 'advanced_tab') and self.main_window.advanced_tab:
                try:
                    # Convert status string to boolean for Advanced Settings
                    is_mock_mode = "Mock Mode" in status
                    # Update the mock mode radio buttons in Advanced Settings using new method
                    self.main_window.advanced_tab.set_mock_mode_from_status_bar(is_mock_mode)
                    self.logger.info(f"Synchronized status bar connection status '{status}' with Advanced Settings tab")
                except Exception as e:
                    self.logger.warning(f"Failed to synchronize with Advanced Settings tab: {e}")
        finally:
            self._sync_in_progress = False
