# Structural Analysis of Tkinter Spiral Stair Generator UI

This document provides a comprehensive analysis of the structural architecture of the Tkinter-based Spiral Stair Generator UI. The analysis covers file structure, class hierarchy, module integration, and entry points, serving as a blueprint for PySide6 migration. The UI is designed as a professional desktop CAD tool with a static, non-resizable interface for engineering productivity.

## File Structure

The UI codebase is organized under `Original_UnAltered/ui/`, with dependencies in `core/`. Key files:

- **launch_ui_real_autocad.py** ([Original_UnAltered/ui/launch_ui_real_autocad.py](Original_UnAltered/ui/launch_ui_real_autocad.py)): Launcher script. Sets up logging to `logs/spiral_stair_ui_{timestamp}.log` using `logging.basicConfig(level=logging.DEBUG)`. Imports and calls `main()` from main_ui.py. Handles environment variables like `AUTOCAD_MOCK_MODE` (default 'false'). Error handling with try-except around UI launch, logging exceptions and providing AutoCAD-specific troubleshooting.

- **main_ui.py** ([Original_UnAltered/ui/main_ui.py](Original_UnAltered/ui/main_ui.py)): Core UI implementation (2468 lines). Defines `MockOrchestrator` for testing without AutoCAD, and `SpiralStairUI` class for the main application. Includes UI setup methods, event handlers, validation, and generation logic. Imports from `core.config_manager` and `core.orchestrator`. Uses `sys.path.append` to add parent directory for imports.

- **core/config_manager.py** ([Original_UnAltered/core/config_manager.py](Original_UnAltered/core/config_manager.py)): Manages JSON configurations. Class `ConfigManager` with methods `get_default_config()`, `load_config(filename)`, `save_config(config, filename)`, `validate_config(config)`. Defaults include basic parameters (e.g., center_pole_diameter=5.56), compliance settings (ibc_compliance_enabled=True), component settings, post/handrail/picket configs. Validation checks ranges and relationships (e.g., center_pole < outside_diameter).

- **core/orchestrator.py** ([Original_UnAltered/core/orchestrator.py](Original_UnAltered/core/orchestrator.py)): Coordinates stair generation. Class `MasterStairOrchestrator` initializes with ConfigManager, sets callbacks for progress/status/log. `generate_stair(config)` orchestrates modules (center_pole, treads, etc.), calls each module's `generate_component()`, handles threading. Uses MockAutoCADInterface or RealAutoCADInterface based on env var. `get_actual_specifications()` returns post-generation measurements.

Supporting files:
- **launch_spiral_stair_ui.bat** ([Original_UnAltered/ui/launch_spiral_stair_ui.bat](Original_UnAltered/ui/launch_spiral_stair_ui.bat)): Batch launcher, likely calls python on launch_ui_real_autocad.py.
- Logs in `logs/` (e.g., spiral_stair_ui_*.log) for runtime debugging.
- Dependencies: tkinter/ttk (standard), win32com.client (for COM), threading/time/os/sys (standard), typing/Dict/Any/Optional.

Directory hierarchy:
```
Original_UnAltered/
├── ui/
│   ├── launch_ui_real_autocad.py (launcher)
│   ├── main_ui.py (core UI)
│   └── launch_spiral_stair_ui.bat (batch launcher)
├── core/
│   ├── config_manager.py (JSON config handling)
│   └── orchestrator.py (generation coordination)
├── modules/ (stair components, imported by orchestrator)
└── logs/ (runtime logs)
```

## Class Hierarchy

The UI follows a modular, callback-driven architecture with separation of UI, config, and business logic.

- **tk.Tk** (root window): Base for the application, configured in `SpiralStairUI.__init__` with title "Mullet's Aluminum Products - Spiral Stair Creator v4.0.1.b", geometry "1000x700", resizable=True.

- **SpiralStairUI** (main class, lines 101-2468 in main_ui.py):
  - Inherits implicitly from tk.Frame via root.
  - Attributes: root, config_manager (ConfigManager instance), orchestrator (MasterStairOrchestrator), current_config (dict), UI state vars (e.g., is_generating, status_var).
  - Methods:
    - `__init__`: Initializes components, sets up UI, loads defaults, binds shortcuts.
    - `setup_ui`: Creates main frame, menu, tabs (Basic, Pickets, Handrail, Advanced, Generate).
    - Tab setup methods (e.g., `setup_basic_tab`): Create LabelFrames, widgets (Entry, Checkbutton, Combobox), bind events (e.g., <KeyRelease> for validation).
    - Event handlers (e.g., `on_height_change`, `toggle_pickets`): Update UI state, validate inputs.
    - Validation (e.g., `validate_basic_parameters`, `_sanitize_numeric_input`): Sanitizes inputs, checks malicious patterns, bounds.
    - Generation (e.g., `generate_stair`, `_generate_stair_thread`): Validates config, starts thread, updates progress via callbacks.
    - Config methods (e.g., `update_config_from_ui`, `load_config_to_ui`): Sync UI vars with dict.
  - Subclasses/nested: None; uses ttk widgets directly.

- **MockOrchestrator** (lines 21-99 in main_ui.py):
  - Standalone class for UI testing without AutoCAD.
  - `__init__`: Defines components list.
  - `generate_stair(config, callbacks)`: Simulates generation with timed progress (1s/component), calls callbacks for status/log/progress.

- **ConfigManager** (in config_manager.py):
  - `__init__`: No args.
  - Static methods: `get_default_config()` (returns full dict with defaults), `load_config(filename)` (json.load), `save_config(config, filename)` (json.dump), `validate_config(config)` (returns (bool, errors dict) for ranges/compliance).

- **MasterStairOrchestrator** (in orchestrator.py):
  - `__init__(config_manager)`: Sets callbacks.
  - `set_callbacks(progress_callback, status_callback, log_callback)`: Stores for module calls.
  - `generate_stair(config)`: Loops modules (e.g., from modules.center_pole_module), calls `generate_component()`, uses AutoCADInterface (mock/real).
  - `get_actual_specifications()`: Collects measurements post-generation.

Inheritance: Flat; no deep hierarchy. UI -> ConfigManager/Orchestrator -> Modules (imported dynamically).

## Module Integration

- **UI to Config**: UI vars (tk.DoubleVar, etc.) sync to/from current_config dict via `update_config_from_ui`/`load_config_to_ui`. ConfigManager handles JSON I/O, validation (e.g., center_pole < outside_diameter).

- **UI to Orchestrator**: `generate_stair` calls orchestrator.generate_stair(current_config), passing callbacks for thread-safe updates (progress 0-100, status messages, logs). Orchestrator imports and instantiates modules (e.g., CenterPoleModule), calls their generate_component(config_section).

- **Orchestrator to Modules**: Orchestrator loops predefined components, extracts config subsections (e.g., "center_pole_configuration"), passes to module.generate_component(). Modules use AutoCADInterface for drawing (SendCommand or API calls).

- **Mock/Real Mode**: Env var AUTOCAD_MOCK_MODE toggles MockAutoCADInterface (simulates commands) vs RealAutoCADInterface (win32com Dispatch('AutoCAD.Application')). UI toggles via checkbox, updates env var.

- **Threading**: Generation in daemon Thread to avoid UI freeze. Callbacks use root.after(0, ...) for thread-safe updates.

- **Validation/Compliance**: UI calls ConfigManager.validate_config before generation. IBC checks in status labels (e.g., walkline_width >= 6.75"). Educational mode bypasses strict checks.

- **Logging**: Launcher sets DEBUG logging to file/console. UI logs via _log_build_message (timestamped to Text widgets).

Dependencies: Standard lib (tkinter, threading, json), win32com (COM), os/sys/time. No external pip reqs beyond pywin32.

## Entry Points

1. **Launcher (launch_ui_real_autocad.py)**: main() -> setup_logging() -> import ui.main_ui.main() -> tk.Tk() loop. Handles env setup, errors (e.g., AutoCAD not running).

2. **UI Main (main_ui.py)**: main() -> root = tk.Tk() -> app = SpiralStairUI(root) -> root.mainloop(). SpiralStairUI.__init__ calls setup_ui(), load_default_values(), complete_ui_setup().

3. **Generation Flow**: UI generate_button.clicked -> generate_stair() -> validate_config() -> Thread(target=_generate_stair_thread) -> orchestrator.generate_stair() -> module.generate_component() -> AutoCAD SendCommand/API.

4. **Config I/O**: Menu "Load/Save" -> filedialog -> ConfigManager.load/save_config() -> update UI or current_config.

5. **Testing**: Mock mode checkbox -> toggle_mock_mode() -> os.environ update. Test buttons call test_mock/real_connection() -> AutoCADInterface.connect().

This structure ensures modular, testable UI with clear separation: UI (presentation), ConfigManager (persistence), Orchestrator/Modules (business logic), AutoCADInterface (integration).

For PySide6 migration: Replace tk.Tk/ttk with QApplication/QMainWindow/QTabWidget. Preserve tab structure, vars with QDoubleSpinBox, callbacks with signals/slots. Threading via QThread. Config/Orchestrator unchanged.