# Advanced Settings Tab Documentation

## Overview
The Advanced Settings tab provides system-level controls for AutoCAD integration, interface testing, and generation logging. This tab handles mock vs live AutoCAD modes, connection testing, timeout settings, and detailed build logging. It serves as the control center for technical aspects of the AutoCAD interface and generation process.

**Associated Backend Modules**:
- `autocad_interface.py` - AutoCAD connection management (real/mock)
- `orchestrator.py` - Generation process coordination
- `logging_config.py` - System logging configuration

**Configuration Section**: `advanced_settings` and `compliance_settings`

---

## Tab Layout Description

The tab is organized into two main group boxes:

1. **System Settings Group**: Contains interface selection, test controls, and timeout configuration
2. **Generation Details Group**: Contains build logging display with show/hide and clear controls

The tab uses a combination of grid layout (QGridLayout) for system settings and vertical layout (QVBoxLayout) for details, with organized controls for system configuration.

**Theme Support**: Uses standard PySide6 styling with appropriate colors for log messages that adapt to light/dark themes.

---

## UI Elements

### System Settings Group

#### Element: Mock AutoCAD Radio
- **Type**: QRadioButton
- **Label**: "Mock AutoCAD"
- **Config Key**: `config['advanced_settings']['mock_mode']` (part of radio group)
- **Default Value**: True (checked by default)
- **Range/Options**: Mock AutoCAD or Live AutoCAD (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the interface mode to mock (for development/testing) without requiring actual AutoCAD.
- **Backend Impact**:
  - `AutoCADInterface`: Uses mock implementation instead of COM connection
  - `Orchestrator`: Processes geometry without sending to real AutoCAD
  - `Modules`: Execute in mock mode with logging only (no AutoCAD entities created)

#### Element: Live AutoCAD Radio
- **Type**: QRadioButton
- **Label**: "Live AutoCAD"
- **Config Key**: `config['advanced_settings']['mock_mode']` (part of radio group)
- **Default Value**: False (unchecked)
- **Range/Options**: Mock AutoCAD or Live AutoCAD (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the interface mode to live (for actual generation) requiring active AutoCAD connection.
- **Backend Impact**:
  - `AutoCADInterface`: Establishes COM connection to real AutoCAD instance
  - `Orchestrator`: Sends geometry commands to real AutoCAD
  - `Modules`: Create actual AutoCAD entities when executed

#### Element: Test Button
- **Type**: QPushButton
- **Label**: "Test"
- **Config Key**: N/A (action button)
- **Default Value**: N/A
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Tests the currently selected AutoCAD interface (mock or live) to verify connectivity.
- **Backend Impact**: Triggers connection test and updates results field with status

#### Element: Test Results
- **Type**: QLineEdit (read-only)
- **Label**: N/A (displays test results)
- **Config Key**: N/A (display only)
- **Default Value**: "Ready to test interface..."
- **Range/Options**: N/A (read-only status display)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Shows the results of the interface test, indicating connection status.
- **Backend Impact**: Displays status from connection testing process

#### Element: Timeout Setting
- **Type**: QLineEdit (center-aligned with validator)
- **Label**: "Timeout:" (with "seconds" unit label)
- **Config Key**: `config['advanced_settings']['generation_timeout']`
- **Default Value**: 120
- **Range/Options**: 30 - 600 seconds (validated by QIntValidator)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the maximum time (in seconds) to wait for AutoCAD operations before timing out.
- **Backend Impact**:
  - `AutoCADInterface`: Uses timeout value for COM operations
  - `Orchestrator`: Applies timeout to generation process
  - Prevents hanging on unresponsive AutoCAD connections

### Generation Details Group

#### Element: Interface Logging Header
- **Type**: QLabel
- **Label**: "Interface Logging:"
- **Config Key**: N/A (informational only)
- **Default Value**: Fixed text
- **Range/Options**: N/A
- **Tooltip**: No specific tooltip defined
- **Purpose**: Provides header text for the logging section.
- **Backend Impact**: None - informational only

#### Element: Show/Hide Button
- **Type**: QPushButton
- **Label**: "Hide" / "Show"
- **Config Key**: N/A (visibility control)
- **Default Value**: "Hide" (initially shows details)
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Toggles visibility of the build logging text area to reduce screen clutter.
- **Backend Impact**: Controls visibility of the logging text area

#### Element: Clear Button
- **Type**: QPushButton
- **Label**: "Clear"
- **Config Key**: N/A (action button)
- **Default Value**: N/A
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Clears all content from the build logging text area.
- **Backend Impact**: Empties the logging display, resets to initial state

### Build Logging Display

#### Element: Advanced Details Text
- **Type**: QTextEdit (read-only)
- **Label**: Build logging display
- **Config Key**: N/A (display only)
- **Default Value**: Initial timestamped message about logging initialization
- **Range/Options**: N/A
- **Tooltip**: No specific tooltip defined
- **Purpose**: Displays detailed logging information during generation process, including timestamps and event types.
- **Backend Impact**: Receives log messages from various system components during operation

---

## Module Relationships

**Mock Mode** (always available):
- Uses: MockAutoCADInterface implementation
- Flow: Configuration → MockInterface → Logging only (no AutoCAD entities)

**Live Mode** (requires AutoCAD):
- Uses: RealAutoCADInterface with COM API
- Flow: Configuration → COM Connection → Real AutoCAD entities
- **Note**: Includes both existing instance detection and new instance startup

---

## Configuration Data Flow

```
UI Input → config['advanced_settings']['parameter'] → Interface.create() → AutoCAD Connection/Logging
```

**Example**:
```python
# User selects mock mode and sets timeout
config['advanced_settings']['mock_mode'] = True
config['advanced_settings']['generation_timeout'] = 120
AutoCADInterface.create() returns appropriate interface based on mock_mode setting
```

---

## Special Behaviors

- **Radio Group Exclusivity**: Only one interface mode (mock or live) can be selected at a time
- **System Event Logging**: The tab serves as a central logging hub for the entire application
- **Dynamic Logging**: Various application components can log events to this display via the class method
- **Connection Testing**: Tests both existing AutoCAD instances and can start new ones
- **Timeout Management**: Applies to all AutoCAD operations to prevent hanging
- **Visibility Toggle**: Build log can be hidden/shown to reduce interface clutter
- **Timestamped Entries**: All log messages include time stamps for debugging

---

## Signals & Connections

**Emitted Signals**:
- `parameters_changed` - When any advanced setting changes, carries no data
- `mock_mode_changed` - When mock mode setting changes, carries boolean (True for mock, False for live)
- `theme_changed` - When dark mode is toggled, carries boolean (True for dark, False for light)

**Connected Signals**:
- `mock_radio.toggled` → `update_interface_mode()` - Updates UI and logs mode change
- `live_radio.toggled` → `update_interface_mode()` - Updates UI and logs mode change
- `test_btn.clicked` → `test_interface()` - Executes interface test
- `clear_btn.clicked` → `clear_details()` - Clears logging display
- `show_hide_btn.clicked` → `toggle_details_visibility()` - Shows/hides logging

---

## User Workflow

1. Select interface mode using "Mock AutoCAD" for development or "Live AutoCAD" for actual generation
2. Adjust timeout value if longer operations are expected (30-600 seconds)
3. Click "Test" to verify the selected interface mode is working properly
4. Monitor test results in the status field
5. Use "Clear" button to reset the logging display when needed
6. Use "Show"/"Hide" to toggle visibility of the logging area
7. During generation, detailed logging appears in the text area with timestamps
8. The interface mode selection affects all subsequent generation operations

---

## Technical Notes

- Implements a singleton pattern with `_instance` class variable for global access to logging
- Provides class method `log_system_event()` for other components to write to the log
- The live AutoCAD test attempts to connect to existing instances first, then starts new instance if needed
- Uses win32com.client for COM interface with AutoCAD
- The timeout setting affects all AutoCAD operations to prevent indefinite hanging
- Implements thread-safe logging that can be accessed from any part of the application

---

## Related Documentation

- [AutoCAD Interface Documentation](../../core/autocad_interface.py)
- [Master Stair Orchestrator Documentation](../../core/orchestrator.py)
- [COM API Integration Guide](../../docs/03_technical_solutions/AUTOCAD_COM_INTEGRATION.md)