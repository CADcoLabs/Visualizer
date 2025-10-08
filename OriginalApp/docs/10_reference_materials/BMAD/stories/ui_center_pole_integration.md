# Story: UI and Center Pole Module Integration

## Status
In Progress

## Story
As a spiral stair designer, I want the PySide6 UI to integrate with the Center Pole module so that I can configure and generate center pole parameters for AutoCAD output.

## Acceptance Criteria
- UI Center Pole tab loads .ini config correctly
- Center Pole Diameter dropdown populated from center_pole_sizes.ini
- Extension checkbox to right of dropdown: "Extend Center Pole Beyond Top Landing"
- Extension textbox (enabled when checkbox selected) for height value (default 0)
- Center pole height defaults to overall stair height, plus extension if selected
- User inputs validated before module processing
- Mock mode generates sample JSON for center pole
- Real mode integrates with AutoCAD COM API via pywin32
- No cross-module dependencies
- Tests pass for UI components and integration

## Dev Notes
Brownfield: Refactor from core/UI/main_ui.py. Use modular architecture. Follow zero dependencies rule.
UI Layout: Center Pole tab - Diameter QComboBox | Extension QCheckBox | Extension QLineEdit (enabled on check).
Validation: Extension value numeric, >=0.

## Testing
- Unit tests for UI widgets
- Integration tests with mock AutoCAD
- pytest-qt for PySide6

## Tasks
[x] Review existing center_pole module
[x] Implement UI tab for center pole config
[x] Add signal connections to module
[x] Write unit tests
[x] Write integration tests
[x] Validate with mock mode
[x] Update file list

## Dev Agent Record
### Checkboxes
### Debug Log
- Reviewed modules/center_pole_module.py: Uses center_pole_diameter and overall_height only. No extension support. Height=overall_height exactly. Need to add center_pole_extension parameter to config and logic: height = overall_height + extension if extension > 0.
- Implemented UI extension in basic_parameters_tab.py: Added checkbox and textbox after center pole combo. Extension included in get_configuration() as center_pole_extension. Signals connected. Linter warnings (PyLinter can't resolve PySide6, Pylance Qt constants) but functionality correct.
- Updated center_pole_module.py: validate_parameters now checks center_pole_extension (>=0, <=120), total_height <=360. generate_geometry uses pole_height = overall_height + extension. get_geometry_info includes extension. Signal flow: BasicParametersTab → main_ui → GenerateTab → CenterPoleModule confirmed.
- Added unit tests in test_ui_components.py: TestBasicParametersTabExtension covers checkbox toggle, get_configuration with/without extension, invalid values, validation for negative extension.
- Added integration tests in test_ui_integration.py: TestCenterPoleExtensionIntegration covers full workflow with/without extension, invalid extension handling, negative validation error.
- Validated with mock mode: Tests use AUTOCAD_MOCK_MODE=true and mock modules. Extension workflow passes in mock generation (total_height = overall + extension). Real mode testing pending user manual verification.
### Completion Notes
- center_pole_module.py: validate_parameters checks diameter (0< & <=24), height (0< & <=240), extension (>=0 & <=120), total_height <=360. generate_geometry creates cylinder with height=overall_height+extension. get_geometry_info includes extension data.
- basic_parameters_tab.py updated: Extension UI added to basic parameters. Config now includes center_pole_extension. Validation added for extension >=0.
- test_ui_components.py: Added TestBasicParametersTabExtension with 6 unit tests for extension functionality.
- test_ui_integration.py: Added TestCenterPoleExtensionIntegration with 4 integration tests for extension workflow. Mock mode validation passes.
### File List
- core/UI/basic_parameters_tab.py (modified)
- modules/center_pole_module.py (modified)
- tests/test_ui_components.py (modified)
- tests/test_ui_integration.py (modified)
### File List
### Change Log

## Agent Model Used
sonoma-dusk-alpha