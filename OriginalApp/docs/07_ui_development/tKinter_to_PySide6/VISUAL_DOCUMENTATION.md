# Visual Documentation for Tkinter Spiral Stair Generator UI

This document compiles visual aids for the UI, including ASCII layout diagrams (expanded from layout doc), user flow diagrams (mermaid), dependency charts, and widget relationship graphs. Screenshots are not included as they require runtime execution; recommend running the UI and capturing via OS tools for migration validation. For PySide6, these diagrams guide QLayout replication and QTabWidget structure. Mermaid diagrams can be rendered in Markdown viewers.

## Layout Diagrams (ASCII Art)

### Overall Window Layout
```
+-----------------------------------------+  (tk.Tk root, 1000x700, resizable)
| Menu Bar (File | Help)                  |
+-----------------------------------------+
| Main Frame (padding=15, grid r0c0 sticky all) |
| +-------------------------------------+  |
| | Title Label (bold 16, r0c0 pady0,10) |  |
| +-------------------------------------+  |
| | Notebook (r1c0 sticky all, pady0,15) |  |
| | Tabs: Basic | Pickets | Handrail | Adv | Gen |  |
| +-------------------------------------+  |
+-----------------------------------------+
```

### Basic Parameters Tab Layout
```
basic_frame (col0/1 weight=1)
+--------------------------------+ +-------------------+
| basic_group (r0c0 sticky WEN)   | | components_group  |
| LabelFrame padding=15 col1 wt=1 | | (r0c1 sticky WEN) |
| - Center Pole Entry (r0c0/1)    | | Checkboxes:       |
| - Height Entry (r1c0/1)         | | - Center Pole r0  |
| - Outside Diam Entry (r2c0/1)   | | - Treads r1       |
| - Rotation Entry (r3c0/1)       | | - Landings r2     |
| - Direction Radios frame (r4c1) | +-------------------+
| - Mid-Landing Check frame (r5c1)|
| - Position Entry frame (r6c1)   |
| - Validation Label (r7c0-1)     |
+--------------------------------+
```

### Pickets Tab Layout
```
pickets_frame (col0/1 weight=1)
+--------------------------------+ +-------------------+
| pickets_group (r0c0 sticky WEN) | | posts_inline_group|
| - Enable Check (r0c0-1)         | | (conditional r0c1) |
| - Quantity Label/Auto (r1c0)    | | - Enable Check r0  |
| - Quantity Frame (r1c1)         | | - Spacing Radios r1|
| - Style Combo (r2c1)            | | - Diam Entry r2    |
| - Position Combo (r3c1)         | | - Material Combo r3|
| - Custom Entry (r4c1)           | | - Position Combo r4|
| - Material Combo (r5c1)         | | - Note Label r5    |
| - Shape Frame radios/entries    | +-------------------+
|  (r6c0-1 grid r1-3 c0/1-2)      |
| - IBC Note (r7c0-1)             |
+--------------------------------+
| picket_ibc_group (r1c0 sticky WE) - Status Label |
+--------------------------------+
```

### Handrail Tab Layout
```
handrail_frame (col0 weight=1)
+--------------------------------+
| handrail_group (r0c0 sticky WE) |
| - Enable Check (r0c0-1)         |
| - Height Entry (r1c0/1)         |
| - Diameter Entry (r2c0/1)       |
| - Offset Entry (r3c0/1)         |
| - Material Combo (r4c0/1)       |
| - Continuous Check (r5c0-1)     |
| - End Combo (r6c0/1)            |
| - IBC Note (r6c0-1)             |
+--------------------------------+
| handrail_ibc_group (r1c0 sticky WE) - Status Label |
+--------------------------------+
```

### Advanced Settings Tab Layout
```
advanced_frame (col0 weight=1)
+--------------------------------+
| ibc_group (r0c0 sticky WE pad8) |
| - Enable IBC Check (r0c0-1)     |
| - Educational Check (r1c0-1)    |
| - Regional Combo/Reset (r2c0/1/2)|
+--------------------------------+
| system_group (r1c0 sticky WE pad8) |
| - Mock Check (r0c0-2)           |
| - Test Buttons (r1c0/1/2)       |
| - Status Entry (r2c0-2)         |
| - Timeout Entry (r3c0/1/2)      |
+--------------------------------+
| details_group (r2c0 sticky all pad10) |
| - Header Frame (r0c0 pack)      |
| - Text Frame (r1c0 all) Text/Scrollbar |
+--------------------------------+
```

### Generate Tab Layout
```
generate_frame (col0/1 weight=1 row0 weight=1)
+--------------------------------+ +-------------------+
| left_frame (r0c0 sticky all)    | | right_frame (r0c1 sticky all) |
| review_group (r0c0 sticky all)  | | progress_group (r0c0 sticky WE) |
| - Text Frame (r0c0 all) Text/Scrollbar | | - Progressbar (r0c0-2) |
| - Refresh Btn (r1c0)            | | - Label/Percent (r1c0/2) |
| +-------------------------------+ | - Generate Btn (r2c1) |
+--------------------------------+ | details_group (r1c0 sticky all) |
                                  | - Text Frame (r0c0 all) Text/Scrollbar |
                                  +-------------------+
```

## User Flow Diagrams (Mermaid)

### Main User Flow
```mermaid
flowchart TD
    A[Launch UI via launch_ui_real_autocad.py] --> B[SpiralStairUI.__init__ - Setup UI/Tabs]
    B --> C[Load Defaults - load_default_values()]
    C --> D[User Selects Tab e.g. Basic Parameters]
    D --> E[Input Parameters - Entries with <KeyRelease> validation]
    E --> F{Valid?}
    F -->|No| G[Show Error in Status Label]
    F -->|Yes| H[Update Config - update_config_from_ui()]
    H --> I[Navigate to Generate Tab]
    I --> J[Review Specs - update_specification_review() preliminary red]
    J --> K[Click Generate Stair]
    K --> L[Validate Config - ConfigManager.validate_config()]
    L --> M{Valid?}
    M -->|No| N[Show Error Dialog]
    M -->|Yes| O[Start Thread - _generate_stair_thread()]
    O --> P[Orchestrator.generate_stair() - Loop Modules]
    P --> Q[Update Progress/Status/Log via Callbacks]
    Q --> R[Generation Complete - _generation_complete()]
    R --> S[Update Specs to Actual black + Success Dialog]
```

### Error Handling Flow
```mermaid
flowchart TD
    A[Input Invalid e.g. KeyRelease] --> B[validate_basic_parameters() - Sanitize/Check Bounds]
    B --> C{Security OK?}
    C -->|No| D[Show Red Status - Malicious Pattern]
    C -->|Yes| E{Range OK?}
    E -->|No| F[Show Red Status - e.g. Height <60]
    E -->|Yes| G[Calculate IBC - walkline >=6.75"]
    G --> H{Compliant?}
    H -->|No| I[Show Red Status with Fix Suggestion]
    H -->|Yes| J[Green Status]
    K[Generation Error] --> L[_generation_complete False - Show Error Dialog]
```

## Dependency Charts

### Widget Dependencies (ASCII)
```
Basic Tab
Center Pole Entry --> Validate Basic --> Combined Status Label (green/red)
Height Entry --> on_height_change --> Mid-Landing Checkbox Enable + Position Default
Outside Diam --> Walk Space Calc --> IBC Status in Generate Tab
Rotation --> Tread Angle Calc --> Picket Spacing in Pickets Tab

Pickets Tab
Enable Check --> toggle_pickets --> All Pickets Controls (normal/disabled)
Style Combo --> on_picket_style_change --> Show/Hide Inline Posts + Position Label
Quantity Adj Radios --> update_picket_quantity --> Validate Spacing --> IBC Status Label

Handrail Tab
Enable Check --> toggle_handrail --> All Handrail Entries
Height Entry --> Validate Handrail --> IBC Status Label (34-38")

Advanced Tab
Educational Mode Check --> on_educational_mode_change --> Bypass Strict Validation in Basic
Mock Mode Check --> toggle_mock_mode --> Test Buttons State + Env Var

Generate Tab
Generate Btn --> generate_stair --> Validate Config --> Thread Start
Progress Callback --> _update_generate_tab_progress --> Progressbar/Labels Update
Log Callback --> log_build_message --> Build Logging Text + Advanced Details
```

### Module Integration Dependencies
```
UI.generate_stair() --> ConfigManager.validate_config() --> current_config dict
current_config --> Orchestrator.generate_stair(config)
Orchestrator --> Loop: modules.center_pole_module.CenterPoleModule.generate_component(config["center_pole_configuration"])
Module --> AutoCADInterface.SendCommand("LINE ...") or API (e.g., doc.ModelSpace.AddLine)
Mock Mode --> MockAutoCADInterface.simulate_command()
Real Mode --> RealAutoCADInterface.Dispatch('AutoCAD.Application')
Callbacks (progress/status/log) --> UI._update_progress/_update_status/log_build_message --> Thread-safe root.after()
```

## Widget Relationship Graph (Mermaid)

```mermaid
graph TD
    A[Basic Tab Entries] --> B[Validation Functions]
    B --> C[Combined Status Label]
    D[Height Entry] --> E[Mid-Landing Toggle]
    E --> F[Position Entry State]
    G[Pickets Enable] --> H[Style Combo]
    H --> I[Posts Inline Show/Hide]
    J[Quantity Adj] --> K[Picket Quantity Var]
    K --> L[Spacing Validation]
    L --> M[IBC Status Label]
    N[Handrail Enable] --> O[Height/Diam Entries]
    O --> P[Handrail IBC Status]
    Q[Mock Mode] --> R[Test Buttons State]
    S[Generate Btn] --> T[Config Update & Validate]
    T --> U[Orchestrator Thread]
    U --> V[Progress Bar Update]
    V --> W[Build Logging Text]
    X[Menu Load/Save] --> Y[ConfigManager I/O]
    Y --> Z[UI Load to Vars]
```

These visuals provide a complete blueprint for replicating the UI in PySide6, ensuring identical flows and relationships. For actual screenshots, run the UI and capture each tab/state.