
# Integration Points Documentation for Tkinter Spiral Stair Generator UI

This document details the integration points between the UI, configuration system, orchestrator, modules, and AutoCAD COM interface. The UI is loosely coupled, using callbacks for progress and config dicts for data exchange. For PySide6 migration, preserve dict-based config and callback patterns; replace tk vars with QLineEdit values, threads with QThread, and callbacks with signals/slots. Mock/Real mode via env var remains unchanged.

## UI to Configuration System (ConfigManager)

- **Data Flow**: UI vars (tk.DoubleVar/StringVar/BooleanVar) sync to/from `current_config` dict via `update_config_from_ui()` and `load_config_to_ui()`. Dict structure: sections like "basic_parameters" (center_pole_diameter, etc.), "compliance_settings", "component_settings", "post_configuration", "handrail_configuration", "vertical_picket_configuration", "horizontal_picket