# VISUALIZER Project Recovery Plan

**Date Created**: October 9, 2025
**Status**: Recovery Phase - Addressing Implementation Issues
**Priority**: Critical Path to Basic Functionality

---

## Background

### Original Intent
The VISUALIZER project was intended to be an **exact replica of the UI** found in the `OriginalApp/` reference folder. The goal was to create a standalone 3D visualization system for custom aluminum spiral staircases that mimics the proven interface design.

### Current Situation
During development last night using a lesser AI assistant, the implementation of `docs/visualizer_part1.md` and `docs/visualizer_part2.md` resulted in significant deviations from the original plan:

1. **UI Structure Divergence**: The current implementation does not match the OriginalApp reference UI
2. **Launch Complexity**: Multiple batch files exist when only one unified launcher was intended
3. **Critical Functionality Broken**: Import errors, configuration system failures, UI integration issues
4. **Over-Engineering**: Implementation went beyond intended scope before basic functionality was proven

### Assessment Status
A comprehensive system analysis has been completed, documented in:
- `VISUALIZER_SYSTEM_ISSUES_REPORT.md` - Full technical assessment
- `ISSUES_PRIORITY_REPORT.md` - Prioritized fix list

---

## Recovery Strategy

### Phase 1: Fix Critical Blockers (CURRENT PHASE)
**Objective**: Restore basic application startup and core functionality

**Priority Order**:
1. **Fix Import Error in Launch Scripts**
   - Location: `scripts/launch_dual_mode.py`, line 21
   - Issue: `ImportError: cannot import name 'setup_logging' from 'core.logging_config'`
   - Fix: Change to `from core.logging_config import get_logger`
   - Impact: Blocks all application startup attempts

2. **Fix UnifiedConfigManager KeyError**
   - Location: `core/unified_config_manager.py`, line 250
   - Issue: `KeyError: 'metadata'` - missing metadata section in config
   - Fix: Add proper metadata handling and schema compatibility
   - Impact: Prevents configuration system from functioning

3. **Fix QtInteractor Plotter Attribute Error**
   - Location: `core/visualizer_interface.py`, line 538
   - Issue: `'QtInteractor' object has no attribute named 'plotter'`
   - Fix: Correct pyvistaqt integration API usage
   - Impact: UI cannot embed 3D visualization widget

**Success Criteria for Phase 1**:
- Application launches without import errors
- Configuration system loads and saves successfully
- UI initializes without crashes (even if 3D viewer is disabled)

---

### Phase 2: UI Configuration Validation Only (NEXT)
**Objective**: Ensure UI functional for stair parameter input and validation - NO GRAPHICAL OUTPUT

**Focus Areas**:
1. **UI Structure Verification**
   - Compare current UI with `OriginalApp/` reference
   - Identify deviations from intended design
   - Document required alignment changes

2. **Input Field Functionality**
   - All stair configuration parameters accept user input
   - Validation logic works correctly for all fields
   - Error messages display properly for invalid inputs
   - Configuration can be saved/loaded from JSON files

3. **Tab Navigation and Layout**
   - All tabs accessible and functional
   - Layout matches OriginalApp reference design
   - No crashes during tab switching

4. **Configuration Validation Testing**
   - Test with valid stair configurations
   - Test with invalid/edge case inputs
   - Verify IBC compliance calculations display correctly
   - Confirm validation messages are clear and helpful

**Explicitly Out of Scope for Phase 2**:
- 3D visualization rendering
- CadQuery geometry generation
- PyVista display integration
- Screenshot/export functionality
- Dual-mode switching

**Success Criteria for Phase 2**:
- UI launches and displays all configuration tabs
- User can enter all stair parameters
- Validation logic catches invalid inputs
- Configuration saves/loads without errors
- UI layout matches OriginalApp reference design

---

### Phase 3: Incremental Feature Integration (FUTURE)
**Approach**: One component at a time with testing after each addition

**Planned Sequence** (to be refined):
1. Basic geometry calculation display (text output only)
2. Simple 2D preview sketches (if applicable from OriginalApp)
3. Basic 3D rendering with CadQuery (single component - center pole)
4. Progressive addition of 3D components (treads, handrail, etc.)
5. Material and lighting presets
6. Export functionality
7. Dual-mode integration (if needed)

**Key Principle**: Each feature addition must be tested and verified before proceeding to the next.

---

## Launcher Consolidation Plan

### Current State (Problematic)
Multiple batch files exist that can confuse end users:
- `launch_preview.bat`
- `launch_production.bat`
- `launch_dual_mode.bat`
- `scripts/launch_dual_mode.py`
- Other potential launcher files

### Target State
**Single unified launcher** with clear user flow:
- One primary batch file (e.g., `Launch_Visualizer.bat`)
- Simple mode selection if dual-mode is needed
- Clear error messages if dependencies missing
- Proper logging for troubleshooting

### Consolidation Tasks (After Phase 1 Complete)
1. Audit all existing launcher scripts
2. Determine which functionality is actually needed
3. Create single unified launcher
4. Move deprecated launchers to `DELETED/` folder
5. Update documentation to reference single launcher only

---

## Key Constraints and Principles

### Design Constraints
1. **UI Must Match OriginalApp Reference**: All deviations must be justified and approved
2. **No Python Files in Root Directory**: Maintain proper project structure
3. **Never Delete Files**: Move deprecated files to `DELETED/` folder
4. **Truthful Documentation**: All status updates must reflect actual state

### Development Principles
1. **Fix Critical Issues First**: No new features until blockers resolved
2. **One Step at a Time**: Verify each component works before proceeding
3. **Test Before Integration**: Unit test each module before combining
4. **Configuration Before Visualization**: Ensure data input works before rendering
5. **Reference OriginalApp for Truth**: When in doubt, check original implementation

---

## Open Questions to Resolve

### UI Design Questions
1. Does the OriginalApp UI use tabs or a different layout structure?
2. What specific input fields/controls exist in OriginalApp?
3. Are there any features in current implementation that should be removed to match OriginalApp?
4. Should dual-mode capability be retained or simplified?

### Technical Architecture Questions
1. Is the UnifiedConfigManager needed or can we simplify to base ConfigManager?
2. Should we maintain separate modules_preview or consolidate architecture?
3. What level of 3D visualization complexity is actually required?
4. Should PyVista integration be mandatory or optional feature?

### Scope Questions
1. Is 3D visualization the primary feature or secondary to configuration UI?
2. Should this remain as standalone VISUALIZER or integrate back with OriginalApp?
3. What export formats are actually needed (DWG, STL, screenshots)?
4. Is the dual-mode system (AutoCAD + Preview) still required?

---

## Progress Tracking

### Phase 1: Critical Blockers ✅ COMPLETE (October 9, 2025)
- [x] Fix launch script import error
- [x] Create mock autocad_interface.py for stub AutoCAD integration
- [x] Copy missing OriginalApp components (orchestrator, modules, csv_manager, utils)
- [x] Fix missing constant imports (DEFAULT_CENTER_POLE_SIZES)
- [x] Create simple_launch.py bypassing dual-mode complexity
- [x] Create Launch_Visualizer.bat for end users
- [x] Move obsolete batch files to DELETED/ folder
- [x] Verify application launches successfully ✅
- [x] Verify UI displays all tabs ✅

### Phase 2: UI Configuration Validation
- [ ] Compare UI with OriginalApp reference
- [ ] Document UI structure differences
- [ ] Implement required UI adjustments
- [ ] Test all input fields and validation
- [ ] Verify configuration save/load functionality
- [ ] Complete validation testing with valid/invalid inputs

### Phase 3: Incremental Integration
- [ ] To be defined after Phase 2 completion

---

## Decision Log

### Decision 001 (October 9, 2025)
**Issue**: Project has diverged from original OriginalApp UI design intent
**Decision**: Pause feature development, return to basics, match OriginalApp UI first
**Rationale**: Foundation must be correct before building additional features

### Decision 002 (October 9, 2025)
**Issue**: Multiple launcher files causing confusion
**Decision**: Consolidate to single launcher after Phase 1 fixes
**Rationale**: Simplify user experience and reduce support burden

### Decision 003 (October 9, 2025)
**Issue**: 3D visualization integration blocking basic functionality
**Decision**: Defer 3D rendering until Phase 3, focus on configuration UI first
**Rationale**: Configuration input is prerequisite for any visualization output

---

## Next Session Checklist

**Before Starting Work**:
1. Review this recovery plan document
2. Review ISSUES_PRIORITY_REPORT.md for current priority
3. Check OriginalApp/ folder for UI reference
4. Confirm which phase we're working on

**When Ready to Code**:
1. Address only the current phase objectives
2. Test each fix before moving to next issue
3. Update this document with progress
4. Document any new questions or blockers encountered

---

**Document Version**: 1.0
**Last Updated**: October 9, 2025
**Next Review**: After Phase 1 completion
