# Story: UI and Center Pole Module Integration

## Status
Draft

## Story
As a spiral stair designer, I want the PySide6 UI to integrate with the Center Pole module so that I can configure and generate center pole parameters for AutoCAD output.

## Acceptance Criteria
- UI Center Pole tab loads .ini config correctly
- User inputs validated before module processing
- Mock mode generates sample JSON for center pole
- Real mode integrates with AutoCAD COM API via pywin32
- No cross-module dependencies
- Tests pass for UI components and integration

## Dev Notes
Brownfield: Refactor from core/UI/main_ui.py. Use modular architecture. Follow zero dependencies rule.

## Testing
- Unit tests for UI widgets
- Integration tests with mock AutoCAD
- pytest-qt for PySide6

## Tasks
[ ] Review existing center_pole module
[ ] Implement UI tab for center pole config
[ ] Add signal connections to module
[ ] Write unit tests
[ ] Write integration tests
[ ] Validate with mock mode
[ ] Update file list

## Dev Agent Record
### Checkboxes
### Debug Log
### Completion Notes
### File List
### Change Log

## Agent Model Used
sonoma-dusk-alpha