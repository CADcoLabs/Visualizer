# main_ui.py Refactoring Plan

**Date Created**: January 12, 2025
**Current Status**: main_ui.py is 1,398 lines (exceeds maintainability threshold)
**Target**: Split into focused modules of 500-800 lines each
**Priority**: High - should be completed in near future

---

## Problem Statement

`core/UI/main_ui.py` has grown to 1,398 lines, violating the project principle:
> "ALWAYS prefer creating smaller sized files over adding to an existing file which may violate maximum file-size requirements."

Large monolithic files:
- Harder to maintain and debug
- Difficult to test in isolation
- Increase merge conflict risk
- Violate single-responsibility principle

---

## Proposed Architecture

Split `main_ui.py` into **5 focused modules**:

```
core/UI/
├── main_ui.py                    (~800 lines) - Core window and coordination
├── managers/
│   ├── __init__.py
│   ├── viewer_manager.py         (~250 lines) - 3D viewer lifecycle & controls
│   ├── export_manager.py         (~150 lines) - Screenshot & model export
│   ├── preferences_ui_manager.py (~100 lines) - Preferences loading/saving
│   └── config_builder.py         (~100 lines) - Configuration assembly
```

**Total lines preserved**: 1,398 lines
**Improved structure**: Each module has clear, focused responsibility

---

## Module 1: `viewer_manager.py` (~250 lines)

**Responsibility**: Manage 3D viewer widget lifecycle, initialization, and all viewer-related operations.

### Classes

```python
class ViewerManager:
    """
    Manages PyVista viewer initialization, updates, and control responses.
    Handles lazy loading for performance optimization.
    """

    def __init__(self, parent_window, orchestrator, visualizer_interface, preferences_manager)
    def ensure_viewer_initialized() -> None
    def generate_default_preview() -> None
    def update_preview(config: Dict) -> None
    def toggle_viewer_visibility(visible: bool) -> None
    def toggle_realtime_updates(enabled: bool) -> None
    def set_view(view_name: str) -> None
    def set_material(material_name: str) -> None
    def set_lighting_preset(preset_name: str) -> None
    def set_wireframe_mode(enabled: bool) -> None
    def set_background_color(color: str) -> None
    def set_mesh_color(color: str) -> None
    def reset_view() -> None
    def load_viewer_options() -> None
    def clear_viewer() -> None
```

### Methods to Extract from main_ui.py

**Lines 156-177**: `_ensure_viewer_initialized()`
**Lines 249-306**: `generate_default_preview()`
**Lines 324-380**: `on_update_button_clicked()`
**Lines 381-400**: `on_viewer_toggle_clicked()`
**Lines 401-428**: `on_realtime_toggle_clicked()`
**Lines 429-442**: `on_config_changed_realtime()`
**Lines 487-512**: `load_viewer_options()`
**Lines 621-625**: `on_view_changed()`
**Lines 626-630**: `on_material_changed()`
**Lines 631-635**: `on_lighting_changed()`
**Lines 636-653**: `on_screenshot_requested()`
**Lines 654-658**: `on_reset_view_requested()`
**Lines 659-666**: `on_wireframe_toggled()`
**Lines 667-674**: `on_background_color_changed()`
**Lines 675-682**: `on_mesh_color_changed()`

### Signals to Emit

- `preview_generated` - After successful preview generation
- `viewer_visibility_changed` - When viewer toggled on/off
- `realtime_mode_changed` - When real-time updates toggled

---

## Module 2: `export_manager.py` (~150 lines)

**Responsibility**: Handle all export operations (screenshots, 3D models, CSV configurations).

### Classes

```python
class ExportManager:
    """
    Manages export operations for screenshots, 3D models, and CSV configurations.
    """

    def __init__(self, parent_window, viewer_manager, config_builder)
    def export_screenshot(filepath: Optional[str] = None) -> bool
    def export_3d_model(format_type: str) -> bool
    def export_csv() -> bool
    def _get_save_filepath(title: str, default_name: str, file_filter: str) -> Optional[str]
    def _show_export_success(filepath: str, export_type: str) -> None
    def _show_export_error(error_msg: str, export_type: str) -> None
```

### Methods to Extract from main_ui.py

**Lines 683-705**: `on_export_screenshot()`
**Lines 706-749**: `on_export_3d_model()`
**Lines 1142-1176**: `on_export_csv()`

### Integration Points

- Viewer manager: Gets current viewer widget for screenshot/model export
- Config builder: Gets full configuration for CSV export
- Parent window: Shows success/error dialogs

---

## Module 3: `preferences_ui_manager.py` (~100 lines)

**Responsibility**: Load, save, and apply user preferences to UI components.

### Classes

```python
class PreferencesUIManager:
    """
    Manages loading and saving of user preferences for UI state.
    Separate from core.user_preferences_manager which handles file I/O.
    """

    def __init__(self, parent_window, preferences_manager)
    def load_all_preferences() -> None
    def save_all_preferences() -> None
    def load_window_geometry() -> None
    def load_splitter_positions() -> None
    def load_viewer_visibility() -> None
    def save_window_geometry() -> None
    def save_splitter_positions() -> None
    def save_viewer_state() -> None
    def show_preferences_dialog() -> None
    def apply_theme_preferences() -> None
    def _set_bg_combo_from_color(color: str) -> None
    def _set_mesh_combo_from_color(color: str) -> None
```

### Methods to Extract from main_ui.py

**Lines 443-486**: `load_preferences()`
**Lines 513-525**: `_set_bg_combo_from_color()`
**Lines 526-537**: `_set_mesh_combo_from_color()`
**Lines 538-565**: `save_preferences()`
**Lines 1270-1299**: `show_preferences_dialog()`
**Lines 1308-1329**: `on_theme_changed()`

### Integration Points

- Uses `core.user_preferences_manager` for file operations
- Communicates with viewer_manager for viewer-specific preferences
- Updates parent window geometry, splitter sizes, etc.

---

## Module 4: `config_builder.py` (~100 lines)

**Responsibility**: Assemble complete stair configuration from all UI tabs.

### Classes

```python
class ConfigBuilder:
    """
    Builds complete stair configuration from UI tab inputs.
    Handles configuration import/export and validation.
    """

    def __init__(self, parent_window)
    def get_full_configuration() -> Dict[str, Any]
    def import_csv_configuration() -> None
    def apply_imported_configuration(config: Dict[str, Any]) -> None
    def _apply_component_settings(component_settings: Dict) -> None
    def _get_basic_parameters() -> Dict
    def _get_handrail_configuration() -> Dict
    def _get_pickets_configuration() -> Dict
    def _get_advanced_settings() -> Dict
```

### Methods to Extract from main_ui.py

**Lines 1048-1075**: `get_full_configuration()`
**Lines 1177-1224**: `on_import_csv()`
**Lines 1225-1263**: `apply_imported_configuration()`
**Lines 1264-1269**: `_apply_component_settings()`

### Integration Points

- Queries all parameter tabs (basic, handrail, pickets, advanced)
- Used by viewer_manager for generating previews
- Used by export_manager for CSV export

---

## Module 5: `main_ui.py` (Refactored, ~800 lines)

**Responsibility**: Main window coordination, tab management, menu setup, status bar.

### What Remains in main_ui.py

```python
class SpiralStairUI(QMainWindow):
    """
    Main application window - coordinates managers and UI components.
    """

    # Core setup (lines 99-155)
    def __init__(self)

    # UI construction (lines 179-248)
    def create_existing_ui_panel()
    def create_bottom_bar()
    def setup_ui()
    def setup_tab_components()
    def setup_menu()
    def setup_status_bar()

    # Tab signal connections (lines 307-323, 863-888)
    def connect_viewer_signals()
    def connect_tab_signals()

    # Tab event handlers (lines 889-904, 935-951, 977-989, 1035-1047)
    def on_parameters_changed()
    def on_component_visibility_changed()
    def on_tab_changed()
    def on_mock_mode_changed()
    def on_ibc_compliance_changed()
    def on_generation_requested()

    # Application lifecycle (lines 566-571, 572-620, 996-1034)
    def closeEvent()
    def on_reset_all_defaults()

    # Logo and status updates (lines 952-976, 990-995, 1330-1349, 1350-1357)
    def update_logo()
    def forward_status_to_advanced_tab()
    def on_connection_status_changed()
    def on_status_bar_icons_changed()

    # Manager instances
    self.viewer_manager: ViewerManager
    self.export_manager: ExportManager
    self.preferences_ui_manager: PreferencesUIManager
    self.config_builder: ConfigBuilder
```

### New Pattern - Delegating to Managers

```python
# OLD (current):
def on_view_changed(self, view):
    self._ensure_viewer_initialized()
    self.viewer_widget.set_view(view)

# NEW (refactored):
def on_view_changed(self, view):
    self.viewer_manager.set_view(view)
```

---

## Implementation Steps

### Phase 1: Create Manager Stubs (30 minutes)

1. Create `core/UI/managers/` directory
2. Create `__init__.py` in managers/
3. Create 4 stub files with class definitions and empty methods
4. Import stubs in `main_ui.py` - ensure no errors

**Validation**: Application launches successfully with stubs

### Phase 2: Extract ViewerManager (1 hour)

1. Copy viewer-related methods to `viewer_manager.py`
2. Update method signatures (add `self` references to parent window)
3. Replace direct calls in `main_ui.py` with `self.viewer_manager.method()`
4. Test viewer initialization, updates, and controls

**Validation**: All viewer operations work identically

### Phase 3: Extract ExportManager (45 minutes)

1. Copy export methods to `export_manager.py`
2. Update to use `self.viewer_manager` for viewer access
3. Update menu actions to call `self.export_manager.method()`
4. Test screenshot export, 3D model export, CSV export

**Validation**: All export operations work identically

### Phase 4: Extract PreferencesUIManager (45 minutes)

1. Copy preferences methods to `preferences_ui_manager.py`
2. Update load/save to coordinate with managers
3. Replace calls in `main_ui.py`
4. Test preferences loading at startup, saving at exit

**Validation**: Preferences persist correctly across sessions

### Phase 5: Extract ConfigBuilder (45 minutes)

1. Copy configuration methods to `config_builder.py`
2. Update tab queries to work from config_builder
3. Replace calls in viewer_manager and export_manager
4. Test configuration assembly and CSV import

**Validation**: Configuration correctly assembled from all tabs

### Phase 6: Cleanup and Testing (30 minutes)

1. Remove extracted methods from `main_ui.py`
2. Add comprehensive docstrings to all new modules
3. Update imports and references
4. Run full application test suite
5. Test all features end-to-end

**Validation**: Line count reduced, all features working

---

## Testing Checklist

After refactoring, verify:

- [ ] Application launches successfully
- [ ] Default preview generates on startup
- [ ] Manual Refresh button works
- [ ] Real-time updates toggle works
- [ ] Viewer visibility toggle works
- [ ] View presets (Top, Front, Isometric) work
- [ ] Material presets work
- [ ] Lighting presets work
- [ ] Wireframe mode toggle works
- [ ] Background color changes work
- [ ] Mesh color changes work
- [ ] Screenshot export works (PNG, JPEG)
- [ ] 3D model export works (STL, OBJ, PLY)
- [ ] CSV export works
- [ ] CSV import works
- [ ] Component visibility toggles trigger immediate update
- [ ] Parameter changes trigger real-time updates (when enabled)
- [ ] Preferences persist across sessions (window size, viewer options)
- [ ] Theme changes apply correctly
- [ ] Reset all defaults works

---

## File Size Summary

**Before Refactoring**:
- `main_ui.py`: 1,398 lines ❌ (too large)

**After Refactoring**:
- `main_ui.py`: ~800 lines ✅
- `viewer_manager.py`: ~250 lines ✅
- `export_manager.py`: ~150 lines ✅
- `preferences_ui_manager.py`: ~100 lines ✅
- `config_builder.py`: ~100 lines ✅

**Total**: 1,400 lines (preserved functionality, improved maintainability)

---

## Benefits

1. **Maintainability**: Smaller, focused modules easier to understand
2. **Testability**: Each manager can be unit tested independently
3. **Reusability**: Managers could be reused in other UI contexts
4. **Single Responsibility**: Each module has one clear purpose
5. **Reduced Complexity**: Easier to onboard new developers
6. **Merge Conflict Reduction**: Changes less likely to conflict
7. **Compliance**: Meets project file size requirements

---

## Risks and Mitigations

### Risk 1: Breaking existing functionality
**Mitigation**: Extract one manager at a time, test thoroughly after each extraction

### Risk 2: Circular dependencies
**Mitigation**: Managers should depend on main_ui (parent window), not each other directly

### Risk 3: Signal/slot connections breaking
**Mitigation**: Maintain same signal names, use manager methods as connection targets

### Risk 4: Testing overhead
**Mitigation**: Follow checklist methodically, use version control to rollback if needed

---

## Future Enhancements (Post-Refactoring)

Once refactored, these improvements become easier:

1. **Async Export**: Move export operations to background threads
2. **Export Progress**: Show progress bars for large model exports
3. **Batch Export**: Export multiple formats simultaneously
4. **Viewer Presets**: Save custom viewer configurations
5. **Configuration Templates**: Save/load common stair configurations
6. **Unit Tests**: Add pytest tests for each manager

---

## Notes for AI Assistant

**When implementing this refactoring:**

1. **DO NOT delete any functionality** - only move it
2. **Preserve exact method signatures** initially - refactor signatures later
3. **Test after each manager extraction** - don't extract all at once
4. **Use descriptive commit messages** - e.g., "refactor: extract ViewerManager from main_ui"
5. **Keep imports minimal** - avoid circular dependencies
6. **Document manager dependencies** in each module's docstring
7. **Maintain signal/slot patterns** - managers can emit signals too
8. **Follow existing code style** - match indentation, naming conventions

**Key Architecture Pattern:**

```
main_ui.py (Coordinator)
    ↓
managers/ (Specialists)
    ↓
core components (orchestrator, visualizer_interface, etc.)
```

Managers are **owned by** and **report to** main_ui, but handle their domain logic independently.

---

**End of Refactoring Plan**
