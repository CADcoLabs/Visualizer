# Phase 4: 3D Viewer UI Integration - Detailed Implementation Plan

**Document Version**: 1.0
**Created**: October 9, 2025
**Project**: VISUALIZER - Spiral Stair 3D Visualization System
**Phase**: 4 - Main UI Integration

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Design Requirements](#design-requirements)
3. [Architecture Overview](#architecture-overview)
4. [Implementation Phases](#implementation-phases)
5. [Detailed File Modifications](#detailed-file-modifications)
6. [New Files to Create](#new-files-to-create)
7. [Testing Strategy](#testing-strategy)
8. [Deployment Updates](#deployment-updates)
9. [Troubleshooting Guide](#troubleshooting-guide)

---

## Executive Summary

### What We're Building

Integrate the working PyVista 3D viewer (from Phase 3 prototypes) into the main VISUALIZER UI. The viewer will appear on the right side of the application window using a QSplitter layout, allowing users to see their spiral stair design rendered in photorealistic 3D alongside the input parameter controls.

### Key Goals

- **Layout**: Horizontal QSplitter with current UI on left, 3D viewer on right
- **Resizability**: Window can be resized/maximized, but UI panel has minimum size (current static size)
- **Update Modes**: Real-time updates OR manual "Update" button (user preference)
- **State Persistence**: Remember viewer visibility, size, and update mode between sessions
- **Function Over Form**: Get it working first, optimize later

### Success Criteria

✅ User can see 3D preview of stair design in the same window as inputs
✅ User can toggle between real-time and manual update modes
✅ User can show/hide viewer panel
✅ Application remembers user preferences between sessions
✅ All existing UI functionality remains intact
✅ Launch_Visualizer.bat still works as primary launcher

---

## Design Requirements

### Layout Requirements

**Primary Layout: QSplitter (Horizontal)**

```
┌─────────────────────────────────────────────────────────────────────┐
│ VISUALIZER - Spiral Stair Designer                   [_] [□] [X]   │
├─────────────────────────────────────────────────────────────────────┤
│ File  Edit  View  Help                                              │
├───────────────────────┬─────────────────────────────────────────────┤
│                       │  ┌──── Viewer Controls Panel ─────────┐    │
│  Current UI Panel     │  │ Camera: [Top] [Front] [Iso]        │    │
│                       │  │ Material: [Brushed Aluminum ▼]     │    │
│  ┌─── Tabs ────────┐ │  │ Lighting: [Studio ▼]               │    │
│  │ Basic | Advanced│ │  │ [📷 Screenshot] [🔄 Reset Camera]  │    │
│  │ Components | IBC│ │  └─────────────────────────────────────┘    │
│  └─────────────────┘ │                                              │
│                       │                                              │
│  All current inputs   │         PyVista 3D Viewer                   │
│  (unchanged layout)   │      (Interactive rendering)                │
│                       │                                              │
│                       │    Mouse Controls:                          │
│                       │    • Left-drag: Rotate                      │
│  IBC Compliance Box   │    • Scroll: Zoom                           │
│  (current size)       │    • Right-drag: Pan                        │
│                       │    • Right-click: Context menu              │
│                       │                                              │
├───────────────────────┴─────────────────────────────────────────────┤
│ [🔄 Update] [👁 Viewer: ON] [⚙ Real-time: OFF]          Status: OK │
└─────────────────────────────────────────────────────────────────────┘
        ▲            ▲                ▲                          ▲
    Manual      Viewer          Real-time               Status messages
    update    visibility         update
    button      toggle            toggle

         ▲ Draggable splitter divider (between panels)
```

### Window Sizing Requirements

**Minimum Window Size:**
- **UI Panel Minimum Width**: Current static width (exact pixels to be measured from current UI)
- **UI Panel Minimum Height**: Current static height (exact pixels to be measured from current UI)
- **Viewer Panel Minimum Width**: 400 pixels (enough to see 3D model)
- **Total Minimum Window Width**: UI panel min width + 400px
- **Total Minimum Window Height**: UI panel min height

**Resizing Behavior:**
- Window can be resized larger by user
- Window can be maximized to full screen
- Splitter divider can be dragged left/right
- UI panel CANNOT shrink below its minimum size
- Viewer panel gets all extra horizontal space when window is enlarged
- If viewer is hidden, window can shrink to just UI panel minimum

**Initial State:**
- Window opens at a comfortable default size (UI panel + moderate viewer width)
- Splitter positioned to give viewer ~60% of window width (or last saved position)
- Viewer panel visible but can be toggled off

### Update Mode Requirements

**Two Update Modes:**

1. **Real-time Mode (OFF by default)**
   - Viewer automatically updates whenever ANY parameter changes
   - Uses Qt signal/slot connections to detect config changes
   - May have 2-5 second lag during updates (acceptable for now)
   - User can disable if performance is sluggish

2. **Manual Mode (ON by default)**
   - Viewer only updates when user clicks "Update" button
   - User can change multiple parameters, then click Update once
   - More predictable, user controls when rendering happens

**Toggle Locations:**
- **Bottom Bar**: Always-visible "Real-time: ON/OFF" toggle button
- **Help → Preferences**: Checkbox for "Enable real-time viewer updates"
- Both toggles stay synchronized (changing one updates the other)

**Preference Persistence:**
- Save user's choice to config file (e.g., `config/user_preferences.json`)
- On startup, load saved preference and apply it
- Default to Manual Mode if no saved preference exists

### Viewer Controls Requirements

**Control Elements Needed:**

1. **Camera Preset Buttons** (instant view changes)
   - Top View button
   - Front View button
   - Side View button
   - Isometric View button (default)
   - Reset Camera button (return to default iso view)

2. **Material Selection Dropdown**
   - Brushed Aluminum (default)
   - Anodized Aluminum
   - Painted Aluminum
   - Galvanized Steel

3. **Lighting Preset Dropdown**
   - Studio Lighting (default)
   - Outdoor Sunlight
   - Presentation Lighting

4. **Action Buttons**
   - Screenshot button (saves PNG to user-selected location)
   - Reset Camera button (return to default view)

5. **Display Toggles** (optional for Phase 4A, can add later)
   - Show/Hide Edges checkbox
   - Wireframe vs. Solid toggle
   - Background color picker

**Control Placement (Phase 4A - Simple Approach):**

Create a **Viewer Controls Panel** as a small widget above the PyVista viewer:

```
┌────────────────────────────────────────┐
│ ┌──── Viewer Controls Panel ────────┐ │
│ │ Camera: [Top][Front][Side][Iso]   │ │
│ │ Material: [Brushed Aluminum ▼]    │ │
│ │ Lighting: [Studio ▼]              │ │
│ │ [📷 Screenshot] [🔄 Reset Camera] │ │
│ └────────────────────────────────────┘ │
│                                        │
│        PyVista Viewer Widget           │
│                                        │
└────────────────────────────────────────┘
```

- Controls are grouped logically in a compact horizontal panel
- Panel sits at top of viewer area (inside the right QSplitter pane)
- All buttons have tooltips explaining their function
- Dropdowns show current selection

**Right-Click Context Menu (in viewer):**
- Screenshot
- Reset Camera
- (Can expand later with camera presets, material selection, etc.)

### State Persistence Requirements

**What to Remember Between Sessions:**

1. **Window Geometry**
   - Window size (width, height)
   - Window position on screen
   - Maximized state (true/false)

2. **Splitter Position**
   - Divider position (left panel width vs. right panel width)

3. **Viewer Visibility**
   - Is viewer panel shown or hidden? (boolean)

4. **Update Mode**
   - Real-time enabled? (boolean, default: false)

5. **Viewer Settings** (optional for Phase 4A, can add later)
   - Last selected material
   - Last selected lighting preset
   - Last camera view

**Storage Method:**
- Use `config/user_preferences.json` file
- Create if doesn't exist, load on startup
- Save on application exit (QApplication aboutToQuit signal)
- Also save on specific events (viewer toggled, mode changed)

**Example `user_preferences.json`:**
```json
{
  "window": {
    "width": 1400,
    "height": 800,
    "x": 100,
    "y": 100,
    "maximized": false
  },
  "splitter": {
    "ui_panel_width": 600,
    "viewer_panel_width": 800
  },
  "viewer": {
    "visible": true,
    "realtime_updates": false,
    "material": "Brushed Aluminum",
    "lighting": "Studio"
  }
}
```

### Help → Preferences Dialog Requirements

**Current State:**
- Preferences dialog exists but is small
- Contains basic settings (likely light/dark mode toggle)

**Required Changes:**
- **Make dialog MUCH larger** (user will populate more settings later)
- **Add new section**: "3D Viewer Settings"
  - Checkbox: "Enable real-time viewer updates"
  - Checkbox: "Show viewer panel on startup"
  - (Leave room for more settings later)
- **Keep existing settings** (light/dark mode, etc.)
- **Apply button**: Save changes to `user_preferences.json`
- **Cancel button**: Discard changes
- **OK button**: Apply and close

**Preferences Dialog Layout (Conceptual):**
```
┌─────────────────────────────────────────────────┐
│ Preferences                           [X]       │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌─ Appearance ──────────────────────────────┐ │
│  │ ☑ Use dark mode                           │ │
│  │ Background color: [        ] (color picker│ │
│  └───────────────────────────────────────────┘ │
│                                                 │
│  ┌─ 3D Viewer Settings ──────────────────────┐ │
│  │ ☐ Enable real-time viewer updates        │ │
│  │ ☑ Show viewer panel on startup           │ │
│  │ (More settings to be added later)         │ │
│  └───────────────────────────────────────────┘ │
│                                                 │
│  ┌─ Other Settings ──────────────────────────┐ │
│  │ (Future settings go here)                 │ │
│  └───────────────────────────────────────────┘ │
│                                                 │
│                  [Apply] [Cancel] [OK]          │
└─────────────────────────────────────────────────┘
```

### Bottom Bar Requirements

**Current Bottom Bar (to be modified):**
- Likely contains status messages or basic controls

**New Bottom Bar Layout:**
```
┌────────────────────────────────────────────────────────────────┐
│ [🔄 Update]  [👁 Viewer: ON]  [⚙ Real-time: OFF]   Status: OK │
└────────────────────────────────────────────────────────────────┘
     ▲              ▲                  ▲                    ▲
  Update        Toggle            Toggle           Status messages
  button       viewer            real-time
             visibility           updates
```

**Component Specifications:**

1. **Update Button (`🔄 Update`)**
   - QPushButton with icon and text
   - Tooltip: "Generate 3D preview with current parameters"
   - Triggers full stair generation and viewer update
   - Disabled when real-time mode is ON (grayed out)
   - Enabled when real-time mode is OFF

2. **Viewer Visibility Toggle (`👁 Viewer: ON/OFF`)**
   - QPushButton acting as toggle button (checkable)
   - Shows current state: "Viewer: ON" or "Viewer: OFF"
   - Tooltip: "Show/hide 3D viewer panel"
   - When clicked:
     - Toggles viewer panel visibility in QSplitter
     - Updates button text
     - Saves state to preferences

3. **Real-time Toggle (`⚙ Real-time: ON/OFF`)**
   - QPushButton acting as toggle button (checkable)
   - Shows current state: "Real-time: ON" or "Real-time: OFF"
   - Tooltip: "Enable/disable automatic viewer updates"
   - When clicked:
     - Toggles real-time update mode
     - Enables/disables Update button accordingly
     - Saves state to preferences
     - Updates Help → Preferences checkbox

4. **Status Messages (right-aligned)**
   - QLabel showing current application status
   - Examples: "Ready", "Generating preview...", "Preview updated", "Error: ..."
   - Changes during viewer generation to show progress

### Reset All Defaults Requirements

**Existing Functionality:**
- "Reset All Defaults" button exists (likely in UI or menu)
- Resets all input parameters to default values

**Required Additions:**
- When "Reset All Defaults" is clicked:
  - Clear the 3D viewer (show empty/gray screen or instructional text)
  - Reset viewer to default camera view (isometric)
  - Reset material to default (Brushed Aluminum)
  - Reset lighting to default (Studio)
  - Do NOT reset user preferences (viewer visibility, real-time mode, window size)
  - Only reset the design parameters and the rendered model

### File Menu Requirements

**Current File Menu (assumed):**
- New
- Open
- Save
- Save As
- Exit

**Required Additions:**
- **Export submenu** (new)
  - Export Screenshot... (PNG/JPEG)
  - Export 3D Model... (STL)
  - Export 3D Model... (OBJ)
  - Export 3D Model... (PLY)

**Export Screenshot Dialog:**
- File save dialog
- Default filename: `spiral_stair_preview_YYYYMMDD_HHMMSS.png`
- File type filter: "PNG Images (*.png);;JPEG Images (*.jpg *.jpeg)"
- Save current viewer rendering to image file

**Export 3D Model Dialog:**
- File save dialog
- Default filename: `spiral_stair_model_YYYYMMDD_HHMMSS.[stl|obj|ply]`
- File type filter depends on export function:
  - STL: "STL Files (*.stl)"
  - OBJ: "OBJ Files (*.obj)"
  - PLY: "PLY Files (*.ply)"
- Export current CadQuery Assembly to 3D model file

---

## Architecture Overview

### Component Hierarchy

```
MainWindow (QMainWindow)
├── MenuBar
│   ├── File Menu
│   │   ├── New, Open, Save, Save As
│   │   ├── Export (submenu)
│   │   │   ├── Export Screenshot...
│   │   │   ├── Export 3D Model (STL)...
│   │   │   ├── Export 3D Model (OBJ)...
│   │   │   └── Export 3D Model (PLY)...
│   │   └── Exit
│   ├── Edit Menu (existing)
│   ├── View Menu (existing or new)
│   └── Help Menu
│       ├── Preferences (ENLARGED)
│       └── (other help items)
│
├── CentralWidget (QWidget)
│   └── MainLayout (QVBoxLayout)
│       ├── QSplitter (Horizontal)
│       │   ├── LeftPanel (QWidget) - EXISTING UI
│       │   │   └── (all current tabs, inputs, IBC compliance box)
│       │   │
│       │   └── RightPanel (QWidget) - NEW VIEWER AREA
│       │       └── ViewerLayout (QVBoxLayout)
│       │           ├── ViewerControlsPanel (QWidget) - NEW
│       │           │   └── (camera buttons, material dropdown, lighting dropdown, etc.)
│       │           └── PyVistaWidget (QtInteractor from pyvistaqt) - NEW
│       │               └── (3D rendering area)
│       │
│       └── BottomBar (QWidget) - MODIFIED
│           └── (Update button, Viewer toggle, Real-time toggle, Status label)
│
└── PreferencesDialog (QDialog) - MODIFIED
    └── (Enlarged with new 3D Viewer Settings section)
```

### Data Flow

**Manual Update Mode Flow:**
```
User changes input parameter
  → Config updated
  → UI reflects change
  → User clicks "Update" button
    → Trigger generate_preview()
      → Read current config
      → Call CadQuery modules to generate geometry
      → Convert CadQuery Assembly to PyVista meshes
      → Update PyVista viewer
      → Show "Preview updated" status message
```

**Real-time Update Mode Flow:**
```
User changes input parameter
  → Config updated
  → UI reflects change
  → Config change signal emitted
    → Auto-trigger generate_preview() (if real-time enabled)
      → Read current config
      → Call CadQuery modules to generate geometry
      → Convert CadQuery Assembly to PyVista meshes
      → Update PyVista viewer
      → Show "Preview updated" status message
```

**Viewer Visibility Toggle Flow:**
```
User clicks "Viewer: ON" button (to turn OFF)
  → Button state changes to "Viewer: OFF"
  → QSplitter hides right panel
  → Window can shrink to UI panel minimum size
  → Save viewer visibility state to preferences

User clicks "Viewer: OFF" button (to turn ON)
  → Button state changes to "Viewer: ON"
  → QSplitter shows right panel
  → Window expands to include viewer
  → Restore last splitter position
  → Save viewer visibility state to preferences
```

**Preference Persistence Flow:**
```
Application Startup:
  → Load config/user_preferences.json
  → Apply window geometry (size, position, maximized state)
  → Apply splitter position
  → Apply viewer visibility
  → Apply real-time mode setting
  → Apply viewer settings (material, lighting)

Application Exit (or specific events):
  → Collect current state (window geometry, splitter position, settings)
  → Save to config/user_preferences.json
  → Write file to disk
```

### Key Classes and Responsibilities

**Existing Classes (to be modified):**

1. **`MainWindow` (core/UI/main_ui.py or similar)**
   - **Current**: Manages entire application window, menu bar, current UI layout
   - **Modifications**:
     - Change central widget layout from current structure to QSplitter
     - Add right panel with viewer
     - Add bottom bar with new controls
     - Implement viewer toggle logic
     - Implement real-time update logic
     - Load/save user preferences

2. **`PreferencesDialog` (core/UI/preferences_dialog.py or similar)**
   - **Current**: Small dialog with basic preferences
   - **Modifications**:
     - Enlarge dialog significantly
     - Add "3D Viewer Settings" section
     - Add checkboxes for real-time updates, viewer visibility on startup
     - Connect checkboxes to MainWindow settings

**New Classes (to be created):**

1. **`ViewerControlsPanel` (core/UI/viewer_controls_panel.py)**
   - **Purpose**: Widget containing all viewer controls (camera, material, lighting, screenshot)
   - **Responsibilities**:
     - Create camera preset buttons (Top, Front, Side, Iso, Reset)
     - Create material selection dropdown
     - Create lighting selection dropdown
     - Create screenshot button
     - Emit signals when user interacts with controls
     - Apply tooltips to all controls

2. **`PyVistaViewerWidget` (core/UI/pyvista_viewer_widget.py)**
   - **Purpose**: Wrapper around pyvistaqt QtInteractor for easy integration
   - **Responsibilities**:
     - Initialize PyVista plotter
     - Set up default camera, lighting, background
     - Provide methods to update rendered geometry
     - Provide methods to change camera view
     - Provide methods to change material/lighting
     - Provide screenshot export method
     - Handle right-click context menu

3. **`UserPreferencesManager` (core/user_preferences_manager.py)**
   - **Purpose**: Handle loading/saving user preferences to JSON file
   - **Responsibilities**:
     - Load preferences from `config/user_preferences.json`
     - Save preferences to `config/user_preferences.json`
     - Provide default values if file doesn't exist
     - Validate preferences data
     - Provide getter/setter methods for specific preferences

4. **`ViewerOrchestrator` (core/viewer_orchestrator.py)**
   - **Purpose**: Coordinate CadQuery geometry generation and PyVista rendering
   - **Responsibilities**:
     - Read current configuration
     - Call all 9 CadQuery modules to generate geometry
     - Assemble CadQuery parts into single Assembly
     - Convert CadQuery Assembly to PyVista meshes (using existing converter)
     - Apply materials and lighting to meshes
     - Return PyVista actors ready for display
     - Handle errors during generation

---

## Implementation Phases

### Phase 4A: Core Integration (Priority 1)

**Goal**: Get viewer showing in UI with manual update mode

**Tasks**:
1. Create `UserPreferencesManager` class
2. Create `PyVistaViewerWidget` class
3. Create `ViewerControlsPanel` class
4. Create `ViewerOrchestrator` class
5. Modify `MainWindow` to add QSplitter layout
6. Add bottom bar controls (Update button, Viewer toggle, Real-time toggle)
7. Implement manual update mode (Update button triggers viewer refresh)
8. Implement viewer visibility toggle
9. Test basic functionality

**Success Criteria**:
- ✅ UI opens with viewer panel on right
- ✅ User can click Update button to generate preview
- ✅ User can toggle viewer on/off
- ✅ Window can be resized
- ✅ UI panel maintains minimum size

### Phase 4B: Real-time Updates (Priority 2)

**Goal**: Enable automatic viewer updates when parameters change

**Tasks**:
1. Implement real-time mode toggle in bottom bar
2. Connect config change signals to auto-update trigger
3. Debounce rapid parameter changes (wait for user to stop typing)
4. Add progress indicator during generation
5. Test real-time mode performance

**Success Criteria**:
- ✅ Real-time toggle works
- ✅ Viewer updates automatically when parameters change
- ✅ No excessive lag or UI freezing
- ✅ Update button is disabled when real-time is ON

### Phase 4C: State Persistence (Priority 3)

**Goal**: Remember user preferences between sessions

**Tasks**:
1. Implement preference saving on exit
2. Implement preference loading on startup
3. Save window geometry and splitter position
4. Save viewer visibility and real-time mode
5. Test preference persistence across multiple sessions

**Success Criteria**:
- ✅ Window opens at last size/position
- ✅ Viewer visibility matches last session
- ✅ Real-time mode matches last session
- ✅ Splitter position matches last session

### Phase 4D: Preferences Dialog (Priority 4)

**Goal**: Enlarge preferences dialog and add viewer settings

**Tasks**:
1. Enlarge PreferencesDialog widget
2. Add "3D Viewer Settings" section
3. Add real-time updates checkbox
4. Add show viewer on startup checkbox
5. Connect preferences to MainWindow settings
6. Test synchronization between dialog and bottom bar toggles

**Success Criteria**:
- ✅ Preferences dialog is much larger
- ✅ New settings appear in dialog
- ✅ Changing preference in dialog updates main window
- ✅ Changing toggle in main window updates preference

### Phase 4E: Export Functions (Priority 5)

**Goal**: Enable screenshot and 3D model export

**Tasks**:
1. Add Export submenu to File menu
2. Implement screenshot export (PNG/JPEG)
3. Implement 3D model export (STL/OBJ/PLY)
4. Add export functions to right-click context menu
5. Test all export formats

**Success Criteria**:
- ✅ User can export screenshot via File → Export
- ✅ User can export 3D models in all formats
- ✅ Files are saved with sensible default names
- ✅ Exported files can be opened in external viewers

### Phase 4F: Polish & Testing (Priority 6)

**Goal**: Refinement and comprehensive testing

**Tasks**:
1. Add tooltips to all new controls
2. Test with various window sizes and screen resolutions
3. Test with dual monitors
4. Test Reset All Defaults functionality
5. Add error handling for viewer generation failures
6. Create user documentation
7. Update Launch_Visualizer.bat if needed

**Success Criteria**:
- ✅ All tooltips present and accurate
- ✅ No UI glitches on resize
- ✅ Works on dual monitor setups
- ✅ Reset All Defaults clears viewer
- ✅ Errors are handled gracefully

---

## Detailed File Modifications

### Files to Modify

#### 1. `core/UI/main_ui.py` (or equivalent main window file)

**Current State**: Contains main application window with existing UI layout

**Required Changes**:

**Import Additions**:
```python
from PySide6.QtWidgets import QSplitter
from PySide6.QtCore import Qt, Signal
from core.UI.viewer_controls_panel import ViewerControlsPanel
from core.UI.pyvista_viewer_widget import PyVistaViewerWidget
from core.user_preferences_manager import UserPreferencesManager
from core.viewer_orchestrator import ViewerOrchestrator
```

**New Instance Variables** (add to `__init__`):
```python
self.preferences_manager = UserPreferencesManager()
self.viewer_orchestrator = ViewerOrchestrator()
self.realtime_enabled = False
self.viewer_visible = True
self.update_button = None
self.viewer_toggle_button = None
self.realtime_toggle_button = None
self.status_label = None
self.main_splitter = None
self.viewer_widget = None
self.viewer_controls = None
```

**Method to Add: `setup_ui()`** (modify existing method)

Replace current central widget layout with QSplitter layout:

```python
def setup_ui(self):
    """Set up the main UI layout with QSplitter."""

    # Create central widget and main layout
    central_widget = QWidget()
    main_layout = QVBoxLayout(central_widget)
    main_layout.setContentsMargins(0, 0, 0, 0)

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

    # PyVista viewer widget
    self.viewer_widget = PyVistaViewerWidget()
    right_layout.addWidget(self.viewer_widget)

    self.main_splitter.addWidget(right_panel)

    # Set splitter sizes (60/40 ratio initially)
    # Example: if window is 1400px wide, left=560px, right=840px
    self.main_splitter.setSizes([560, 840])

    # Set minimum sizes
    left_panel.setMinimumWidth(560)  # Current static UI width
    right_panel.setMinimumWidth(400)  # Minimum viewer width

    # Add splitter to main layout
    main_layout.addWidget(self.main_splitter)

    # BOTTOM BAR: Update button, toggles, status
    bottom_bar = self.create_bottom_bar()
    main_layout.addWidget(bottom_bar)

    # Set central widget
    self.setCentralWidget(central_widget)

    # Connect signals
    self.connect_viewer_signals()

    # Load user preferences and apply
    self.load_preferences()
```

**Method to Add: `create_bottom_bar()`**

```python
def create_bottom_bar(self) -> QWidget:
    """Create the bottom bar with Update button, toggles, and status."""

    bottom_bar = QWidget()
    bottom_layout = QHBoxLayout(bottom_bar)
    bottom_layout.setContentsMargins(5, 5, 5, 5)

    # Update button (triggers manual preview generation)
    self.update_button = QPushButton("🔄 Update")
    self.update_button.setToolTip("Generate 3D preview with current parameters")
    self.update_button.clicked.connect(self.on_update_button_clicked)
    bottom_layout.addWidget(self.update_button)

    # Viewer visibility toggle
    self.viewer_toggle_button = QPushButton("👁 Viewer: ON")
    self.viewer_toggle_button.setCheckable(True)
    self.viewer_toggle_button.setChecked(True)
    self.viewer_toggle_button.setToolTip("Show/hide 3D viewer panel")
    self.viewer_toggle_button.clicked.connect(self.on_viewer_toggle_clicked)
    bottom_layout.addWidget(self.viewer_toggle_button)

    # Real-time update toggle
    self.realtime_toggle_button = QPushButton("⚙ Real-time: OFF")
    self.realtime_toggle_button.setCheckable(True)
    self.realtime_toggle_button.setChecked(False)
    self.realtime_toggle_button.setToolTip("Enable/disable automatic viewer updates")
    self.realtime_toggle_button.clicked.connect(self.on_realtime_toggle_clicked)
    bottom_layout.addWidget(self.realtime_toggle_button)

    # Spacer to push status label to the right
    bottom_layout.addStretch()

    # Status label
    self.status_label = QLabel("Ready")
    bottom_layout.addWidget(self.status_label)

    return bottom_bar
```

**Method to Add: `connect_viewer_signals()`**

```python
def connect_viewer_signals(self):
    """Connect signals from viewer controls and config changes."""

    # Viewer controls signals
    self.viewer_controls.camera_changed.connect(self.on_camera_changed)
    self.viewer_controls.material_changed.connect(self.on_material_changed)
    self.viewer_controls.lighting_changed.connect(self.on_lighting_changed)
    self.viewer_controls.screenshot_requested.connect(self.on_screenshot_requested)
    self.viewer_controls.reset_camera_requested.connect(self.on_reset_camera_requested)

    # Config change signal (if real-time mode enabled)
    # Assuming you have a config manager that emits a signal when config changes
    # self.config_manager.config_changed.connect(self.on_config_changed)
```

**Method to Add: `on_update_button_clicked()`**

```python
def on_update_button_clicked(self):
    """Handle Update button click - generate and display preview."""

    try:
        # Update status
        self.status_label.setText("Generating preview...")
        QApplication.processEvents()  # Force UI update

        # Generate geometry using orchestrator
        pyvista_actors = self.viewer_orchestrator.generate_preview(self.current_config)

        # Update viewer
        self.viewer_widget.update_geometry(pyvista_actors)

        # Update status
        self.status_label.setText("Preview updated")

    except Exception as e:
        self.status_label.setText(f"Error: {str(e)}")
        # Show error dialog
        QMessageBox.critical(self, "Preview Generation Error",
                           f"Failed to generate preview:\n{str(e)}")
```

**Method to Add: `on_viewer_toggle_clicked()`**

```python
def on_viewer_toggle_clicked(self, checked: bool):
    """Handle viewer visibility toggle."""

    self.viewer_visible = checked

    if checked:
        # Show viewer
        self.viewer_toggle_button.setText("👁 Viewer: ON")
        self.main_splitter.widget(1).setVisible(True)
        # Restore last splitter position
        self.restore_splitter_position()
    else:
        # Hide viewer
        self.viewer_toggle_button.setText("👁 Viewer: OFF")
        self.main_splitter.widget(1).setVisible(False)

    # Save preference
    self.preferences_manager.set_preference("viewer.visible", checked)
    self.preferences_manager.save_preferences()
```

**Method to Add: `on_realtime_toggle_clicked()`**

```python
def on_realtime_toggle_clicked(self, checked: bool):
    """Handle real-time update mode toggle."""

    self.realtime_enabled = checked

    if checked:
        # Enable real-time mode
        self.realtime_toggle_button.setText("⚙ Real-time: ON")
        self.update_button.setEnabled(False)  # Disable manual update button
        # Connect config change signal to auto-update
        self.config_manager.config_changed.connect(self.on_config_changed_realtime)
    else:
        # Disable real-time mode
        self.realtime_toggle_button.setText("⚙ Real-time: OFF")
        self.update_button.setEnabled(True)  # Enable manual update button
        # Disconnect config change signal
        try:
            self.config_manager.config_changed.disconnect(self.on_config_changed_realtime)
        except:
            pass

    # Save preference
    self.preferences_manager.set_preference("viewer.realtime_updates", checked)
    self.preferences_manager.save_preferences()

    # Update preferences dialog if open
    # (Signal to preferences dialog to update checkbox)
```

**Method to Add: `on_config_changed_realtime()`**

```python
def on_config_changed_realtime(self):
    """Handle config changes in real-time mode - auto-update viewer."""

    if self.realtime_enabled:
        # Use a QTimer to debounce rapid changes (wait 500ms after last change)
        if hasattr(self, '_realtime_timer'):
            self._realtime_timer.stop()
        else:
            self._realtime_timer = QTimer()
            self._realtime_timer.setSingleShot(True)
            self._realtime_timer.timeout.connect(self.on_update_button_clicked)

        self._realtime_timer.start(500)  # 500ms debounce
```

**Method to Add: `load_preferences()`**

```python
def load_preferences(self):
    """Load user preferences and apply to UI."""

    prefs = self.preferences_manager.load_preferences()

    # Window geometry
    if "window" in prefs:
        w = prefs["window"]
        if "width" in w and "height" in w:
            self.resize(w["width"], w["height"])
        if "x" in w and "y" in w:
            self.move(w["x"], w["y"])
        if w.get("maximized", False):
            self.showMaximized()

    # Splitter position
    if "splitter" in prefs:
        s = prefs["splitter"]
        if "ui_panel_width" in s and "viewer_panel_width" in s:
            self.main_splitter.setSizes([s["ui_panel_width"], s["viewer_panel_width"]])

    # Viewer visibility
    if "viewer" in prefs:
        v = prefs["viewer"]
        visible = v.get("visible", True)
        self.viewer_visible = visible
        self.viewer_toggle_button.setChecked(visible)
        self.main_splitter.widget(1).setVisible(visible)
        if visible:
            self.viewer_toggle_button.setText("👁 Viewer: ON")
        else:
            self.viewer_toggle_button.setText("👁 Viewer: OFF")

        # Real-time mode
        realtime = v.get("realtime_updates", False)
        self.realtime_enabled = realtime
        self.realtime_toggle_button.setChecked(realtime)
        if realtime:
            self.realtime_toggle_button.setText("⚙ Real-time: ON")
            self.update_button.setEnabled(False)
        else:
            self.realtime_toggle_button.setText("⚙ Real-time: OFF")
            self.update_button.setEnabled(True)
```

**Method to Add: `save_preferences()`**

```python
def save_preferences(self):
    """Save current UI state to preferences."""

    # Window geometry
    self.preferences_manager.set_preference("window.width", self.width())
    self.preferences_manager.set_preference("window.height", self.height())
    self.preferences_manager.set_preference("window.x", self.x())
    self.preferences_manager.set_preference("window.y", self.y())
    self.preferences_manager.set_preference("window.maximized", self.isMaximized())

    # Splitter position
    sizes = self.main_splitter.sizes()
    if len(sizes) == 2:
        self.preferences_manager.set_preference("splitter.ui_panel_width", sizes[0])
        self.preferences_manager.set_preference("splitter.viewer_panel_width", sizes[1])

    # Viewer settings
    self.preferences_manager.set_preference("viewer.visible", self.viewer_visible)
    self.preferences_manager.set_preference("viewer.realtime_updates", self.realtime_enabled)

    # Write to file
    self.preferences_manager.save_preferences()
```

**Method to Override: `closeEvent()`**

```python
def closeEvent(self, event):
    """Handle application close - save preferences."""

    self.save_preferences()
    event.accept()
```

**Method to Add: `on_reset_all_defaults()`** (modify existing method)

```python
def on_reset_all_defaults(self):
    """Reset all parameters to defaults and clear viewer."""

    # Reset config to defaults (existing code)
    self.reset_config_to_defaults()

    # Clear viewer
    self.viewer_widget.clear()

    # Reset viewer settings to defaults
    self.viewer_controls.reset_to_defaults()

    # Update status
    self.status_label.setText("Reset to defaults")
```

---

#### 2. `core/UI/preferences_dialog.py` (or equivalent)

**Current State**: Small dialog with basic preferences

**Required Changes**:

**Import Additions**:
```python
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
                               QCheckBox, QPushButton, QLabel)
from PySide6.QtCore import Signal
```

**New Signals**:
```python
class PreferencesDialog(QDialog):
    # Signal emitted when preferences are applied
    preferences_applied = Signal(dict)
```

**Method to Modify: `__init__()`**

```python
def __init__(self, parent=None):
    super().__init__(parent)

    self.setWindowTitle("Preferences")
    self.setMinimumSize(600, 500)  # MUCH larger than before

    self.setup_ui()

    # Load current preferences
    self.load_current_preferences()
```

**Method to Add: `setup_ui()`**

```python
def setup_ui(self):
    """Set up the preferences dialog UI."""

    main_layout = QVBoxLayout(self)

    # APPEARANCE SECTION (existing)
    appearance_group = QGroupBox("Appearance")
    appearance_layout = QVBoxLayout()

    self.dark_mode_checkbox = QCheckBox("Use dark mode")
    appearance_layout.addWidget(self.dark_mode_checkbox)

    # Add more appearance settings here as needed

    appearance_group.setLayout(appearance_layout)
    main_layout.addWidget(appearance_group)

    # 3D VIEWER SETTINGS SECTION (new)
    viewer_group = QGroupBox("3D Viewer Settings")
    viewer_layout = QVBoxLayout()

    self.realtime_checkbox = QCheckBox("Enable real-time viewer updates")
    self.realtime_checkbox.setToolTip("Automatically update viewer when parameters change")
    viewer_layout.addWidget(self.realtime_checkbox)

    self.show_viewer_checkbox = QCheckBox("Show viewer panel on startup")
    self.show_viewer_checkbox.setToolTip("Display 3D viewer when application opens")
    viewer_layout.addWidget(self.show_viewer_checkbox)

    # Placeholder for future settings
    future_label = QLabel("(More settings to be added later)")
    future_label.setStyleSheet("color: gray; font-style: italic;")
    viewer_layout.addWidget(future_label)

    viewer_group.setLayout(viewer_layout)
    main_layout.addWidget(viewer_group)

    # OTHER SETTINGS SECTION (placeholder)
    other_group = QGroupBox("Other Settings")
    other_layout = QVBoxLayout()

    future_label2 = QLabel("(Future settings go here)")
    future_label2.setStyleSheet("color: gray; font-style: italic;")
    other_layout.addWidget(future_label2)

    other_group.setLayout(other_layout)
    main_layout.addWidget(other_group)

    # Spacer to push buttons to bottom
    main_layout.addStretch()

    # BUTTONS (Apply, Cancel, OK)
    button_layout = QHBoxLayout()
    button_layout.addStretch()

    apply_button = QPushButton("Apply")
    apply_button.clicked.connect(self.on_apply_clicked)
    button_layout.addWidget(apply_button)

    cancel_button = QPushButton("Cancel")
    cancel_button.clicked.connect(self.reject)
    button_layout.addWidget(cancel_button)

    ok_button = QPushButton("OK")
    ok_button.clicked.connect(self.on_ok_clicked)
    button_layout.addWidget(ok_button)

    main_layout.addLayout(button_layout)
```

**Method to Add: `load_current_preferences()`**

```python
def load_current_preferences(self):
    """Load current preferences from parent window."""

    # Get preferences from parent MainWindow
    if self.parent() and hasattr(self.parent(), 'preferences_manager'):
        prefs = self.parent().preferences_manager.get_all_preferences()

        # Apply to checkboxes
        if "viewer" in prefs:
            v = prefs["viewer"]
            self.realtime_checkbox.setChecked(v.get("realtime_updates", False))
            self.show_viewer_checkbox.setChecked(v.get("visible", True))

        # Dark mode (existing)
        if "appearance" in prefs:
            a = prefs["appearance"]
            self.dark_mode_checkbox.setChecked(a.get("dark_mode", False))
```

**Method to Add: `on_apply_clicked()`**

```python
def on_apply_clicked(self):
    """Apply preferences without closing dialog."""

    # Collect preferences
    preferences = {
        "viewer": {
            "realtime_updates": self.realtime_checkbox.isChecked(),
            "visible": self.show_viewer_checkbox.isChecked()
        },
        "appearance": {
            "dark_mode": self.dark_mode_checkbox.isChecked()
        }
    }

    # Emit signal to parent
    self.preferences_applied.emit(preferences)

    # Update parent directly if possible
    if self.parent() and hasattr(self.parent(), 'apply_preferences_from_dialog'):
        self.parent().apply_preferences_from_dialog(preferences)
```

**Method to Add: `on_ok_clicked()`**

```python
def on_ok_clicked(self):
    """Apply preferences and close dialog."""

    self.on_apply_clicked()
    self.accept()
```

---

#### 3. `core/config_manager.py` (minor addition)

**Required Changes**:

Add a signal for config changes (if not already present):

```python
from PySide6.QtCore import QObject, Signal

class ConfigManager(QObject):
    # Signal emitted when configuration changes
    config_changed = Signal()

    def __init__(self):
        super().__init__()
        # ... existing initialization ...

    def update_config(self, key, value):
        """Update a configuration value and emit change signal."""
        # ... existing update logic ...

        # Emit signal
        self.config_changed.emit()
```

---

### Files to Create

#### 1. `core/user_preferences_manager.py`

**Purpose**: Manage user preferences (window size, viewer settings, etc.)

**Full Implementation**:

```python
"""
User Preferences Manager
Handles loading, saving, and managing user preferences for the VISUALIZER application.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional
from PySide6.QtCore import QObject, Signal


class UserPreferencesManager(QObject):
    """
    Manages user preferences for the application.

    Preferences are stored in config/user_preferences.json and include:
    - Window geometry (size, position, maximized state)
    - Splitter positions
    - Viewer visibility and settings
    - Update mode (real-time vs manual)
    """

    # Signal emitted when preferences are loaded or saved
    preferences_changed = Signal(dict)

    def __init__(self, preferences_file: Optional[str] = None):
        """
        Initialize the preferences manager.

        Args:
            preferences_file: Path to preferences JSON file.
                            If None, uses default 'config/user_preferences.json'
        """
        super().__init__()

        if preferences_file is None:
            # Default to config/user_preferences.json
            base_dir = Path(__file__).resolve().parent.parent  # Go up to project root
            self.preferences_file = base_dir / "config" / "user_preferences.json"
        else:
            self.preferences_file = Path(preferences_file)

        # Ensure config directory exists
        self.preferences_file.parent.mkdir(parents=True, exist_ok=True)

        # Internal preferences storage
        self._preferences = self._get_default_preferences()

        # Load existing preferences if file exists
        if self.preferences_file.exists():
            self.load_preferences()

    def _get_default_preferences(self) -> Dict[str, Any]:
        """
        Get default preferences.

        Returns:
            Dictionary of default preferences
        """
        return {
            "window": {
                "width": 1400,
                "height": 800,
                "x": 100,
                "y": 100,
                "maximized": False
            },
            "splitter": {
                "ui_panel_width": 560,
                "viewer_panel_width": 840
            },
            "viewer": {
                "visible": True,
                "realtime_updates": False,
                "material": "Brushed Aluminum",
                "lighting": "Studio",
                "camera_view": "Isometric"
            },
            "appearance": {
                "dark_mode": False
            }
        }

    def load_preferences(self) -> Dict[str, Any]:
        """
        Load preferences from JSON file.

        Returns:
            Dictionary of loaded preferences
        """
        try:
            with open(self.preferences_file, 'r') as f:
                loaded = json.load(f)

            # Merge with defaults (in case new preferences were added)
            self._preferences = self._merge_preferences(self._get_default_preferences(), loaded)

            self.preferences_changed.emit(self._preferences)
            return self._preferences

        except (FileNotFoundError, json.JSONDecodeError) as e:
            # File doesn't exist or is corrupted, use defaults
            print(f"Could not load preferences: {e}. Using defaults.")
            self._preferences = self._get_default_preferences()
            return self._preferences

    def save_preferences(self) -> bool:
        """
        Save current preferences to JSON file.

        Returns:
            True if save successful, False otherwise
        """
        try:
            with open(self.preferences_file, 'w') as f:
                json.dump(self._preferences, f, indent=2)

            self.preferences_changed.emit(self._preferences)
            return True

        except Exception as e:
            print(f"Error saving preferences: {e}")
            return False

    def get_preference(self, key: str, default: Any = None) -> Any:
        """
        Get a preference value using dot notation.

        Args:
            key: Dot-separated key (e.g., "window.width" or "viewer.visible")
            default: Default value if key not found

        Returns:
            Preference value or default
        """
        keys = key.split('.')
        value = self._preferences

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set_preference(self, key: str, value: Any) -> None:
        """
        Set a preference value using dot notation.

        Args:
            key: Dot-separated key (e.g., "window.width" or "viewer.visible")
            value: Value to set
        """
        keys = key.split('.')
        target = self._preferences

        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]

        # Set the final key
        target[keys[-1]] = value

    def get_all_preferences(self) -> Dict[str, Any]:
        """
        Get all preferences.

        Returns:
            Dictionary of all preferences
        """
        return self._preferences.copy()

    def reset_to_defaults(self) -> None:
        """Reset all preferences to defaults."""
        self._preferences = self._get_default_preferences()
        self.save_preferences()

    def _merge_preferences(self, defaults: Dict, loaded: Dict) -> Dict:
        """
        Merge loaded preferences with defaults.

        This ensures that new preferences added in updates are included
        even if the user's saved preferences don't have them yet.

        Args:
            defaults: Default preferences dictionary
            loaded: Loaded preferences dictionary

        Returns:
            Merged preferences dictionary
        """
        merged = defaults.copy()

        for key, value in loaded.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                # Recursively merge nested dictionaries
                merged[key] = self._merge_preferences(merged[key], value)
            else:
                # Overwrite with loaded value
                merged[key] = value

        return merged
```

---

#### 2. `core/UI/pyvista_viewer_widget.py`

**Purpose**: Wrapper around pyvistaqt QtInteractor for easy integration

**Full Implementation**:

```python
"""
PyVista Viewer Widget
Wrapper around pyvistaqt QtInteractor for 3D visualization in Qt applications.
"""

from typing import List, Optional
import pyvista as pv
from pyvistaqt import QtInteractor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMenu
from PySide6.QtCore import Signal, Qt


class PyVistaViewerWidget(QWidget):
    """
    Qt widget containing a PyVista 3D viewer.

    Provides methods to update geometry, change camera views, apply materials,
    and export screenshots/models.
    """

    # Signals
    screenshot_saved = Signal(str)  # Emits filepath when screenshot saved
    export_completed = Signal(str)  # Emits filepath when export completed

    def __init__(self, parent=None):
        """Initialize the PyVista viewer widget."""
        super().__init__(parent)

        # Create layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create PyVista plotter (QtInteractor from pyvistaqt)
        self.plotter = QtInteractor(self)
        layout.addWidget(self.plotter.interactor)

        # Configure plotter
        self.plotter.set_background("lightgray")
        self.plotter.enable_anti_aliasing()

        # Set default camera view (isometric)
        self.set_camera_view("isometric")

        # Add default lighting
        self.set_lighting_preset("studio")

        # Store current actors for updates
        self.current_actors = []

        # Setup right-click context menu
        self.setup_context_menu()

        # Show instructional text initially
        self.show_initial_message()

    def show_initial_message(self):
        """Display instructional text before first geometry is loaded."""
        text = "Click 'Update' to generate 3D preview"
        self.plotter.add_text(text, position='upper_edge', font_size=14, color='black')

    def clear(self):
        """Clear all geometry from the viewer."""
        self.plotter.clear()
        self.current_actors = []
        self.show_initial_message()

    def update_geometry(self, actors: List[pv.Actor]):
        """
        Update the viewer with new geometry.

        Args:
            actors: List of PyVista actors to display
        """
        # Clear existing geometry
        self.plotter.clear()

        # Add new actors
        for actor in actors:
            self.plotter.add_mesh(actor)

        # Reset camera to show all geometry
        self.plotter.reset_camera()

        # Store actors
        self.current_actors = actors

        # Render
        self.plotter.render()

    def set_camera_view(self, view: str):
        """
        Set camera to a preset view.

        Args:
            view: Camera view name ("top", "front", "side", "isometric")
        """
        view = view.lower()

        if view == "top":
            self.plotter.view_xy()
        elif view == "front":
            self.plotter.view_xz()
        elif view == "side":
            self.plotter.view_yz()
        elif view == "isometric":
            self.plotter.view_isometric()
        else:
            print(f"Unknown camera view: {view}")

        self.plotter.render()

    def reset_camera(self):
        """Reset camera to default isometric view."""
        self.plotter.reset_camera()
        self.set_camera_view("isometric")

    def set_material(self, material: str):
        """
        Apply material properties to all meshes.

        Args:
            material: Material name ("Brushed Aluminum", "Anodized", "Painted", "Galvanized Steel")
        """
        # Material properties (color, metallic, roughness)
        materials = {
            "Brushed Aluminum": {"color": "silver", "metallic": 0.8, "roughness": 0.3},
            "Anodized": {"color": "lightgray", "metallic": 0.6, "roughness": 0.4},
            "Painted": {"color": "white", "metallic": 0.1, "roughness": 0.6},
            "Galvanized Steel": {"color": "darkgray", "metallic": 0.7, "roughness": 0.5}
        }

        if material not in materials:
            print(f"Unknown material: {material}")
            return

        props = materials[material]

        # Apply to all actors
        for actor in self.plotter.renderer.actors.values():
            actor.prop.color = props["color"]
            actor.prop.metallic = props["metallic"]
            actor.prop.roughness = props["roughness"]

        self.plotter.render()

    def set_lighting_preset(self, preset: str):
        """
        Apply lighting preset.

        Args:
            preset: Lighting preset name ("studio", "outdoor", "presentation")
        """
        preset = preset.lower()

        # Remove existing lights
        self.plotter.remove_all_lights()

        if preset == "studio":
            # Three-point studio lighting
            light1 = pv.Light(position=(10, 10, 10), intensity=0.8)
            light2 = pv.Light(position=(-10, -10, 10), intensity=0.4)
            light3 = pv.Light(position=(0, 10, -10), intensity=0.3)
            self.plotter.add_light(light1)
            self.plotter.add_light(light2)
            self.plotter.add_light(light3)

        elif preset == "outdoor":
            # Outdoor sunlight simulation
            light = pv.Light(position=(10, 10, 20), intensity=1.0)
            self.plotter.add_light(light)

        elif preset == "presentation":
            # Front-facing presentation lighting
            light = pv.Light(position=(0, 0, 10), intensity=1.0)
            self.plotter.add_light(light)

        else:
            print(f"Unknown lighting preset: {preset}")

        self.plotter.render()

    def save_screenshot(self, filepath: str) -> bool:
        """
        Save a screenshot of the current view.

        Args:
            filepath: Output file path (PNG or JPEG)

        Returns:
            True if successful, False otherwise
        """
        try:
            self.plotter.screenshot(filepath)
            self.screenshot_saved.emit(filepath)
            return True
        except Exception as e:
            print(f"Error saving screenshot: {e}")
            return False

    def export_model(self, filepath: str, format: str = "stl") -> bool:
        """
        Export current geometry to 3D model file.

        Args:
            filepath: Output file path
            format: Export format ("stl", "obj", "ply")

        Returns:
            True if successful, False otherwise
        """
        try:
            # NOTE: This is a simplified implementation
            # In production, you'd export the original CadQuery Assembly
            # For now, export the current PyVista meshes

            # Combine all meshes
            combined = pv.MultiBlock()
            for actor in self.current_actors:
                combined.append(actor)

            # Export based on format
            format = format.lower()
            if format == "stl":
                combined.save(filepath)
            elif format == "obj":
                combined.save(filepath)
            elif format == "ply":
                combined.save(filepath)
            else:
                print(f"Unknown export format: {format}")
                return False

            self.export_completed.emit(filepath)
            return True

        except Exception as e:
            print(f"Error exporting model: {e}")
            return False

    def setup_context_menu(self):
        """Setup right-click context menu in viewer."""

        # Override the interactor's context menu
        self.plotter.interactor.setContextMenuPolicy(Qt.CustomContextMenu)
        self.plotter.interactor.customContextMenuRequested.connect(self.show_context_menu)

    def show_context_menu(self, position):
        """
        Show context menu at cursor position.

        Args:
            position: Cursor position
        """
        menu = QMenu(self)

        # Screenshot action
        screenshot_action = menu.addAction("📷 Screenshot")
        screenshot_action.triggered.connect(self.request_screenshot)

        # Reset camera action
        reset_action = menu.addAction("🔄 Reset Camera")
        reset_action.triggered.connect(self.reset_camera)

        menu.addSeparator()

        # Camera view submenu
        camera_menu = menu.addMenu("Camera View")
        camera_menu.addAction("Top").triggered.connect(lambda: self.set_camera_view("top"))
        camera_menu.addAction("Front").triggered.connect(lambda: self.set_camera_view("front"))
        camera_menu.addAction("Side").triggered.connect(lambda: self.set_camera_view("side"))
        camera_menu.addAction("Isometric").triggered.connect(lambda: self.set_camera_view("isometric"))

        # Show menu at cursor
        menu.exec_(self.plotter.interactor.mapToGlobal(position))

    def request_screenshot(self):
        """Request screenshot (will be handled by parent with file dialog)."""
        # Emit signal for parent to handle file dialog
        # For now, save to default location
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"spiral_stair_preview_{timestamp}.png"
        self.save_screenshot(filepath)
```

---

#### 3. `core/UI/viewer_controls_panel.py`

**Purpose**: Widget containing viewer control buttons (camera, material, lighting, screenshot)

**Full Implementation**:

```python
"""
Viewer Controls Panel
Widget containing camera presets, material selection, lighting presets, and export buttons.
"""

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                               QComboBox, QLabel, QGroupBox)
from PySide6.QtCore import Signal


class ViewerControlsPanel(QWidget):
    """
    Control panel for the 3D viewer.

    Contains camera preset buttons, material/lighting selection,
    and screenshot/export buttons.
    """

    # Signals
    camera_changed = Signal(str)  # Emits camera view name
    material_changed = Signal(str)  # Emits material name
    lighting_changed = Signal(str)  # Emits lighting preset name
    screenshot_requested = Signal()
    reset_camera_requested = Signal()

    def __init__(self, parent=None):
        """Initialize the viewer controls panel."""
        super().__init__(parent)

        self.setup_ui()

    def setup_ui(self):
        """Set up the control panel UI."""

        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # CAMERA CONTROLS
        camera_group = QGroupBox("Camera")
        camera_layout = QHBoxLayout()

        self.top_button = QPushButton("Top")
        self.top_button.setToolTip("View from top")
        self.top_button.clicked.connect(lambda: self.camera_changed.emit("top"))
        camera_layout.addWidget(self.top_button)

        self.front_button = QPushButton("Front")
        self.front_button.setToolTip("View from front")
        self.front_button.clicked.connect(lambda: self.camera_changed.emit("front"))
        camera_layout.addWidget(self.front_button)

        self.side_button = QPushButton("Side")
        self.side_button.setToolTip("View from side")
        self.side_button.clicked.connect(lambda: self.camera_changed.emit("side"))
        camera_layout.addWidget(self.side_button)

        self.iso_button = QPushButton("Iso")
        self.iso_button.setToolTip("Isometric view (default)")
        self.iso_button.clicked.connect(lambda: self.camera_changed.emit("isometric"))
        camera_layout.addWidget(self.iso_button)

        camera_group.setLayout(camera_layout)
        main_layout.addWidget(camera_group)

        # MATERIAL SELECTION
        material_group = QGroupBox("Material")
        material_layout = QHBoxLayout()

        self.material_combo = QComboBox()
        self.material_combo.addItems([
            "Brushed Aluminum",
            "Anodized",
            "Painted",
            "Galvanized Steel"
        ])
        self.material_combo.setToolTip("Select material finish")
        self.material_combo.currentTextChanged.connect(self.material_changed.emit)
        material_layout.addWidget(self.material_combo)

        material_group.setLayout(material_layout)
        main_layout.addWidget(material_group)

        # LIGHTING SELECTION
        lighting_group = QGroupBox("Lighting")
        lighting_layout = QHBoxLayout()

        self.lighting_combo = QComboBox()
        self.lighting_combo.addItems([
            "Studio",
            "Outdoor",
            "Presentation"
        ])
        self.lighting_combo.setToolTip("Select lighting preset")
        self.lighting_combo.currentTextChanged.connect(self.lighting_changed.emit)
        lighting_layout.addWidget(self.lighting_combo)

        lighting_group.setLayout(lighting_layout)
        main_layout.addWidget(lighting_group)

        # ACTION BUTTONS
        actions_group = QGroupBox("Actions")
        actions_layout = QHBoxLayout()

        self.screenshot_button = QPushButton("📷 Screenshot")
        self.screenshot_button.setToolTip("Save screenshot of current view")
        self.screenshot_button.clicked.connect(self.screenshot_requested.emit)
        actions_layout.addWidget(self.screenshot_button)

        self.reset_button = QPushButton("🔄 Reset Camera")
        self.reset_button.setToolTip("Reset camera to default isometric view")
        self.reset_button.clicked.connect(self.reset_camera_requested.emit)
        actions_layout.addWidget(self.reset_button)

        actions_group.setLayout(actions_layout)
        main_layout.addWidget(actions_group)

        # Add stretch to push everything to the left
        main_layout.addStretch()

    def reset_to_defaults(self):
        """Reset all controls to default values."""
        self.material_combo.setCurrentText("Brushed Aluminum")
        self.lighting_combo.setCurrentText("Studio")
        self.reset_camera_requested.emit()
```

---

#### 4. `core/viewer_orchestrator.py`

**Purpose**: Coordinate CadQuery geometry generation and PyVista rendering

**Full Implementation**:

```python
"""
Viewer Orchestrator
Coordinates CadQuery geometry generation and PyVista rendering pipeline.
"""

from typing import Dict, Any, List
import cadquery as cq
import pyvista as pv
from pathlib import Path

# Import CadQuery modules
from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
from modules_preview.tread_module_cq import TreadModuleCQ
from modules_preview.landing_module_cq import LandingModuleCQ
from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
from modules_preview.handrail_midlanding_module_cq import HandrailMidlandingModuleCQ
from modules_preview.vertical_picket_module_cq import VerticalPicketModuleCQ
from modules_preview.horizontal_picket_standard_module_cq import HorizontalPicketStandardModuleCQ
from modules_preview.horizontal_picket_midlanding_module_cq import HorizontalPicketMidlandingModuleCQ

# Import converter
from core.cq_to_pyvista_converter import CadQueryToPyVistaConverter


class ViewerOrchestrator:
    """
    Orchestrates the full pipeline from configuration to rendered 3D view.

    Steps:
    1. Read configuration
    2. Generate CadQuery geometry for each enabled module
    3. Assemble all parts into single CadQuery Assembly
    4. Convert Assembly to PyVista meshes
    5. Apply materials and lighting
    6. Return PyVista actors ready for display
    """

    def __init__(self):
        """Initialize the viewer orchestrator."""
        self.converter = CadQueryToPyVistaConverter()

        # Module mapping
        self.modules = {
            "center_pole": CenterPoleModuleCQ,
            "treads": TreadModuleCQ,
            "landing": LandingModuleCQ,
            "handrail_standard": HandrailStandardModuleCQ,
            "handrail_midlanding": HandrailMidlandingModuleCQ,
            "vertical_pickets": VerticalPicketModuleCQ,
            "horizontal_pickets_standard": HorizontalPicketStandardModuleCQ,
            "horizontal_pickets_midlanding": HorizontalPicketMidlandingModuleCQ
        }

    def generate_preview(self, config: Dict[str, Any]) -> List[pv.Actor]:
        """
        Generate 3D preview from configuration.

        Args:
            config: Configuration dictionary with stair parameters

        Returns:
            List of PyVista actors ready for display

        Raises:
            Exception: If geometry generation fails
        """
        try:
            # Create master assembly
            master_assembly = cq.Assembly()

            # Generate geometry for each enabled module
            for module_name, module_class in self.modules.items():
                if self._is_module_enabled(config, module_name):
                    print(f"Generating {module_name}...")

                    # Create module instance
                    module = module_class(config)

                    # Validate parameters
                    if not module.validate_parameters(config):
                        print(f"Warning: {module_name} validation failed, skipping")
                        continue

                    # Generate geometry
                    component_assembly = module.generate_geometry(config)

                    # Add to master assembly
                    master_assembly.add(component_assembly, name=module_name)

            # Convert CadQuery Assembly to PyVista meshes
            print("Converting to PyVista meshes...")
            pyvista_actors = self.converter.convert_assembly(master_assembly)

            print(f"Generated {len(pyvista_actors)} PyVista actors")
            return pyvista_actors

        except Exception as e:
            print(f"Error generating preview: {e}")
            raise

    def _is_module_enabled(self, config: Dict[str, Any], module_name: str) -> bool:
        """
        Check if a module is enabled in configuration.

        Args:
            config: Configuration dictionary
            module_name: Name of module to check

        Returns:
            True if module is enabled, False otherwise
        """
        # Check if module is explicitly disabled in config
        # Assuming config has a "components" section with boolean flags
        if "components" in config:
            return config["components"].get(module_name, True)

        # Default to enabled
        return True
```

---

## Testing Strategy

### Phase 4A Testing: Core Integration

**Test Checklist**:
- [ ] UI opens with QSplitter layout (left: inputs, right: viewer)
- [ ] Viewer panel is visible on startup
- [ ] Update button triggers geometry generation
- [ ] Generated stair appears in viewer
- [ ] Viewer responds to mouse (rotate, zoom, pan)
- [ ] Viewer visibility toggle hides/shows right panel
- [ ] Window can be resized larger
- [ ] Window cannot shrink below UI minimum size
- [ ] Splitter can be dragged left/right
- [ ] UI panel maintains minimum width when splitter is dragged

**Test Procedure**:
1. Launch application via `Launch_Visualizer.bat`
2. Verify layout is QSplitter with left (UI) and right (viewer)
3. Enter stair parameters (e.g., 12 treads, 72" OD, 144" height)
4. Click "Update" button
5. Verify 3D stair appears in viewer
6. Test mouse controls (left-drag rotate, scroll zoom, right-drag pan)
7. Click "Viewer: ON" button to toggle viewer off
8. Verify right panel disappears
9. Click "Viewer: OFF" button to toggle viewer on
10. Verify right panel reappears
11. Resize window larger - verify both panels resize
12. Try to resize window smaller - verify UI panel stops at minimum

### Phase 4B Testing: Real-time Updates

**Test Checklist**:
- [ ] Real-time toggle button works
- [ ] When real-time is ON, Update button is disabled
- [ ] When parameter changes, viewer auto-updates (after debounce delay)
- [ ] Multiple rapid changes don't cause multiple updates
- [ ] Real-time mode can be toggled on/off smoothly

**Test Procedure**:
1. Launch application
2. Generate initial preview
3. Click "Real-time: OFF" to toggle on
4. Verify button text changes to "Real-time: ON"
5. Verify Update button is disabled (grayed out)
6. Change a parameter (e.g., tread count from 12 to 14)
7. Wait ~500ms
8. Verify viewer auto-updates with new tread count
9. Change multiple parameters rapidly
10. Verify only one update occurs after changes stop
11. Toggle real-time off
12. Verify Update button is re-enabled

### Phase 4C Testing: State Persistence

**Test Checklist**:
- [ ] Window size is saved on exit
- [ ] Window position is saved on exit
- [ ] Splitter position is saved on exit
- [ ] Viewer visibility is saved on exit
- [ ] Real-time mode is saved on exit
- [ ] On next launch, all settings are restored

**Test Procedure**:
1. Launch application
2. Resize window to custom size (e.g., 1600x900)
3. Move window to different screen position
4. Adjust splitter to give viewer 70% width
5. Toggle viewer off
6. Toggle real-time on
7. Close application
8. Verify `config/user_preferences.json` was created/updated
9. Re-launch application
10. Verify window size matches previous session
11. Verify window position matches previous session
12. Verify splitter position matches previous session
13. Verify viewer is hidden (as it was when closed)
14. Verify real-time is on (as it was when closed)

### Phase 4D Testing: Preferences Dialog

**Test Checklist**:
- [ ] Preferences dialog is much larger than before
- [ ] "3D Viewer Settings" section is present
- [ ] Real-time updates checkbox works
- [ ] Show viewer on startup checkbox works
- [ ] Changing preference in dialog updates main window
- [ ] Changing toggle in main window updates dialog (when reopened)
- [ ] Apply button saves changes without closing dialog
- [ ] OK button saves changes and closes dialog
- [ ] Cancel button discards changes

**Test Procedure**:
1. Launch application
2. Open Help → Preferences
3. Verify dialog is much larger (600x500 minimum)
4. Verify "3D Viewer Settings" section exists
5. Check "Enable real-time viewer updates" checkbox
6. Click Apply
7. Verify main window real-time toggle changes to ON
8. Verify Update button is disabled
9. Click OK to close dialog
10. Toggle real-time off in main window bottom bar
11. Reopen Preferences dialog
12. Verify "Enable real-time viewer updates" checkbox is now unchecked
13. Check the checkbox again, then click Cancel
14. Verify main window real-time toggle is still OFF (change discarded)

### Phase 4E Testing: Export Functions

**Test Checklist**:
- [ ] File → Export submenu exists
- [ ] Export Screenshot opens file dialog
- [ ] Screenshot is saved as PNG
- [ ] Screenshot can be opened in image viewer
- [ ] Export 3D Model (STL) works
- [ ] Export 3D Model (OBJ) works
- [ ] Export 3D Model (PLY) works
- [ ] Exported models can be opened in external viewers (e.g., MeshLab)
- [ ] Screenshot button in viewer controls works
- [ ] Right-click → Screenshot in viewer works

**Test Procedure**:
1. Launch application and generate a stair preview
2. Click File → Export → Export Screenshot
3. Verify file dialog opens
4. Save as `test_screenshot.png`
5. Open saved file in image viewer - verify it shows the stair
6. Click File → Export → Export 3D Model (STL)
7. Save as `test_model.stl`
8. Open saved file in MeshLab or similar - verify stair geometry
9. Repeat for OBJ and PLY formats
10. Click screenshot button in viewer controls panel
11. Verify screenshot is saved (check status message)
12. Right-click in viewer
13. Select "Screenshot" from context menu
14. Verify screenshot is saved

### Phase 4F Testing: Polish & Edge Cases

**Test Checklist**:
- [ ] All tooltips are present and accurate
- [ ] UI works on 1920x1080 resolution
- [ ] UI works on 1366x768 resolution (smaller laptop)
- [ ] UI works on 4K resolution (3840x2160)
- [ ] UI works on dual monitor setup
- [ ] Window can be maximized and unmaximized
- [ ] Reset All Defaults clears viewer
- [ ] Reset All Defaults resets camera and materials
- [ ] Error handling: Invalid parameters show error message
- [ ] Error handling: Viewer generation failure shows error dialog
- [ ] Application can be closed cleanly (no crashes)

**Test Procedure**:
1. Hover over all buttons - verify tooltips appear
2. Test on various screen resolutions
3. Test on dual monitors - drag window between monitors
4. Maximize window - verify layout adapts correctly
5. Unmaximize window - verify layout returns to normal
6. Click "Reset All Defaults" button
7. Verify viewer clears (shows instructional text)
8. Verify camera returns to isometric
9. Verify material returns to "Brushed Aluminum"
10. Enter invalid parameters (e.g., negative tread count)
11. Click Update
12. Verify error message is shown
13. Close application - verify clean exit with no crashes

---

## Deployment Updates

### Batch File Updates

**`Launch_Visualizer.bat`** - Should still work without changes

Verify it contains:
```batch
@echo off
echo Launching VISUALIZER...
python scripts\simple_launch.py
pause
```

If it needs updating:
```batch
@echo off
echo Launching VISUALIZER - Spiral Stair 3D Visualization...
python scripts\simple_launch.py
if errorlevel 1 (
    echo.
    echo ERROR: Failed to launch VISUALIZER
    echo Please ensure Python 3.10+ is installed and dependencies are met.
    echo.
    pause
)
```

### Documentation Updates

**`QUICK_START.md`** - Update with new viewer controls

Add section:
```markdown
## 3D Viewer Controls

### Mouse Controls
- **Left-drag**: Rotate view
- **Scroll wheel**: Zoom in/out
- **Right-drag**: Pan (move camera laterally)
- **Right-click**: Context menu (screenshot, camera presets)

### Camera Presets
Click camera buttons in viewer controls panel:
- **Top**: View from above
- **Front**: View from front
- **Side**: View from side
- **Iso**: Isometric view (default)
- **Reset Camera**: Return to default isometric view

### Materials
Select from dropdown:
- Brushed Aluminum (default)
- Anodized
- Painted
- Galvanized Steel

### Lighting
Select from dropdown:
- Studio (three-point lighting, default)
- Outdoor (sunlight simulation)
- Presentation (front-facing)

### Update Modes
- **Manual Mode** (default): Click "Update" button to refresh viewer
- **Real-time Mode**: Viewer auto-updates when parameters change

Toggle real-time mode:
- Bottom bar: Click "Real-time: OFF" to toggle on
- Help → Preferences: Check "Enable real-time viewer updates"

### Exporting
- **Screenshot**: File → Export → Export Screenshot (or click 📷 button)
- **3D Model**: File → Export → Export 3D Model (STL/OBJ/PLY)
```

**`session_handoff.md`** - Update with Phase 4 progress

Update status section:
```markdown
## Current Status

**Phase 4: Main UI Integration** - [>>] IN PROGRESS
- [OK] QSplitter layout implemented (UI left, viewer right)
- [OK] Viewer controls panel added (camera, material, lighting)
- [OK] Bottom bar controls (Update, Viewer toggle, Real-time toggle)
- [OK] Manual update mode working
- [>>] Real-time update mode in progress
- [ ] State persistence (preferences)
- [ ] Preferences dialog expansion
- [ ] Export functions (screenshot, 3D models)
```

---

## Troubleshooting Guide

### Common Issues and Solutions

**Issue 1: Viewer panel is blank/gray after clicking Update**

*Symptoms*: Click Update button, but viewer shows nothing or gray screen

*Possible Causes*:
1. CadQuery modules failed to generate geometry
2. Configuration is invalid
3. PyVista conversion failed

*Solutions*:
- Check console output for error messages
- Verify configuration is valid (run validation tests)
- Test CadQuery modules individually (see `tests/test_cadquery_modules.py`)
- Check `viewer_orchestrator.py` error handling

**Issue 2: Real-time updates are too slow/laggy**

*Symptoms*: Changing parameters causes UI to freeze for seconds

*Possible Causes*:
1. Complex stair configuration takes time to generate
2. Debounce delay is too short
3. Computer hardware is underpowered

*Solutions*:
- Increase debounce delay in `on_config_changed_realtime()` (try 1000ms instead of 500ms)
- Recommend users use Manual mode for complex stairs
- Optimize CadQuery module generation (cache common parts)

**Issue 3: Window size not persisting between sessions**

*Symptoms*: Window always opens at default size, ignoring saved preferences

*Possible Causes*:
1. Preferences file not being written
2. Preferences not being loaded on startup
3. File permissions issue

*Solutions*:
- Verify `config/user_preferences.json` exists and is updated on exit
- Check `load_preferences()` is called in `MainWindow.__init__()`
- Check file permissions on `config/` directory

**Issue 4: Viewer controls don't affect the viewer**

*Symptoms*: Clicking camera buttons or changing material has no effect

*Possible Causes*:
1. Signals not connected
2. PyVistaViewerWidget methods not implemented correctly

*Solutions*:
- Verify `connect_viewer_signals()` is called in `MainWindow.setup_ui()`
- Check signal/slot connections in viewer controls
- Test PyVistaViewerWidget methods individually

**Issue 5: Export functions fail silently**

*Symptoms*: Click File → Export, but no file is saved

*Possible Causes*:
1. File dialog cancelled
2. File path has special characters
3. Insufficient disk space

*Solutions*:
- Add error handling to export functions
- Validate file paths before writing
- Show success/failure messages to user

**Issue 6: Splitter minimum size not enforced**

*Symptoms*: UI panel can be shrunk too small, hiding inputs

*Possible Causes*:
1. Minimum width not set on left panel widget
2. QSplitter override not configured

*Solutions*:
- Verify `left_panel.setMinimumWidth(560)` is called
- Check QSplitter documentation for size constraints
- Add size policy to left panel widget

---

## Appendix: Code Snippets for Common Tasks

### Adding a New Viewer Control Button

```python
# In ViewerControlsPanel.setup_ui()

self.new_button = QPushButton("New Feature")
self.new_button.setToolTip("Description of new feature")
self.new_button.clicked.connect(self.on_new_feature_clicked)
actions_layout.addWidget(self.new_button)

# Add signal
class ViewerControlsPanel(QWidget):
    new_feature_requested = Signal()

    def on_new_feature_clicked(self):
        self.new_feature_requested.emit()

# In MainWindow.connect_viewer_signals()
self.viewer_controls.new_feature_requested.connect(self.on_new_feature_requested)

def on_new_feature_requested(self):
    # Handle the new feature
    print("New feature activated!")
```

### Adding a New Preference

```python
# In UserPreferencesManager._get_default_preferences()

return {
    # ... existing preferences ...
    "new_section": {
        "new_setting": "default_value"
    }
}

# In PreferencesDialog.setup_ui()

new_section_group = QGroupBox("New Section")
new_section_layout = QVBoxLayout()

self.new_setting_checkbox = QCheckBox("Enable new setting")
new_section_layout.addWidget(self.new_setting_checkbox)

new_section_group.setLayout(new_section_layout)
main_layout.addWidget(new_section_group)

# In PreferencesDialog.load_current_preferences()

if "new_section" in prefs:
    ns = prefs["new_section"]
    self.new_setting_checkbox.setChecked(ns.get("new_setting", False))

# In PreferencesDialog.on_apply_clicked()

preferences = {
    # ... existing preferences ...
    "new_section": {
        "new_setting": self.new_setting_checkbox.isChecked()
    }
}
```

### Debugging CadQuery Generation

```python
# In ViewerOrchestrator.generate_preview()

# Add debug output
for module_name, module_class in self.modules.items():
    if self._is_module_enabled(config, module_name):
        print(f"Generating {module_name}...")

        import time
        start_time = time.time()

        module = module_class(config)
        component_assembly = module.generate_geometry(config)

        elapsed = time.time() - start_time
        print(f"  {module_name} took {elapsed:.2f} seconds")

        # Count parts
        part_count = len(component_assembly.children)
        print(f"  {module_name} generated {part_count} parts")
```

---

## Summary

This document provides a comprehensive, step-by-step plan for integrating the PyVista 3D viewer into the VISUALIZER main UI. The plan follows a phased approach:

1. **Phase 4A**: Core integration (QSplitter, viewer widget, manual update)
2. **Phase 4B**: Real-time updates
3. **Phase 4C**: State persistence (save/load preferences)
4. **Phase 4D**: Preferences dialog expansion
5. **Phase 4E**: Export functions (screenshots, 3D models)
6. **Phase 4F**: Polish and comprehensive testing

Each phase builds on the previous, allowing for incremental testing and validation. The detailed file modifications and new file implementations provide clear guidance for any developer working on the project.

Key design principles:
- **Function over form**: Get it working first, optimize later
- **Simplicity first**: Start with basic controls, add complexity as needed
- **State persistence**: Remember user preferences between sessions
- **Modular design**: Each component has clear responsibilities

After completing all phases, the VISUALIZER application will provide a seamless, professional 3D visualization experience for users to design and review custom spiral staircases without requiring expensive AutoCAD licenses.

---

**End of Document**
