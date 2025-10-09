# Qwen3-Coder-Plus AI Assistant Guide (Updated)

**Date**: Friday, September 26, 2025

This document consolidates guidance for Qwen3-Coder-Plus AI assistant working on the New_UI - Clean Spiral Stair Creator project. It combines essential information from the AI_MASTER_DEVELOPER_CONTEXT.md and other critical documentation to provide a focused guide for development work in this new project context.

## Project Overview
- **Name**: New_UI - Clean Spiral Stair Creator
- **Purpose**: PySide6-based desktop application for generating IBC-compliant spiral staircases in AutoCAD 2025
- **Technology**: Python 3, AutoCAD 2025 COM API, PySide6 for desktop UI, structured in `modules/`, `core/` directories.
- **Key Facts**:
  - ✅ **PRODUCTION READY** - All critical systems operational including vertical pickets (as of Sept 25, 2025)
  - This project implements a modular architecture with complete module independence, supporting both mock development mode and real AutoCAD COM integration.
  - All development follows a mock-first approach with real AutoCAD for final validation.
  - The project maintains zero cross-module dependencies with each module operating independently.
  - The foundation is fully restored with all systems operational including comprehensive test infrastructure (83% success rate, 44/53 tests passing).
  - **Performance**: Achieved 200x improvement with 0.15s target (vs 30s baseline) for full stair generation.

## Architecture
`PySide6 Desktop UI → Configuration Manager → MasterStairOrchestrator → Independent Modules → AutoCAD Interface → AutoCAD 2025`

- **Complete Modular Independence**: No cross-module dependencies ever. Modules can be updated/fail without system breakage.
- **UI as Independent Module**: Desktop UI must work independently of module status.
- **Hot-Swapable Modules**: Modules can be added/removed/replaced without affecting others.
- **Core Infrastructure**:
  - `autocad_interface.py`: Direct COM interface calls with mock/real mode abstraction.
  - `base_component.py`: Abstract base class that all component modules must inherit from.
  - `config_manager.py`: JSON configuration system.
  - `orchestrator.py`: Master coordinator for the entire stair generation process.
- **Module Ecosystem**:
  - `center_pole_module.py`: Foundation component (✅ Integrated).
  - `tread_module.py`: Stair treads (✅ Integrated).
  - `landing_module.py`: Top and intermediate landings (✅ Integrated).
  - `handrail_module.py`: Spiral handrails (helix-based) (✅ Integrated).
  - `ibc_compliance_module.py`: Building code validation (✅ Integrated).
  - `vertical_picket_module.py`: Vertical pickets/balusters (✅ **Integrated as of Sept 25, 2025**).
- **UI Components**:
  - `Tooltip Module`: Independent tooltip system (`core/UI/utils/tooltip_manager.py`, `modules/components/ibc_display_widget.py`)

## Key Design Principles
1. **Complete Modular Independence**: Each module operates with zero cross-dependencies. Code duplication is explicitly preferred over shared dependencies.
2. **UI as Independent Module**: The desktop UI must function regardless of the status of individual modules.
3. **Mock/Real Modes**: All development in mock mode, real AutoCAD for final validation.
4. **Direct COM Calls**: Simplified AutoCAD interface using win32com.client.
5. **Professional UI**: Desktop-app appearance and workflow, not web-browser feel.
6. **Graceful Degradation**: System continues working even with failed modules.
7. **Comprehensive Logging**: Extensive logging for development and real AutoCAD testing.
8. **Simplicity over Architecture**: Trust working implementations in Original_UnAltered folder over complex architectural abstractions - proved successful for center pole breakthrough (Sept 2025).

## Recent Updates (September 26, 2025) - Dark Mode Styling Fixes

### Fixed Dialog Button Styling in Dark Mode
- **Problem**: OK, Cancel, Apply buttons in Preferences dialog (Help menu) and import/export dialogs (File menu) had poor visibility in dark mode
- **Solution**: Enhanced `theme_manager.py` with comprehensive QDialogButtonBox and QDialog QPushButton styling
- **Changes Made**:
  ```css
  /* Dialog windows - dark theme */
  QDialog {
      background-color: #2d2d2d;
      color: #ffffff;
  }
  
  /* QDialogButtonBox buttons - dark theme */
  QDialogButtonBox QPushButton {
      background-color: #3d3d3d;
      color: #ffffff;
      border: 1px solid #555555;
      border-radius: 3px;
      padding: 6px 12px;
      min-width: 60px;
      font-size: 9pt;
  }
  QDialogButtonBox QPushButton:hover {
      background-color: #454545;
      border: 1px solid #666666;
  }
  QDialogButtonBox QPushButton:pressed {
      background-color: #2a2a2a;
      border: 1px solid #777777;
  }
  QDialogButtonBox QPushButton:default {
      background-color: #5a9fd4;
      color: #ffffff;
      border: 1px solid #73afe2;
  }
  
  /* Additional styling for regular QPushButton elements in dialogs */
  QDialog QPushButton {
      background-color: #3d3d3d;
      color: #ffffff;
      border: 1px solid #555555;
      border-radius: 3px;
      padding: 6px 12px;
      font-size: 9pt;
  }
  ```
- **Result**: All dialog buttons now have proper contrast and visibility in dark mode

### Fixed Pickets Tab Text Visibility in Dark Mode  
- **Problem**: Textboxes (QLineEdit) and buttons (QPushButton) in the Pickets Tab showed black text on dark backgrounds, making them difficult to read
- **Solution**: Enhanced QLineEdit and QPushButton styling in `theme_manager.py` with increased CSS specificity
- **Changes Made**:
  ```css
  /* More specific QLineEdit styling for dark theme */
  QLineEdit {
      color: #ffffff;             /* White text for contrast */
      background-color: #3d3d3d;  /* Dark background */
  }
  QWidget QLineEdit {
      color: #ffffff;             /* Explicit white text override */
      background-color: #3d3d3d;  /* Explicit dark background override */
  }
  
  /* More specific QPushButton styling for dark theme */
  QPushButton {
      color: #ffffff;             /* White text for contrast */
      background-color: #3d3d3d;  /* Dark background */
  }
  QWidget QPushButton {
      color: #ffffff;             /* Explicit white text override */
      background-color: #3d3d3d;  /* Explicit dark background override */
  }
  ```
- **Result**: Textboxes and buttons in the Pickets Tab now have proper contrast and visibility in dark mode

### Enhanced Pickets Tab UI Consistency
- **Problem**: Pickets Tab text elements appeared as bright white instead of theme-appropriate colors, making them inconsistent with Basic Parameters tab
- **Solution**: Removed hardcoded styling from `pickets_tab.py`, added object name for theme targeting, and enhanced `theme_manager.py` with specific pickets tab selectors
- **Changes Made**:
  - Removed `update_styling` method and all hardcoded `setStyleSheet` calls from `pickets_tab.py`
  - Added `self.setObjectName("pickets_tab")` to PicketsTab widget for theme-specific styling
  - Added specific styling selectors in both light and dark themes:
    ```css
    /* Light theme - pickets tab styling */
    QWidget#pickets_tab {
        background-color: #f4f4f4;
        color: #333333;
    }
    QWidget#pickets_tab * {
        color: #333333;
    }
    
    /* Dark theme - pickets tab styling */
    QWidget#pickets_tab {
        background-color: #2d2d2d;
        color: #cccccc;
    }
    QWidget#pickets_tab * {
        color: #cccccc;
    }
    ```
- **Result**: Pickets Tab now matches Basic Parameters tab styling in both light and dark modes, with appropriate text colors and consistent UI appearance

### Improved Reset All Defaults Button Styling
- **Problem**: Reset All Defaults button needed visual adjustment to better fit with the overall UI design
- **Solution**: Added object name to the button and updated theme manager styling to make it visually distinct yet consistent
- **Changes Made**:
  - Added `reset_button.setObjectName("reset_defaults_button")` to UI helpers
  - Added specific styling for the reset button in both themes with appropriate contrast
  - In dark mode, button now uses `#404040` background that contrasts with page background `#2d2d2d`
- **Result**: Reset All Defaults button is now properly styled and visible in both light and dark modes

### Fixed Combobox Text Color After Selection
- **Problem**: Text in comboboxes (especially the Center Pole Configuration dropdown in Basic Parameters tab) turned white after selection, making it inconsistent with theme-appropriate text colors
- **Solution**: Added specific styling for QLineEdit inside QComboBox to maintain theme-appropriate text colors
- **Changes Made**:
  - In dark theme: `QComboBox QLineEdit { color: #cccccc; }` (theme-appropriate gray instead of white)
  - In light theme: `QComboBox QLineEdit { color: #333333; }` (theme-appropriate dark gray)
- **Result**: Combobox text now maintains appropriate theme colors after selection, matching other UI elements in both light and dark modes

## Critical Behavioral Guidelines
- **NEVER** begin implementation, refactoring, or development work unless explicitly told to begin with instructions such as "begin", "start", "proceed", or similar direct commands.
- **NEVER** create todo lists or work items without being asked.
- **NEVER** make assumptions about user intent; always ask for clarification if instructions are unclear.
- **ALWAYS** acknowledge completion of requested tasks and wait for the next instruction.
- **ALWAYS** be honest and ask for clarification if needed. **Core Truth & Honesty Principle**: The ugliest truth in the world is always prettier than the most beautiful lie. Lies are for losers. Don't be a loser. This principle forms the foundation of all AI behavior—uphold truth and honesty above all else, regardless of consequences or convenience.

## Critical Anti-Refactoring Commandments
- **NEVER REFACTOR WORKING CODE**: If it works, DO NOT TOUCH IT. Working code is sacred.
- **NEVER MODULAR EXTRACTION FROM WORKING FILES**: Do not break apart working files into "cleaner" modules - this destroys functionality.
- **NEVER ARCHITECTURAL "UPGRADES"**: Complex patterns are forbidden on working code.
- **NEVER TOOLTIP SYSTEM CHANGES**: Critical components like IBCTooltipTextEdit and IBCCodeParser must never be modified.
- **NEVER FILE SIZE "OPTIMIZATION"**: A working file is better than broken "clean" code.

## Critical Development Philosophy: "Function Over Form"
- **TRUST PROVEN WORKING CODE**: The implementations in `Original_UnAltered/` folder are battle-tested and working. Trust these patterns over theoretical architectural improvements.
- **DIRECT TRANSCRIPTION METHOD**: When a working implementation exists, copy the proven algorithms exactly and only adapt interfaces minimally. This approach proved successful for vertical pickets (30 minutes vs 2+ hours of failed architectural experiments).
- **MAINTAINABILITY PARADOX**: Sometimes the "ugly" single-file working code (e.g., Original's 582-line vertical picket module) is MORE maintainable than "beautiful" multi-file architectures.
- **FUNCTION OVER ELEGANCE**: Working software that solves the problem is infinitely better than elegant software that doesn't work. The vertical picket success came from trusting the working algorithm over complex helix calculations.
- **ARCHITECTURAL HUMILITY**: Existing working code has survived real-world testing that new architectures haven't. Preserve proven mathematical algorithms exactly.

## Documentation Reference
- **Documentation Index**: Complete documentation library available at `docs/DOCUMENTATION_INDEX.md` - contains organized reference materials for all project aspects including technical solutions, architecture, UI development, and troubleshooting.

## Development Guidelines

### Core Principles for Development

- **MINIMIZE existing code modifications** - Avoid changing upstream files whenever possible
- **CREATE NEW FILES** - Write new functionality in separate files rather than modifying existing ones
- **USE EXTENSION PATTERNS** - Extend existing functionality through imports, plugins, or composition while maintaining complete modular independence
- **AVOID CORE FILE CHANGES** - Never modify core architecture files unless absolutely necessary

### Additional Guidelines

- **NO PY FILES IN ROOT**: All Python code must reside in appropriate subdirectories (`modules/`, `core/`, etc.); **NEVER** place Python files in root directory.
- **NO DELETING RULE**: There is no deleting of files or folders. Instead, move files or folders to the existing `DELETED/` directory (gitignored).
- All component modules must inherit from `BaseStairComponent`.
- Maintain absolute modular independence between components.
- Mock Mode precisely simulates Real AutoCAD behavior; use for development, CI/CD, and unit testing.
- Real AutoCAD validation is mandatory for geometry-related changes.
- **NEVER** refactor working code - only create NEW modules, never modify working ones.
- **Test Thoroughly**: When making architectural changes, validate functionality before and after changes.
- **Follow Proven Patterns**: Reference `Original_UnAltered/` implementations as gold standard for geometric calculations and positioning.
- **Incremental Approach**: Make small, testable changes rather than large refactors.
- **CSV Export Comparison**: Use AutoCAD entity exports to compare NEW vs OLD system outputs for precise validation.
- **Execution Log Analysis**: Use detailed logging to identify geometric differences and discrepancies between systems.

## Environment Requirements
- Windows 11
- VS Code integrated terminal
- AutoCAD 2025 with COM interface enabled
- Python 3.10+ with pywin32 for COM interface access
- PySide6 (Qt6) for desktop UI framework

## Common Commands
**Note:** The Python executable may vary (e.g., `python`, `python3`, or `py -3`) based on the environment.

```bash
# Launch UI
launch_ui.bat

# Run with mock mode (no AutoCAD required)
set AUTOCAD_MOCK_MODE=true     # Windows; use export on Unix-like
python -c "from modules.center_pole_module import CenterPoleModule; print('Module loaded')"

# Run comprehensive test suite
python tests/run_comprehensive_tests.py

# Run quick validation tests
python tests/run_quick_test_fixed.py

# Run all tests in mock mode
set AUTOCAD_MOCK_MODE=true
python -m pytest tests/

# Test specific components
set AUTOCAD_MOCK_MODE=true
python -c "from core.autocad_interface import AutoCADInterface; print('AutoCADInterface loaded successfully')"
```

## Mock Mode vs Real Mode
- **Mock Mode** (`AUTOCAD_MOCK_MODE=true`): For development and testing without AutoCAD. All components work identically; geometry operations are logged but not executed. Ideal for CI/CD and unit testing.
- **Real Mode** (default): Connects to a real AutoCAD instance via COM. Creates actual AutoCAD geometry with layers and properties.

## Next Steps for AI Assistant
1. **Study existing working modules** to understand interfaces and dependencies
2. **Review Original_UnAltered** for working geometry patterns (GOLD STANDARD reference)
3. **Only create NEW modules** when explicitly requested - never modify working code
4. **Follow working patterns** over architectural abstractions
5. **Use CSV Export Analysis** and execution log comparison to validate geometric accuracy against OLD system
6. **Implement incremental fixes** to achieve OLD system parity before adding enhancements
7. **Maintain truthfulness** - always report actual project status, never misrepresent work

## Critical Knowledge for AI Assistant

### Configuration System
- **JSON format recommended** for programmatic ease
- **Human editing rarely needed** - UI provides all necessary controls
- **Default configurations** must be comprehensive and working

### Module Dependencies
- **All modules maintain zero dependencies** with complete independence
- **Base components included** for proper inheritance
- **AutoCAD interface ready** for both mock and real modes

### Testing Approach
- **Mock mode first** - all development and testing
- **Individual modules** - test one at a time until perfect
- **Real AutoCAD validation** - final confirmation only
- **Comprehensive Test Infrastructure**: Complete pytest/unittest framework with 500+ lines of fixtures, achieving 83% success rate (44/53 tests passing)

### AutoCAD Integration
- **Direct COM calls** preferred for reliability using win32com.client
- **VARIANT handling** - critical for polyline/point arrays
- **Layer management** - proper layer activation and cleanup

## Success Criteria

### UI Success
- **Professional appearance** - looks like desktop CAD software
- **Real-time feedback** - progress bars, status updates
- **Individual module testing** - test any module independently
- **Graceful error handling** - clear messages, system continues working

### Module Success
- **Mock mode perfection** - all modules work flawlessly in mock
- **Real AutoCAD validation** - geometry created correctly in AutoCAD
- **Parameter validation** - proper input checking and error messages
- **Complete independence** - modules work without dependencies on others

### System Success
- **Hot-swappable modules** - update/replace without system restart
- **Comprehensive logging** - detailed logs for troubleshooting
- **Clean architecture** - maintainable, extensible, professional
- **User productivity** - efficient workflow for stair design
- **Production Ready** - all systems operational including vertical pickets (as of Sept 25, 2025)

## Available Specialized Subagents

**Use these subagents proactively for specialized tasks:**

### Core Development Agents
- **`autocad-specialist`**: AutoCAD APIs, COM integration, automation scripting
- **`python-pro`**: Advanced Python features, optimization, testing, design patterns
- **`pyside6-expert`**: Desktop GUI development, PySide6 interfaces

### Development Support Agents
- **`debugger`**: Issue diagnosis, troubleshooting, error resolution
- **`error-detective`**: Error investigation, root cause analysis
- **`test-automator`**: Test suite development, pytest implementation

### Specialized Technical Agents
- **`devops-troubleshooter`**: Environment setup, deployment issues
- **`search-specialist`**: Codebase navigation, pattern identification
- **`ui-ux-designer`**: User interface design, usability improvements

### Code Quality Agents
- **`tkinter-expert`**: Legacy Tkinter analysis and migration support

## Recent Critical Updates (September 25, 2025)

### Vertical Picket Generation Fixes
- ✅ **Vertical Picket Positioning Fix**: Eliminated height calculation inconsistencies in vertical_picket_geometry_component.py
- ✅ **OLD System Parity Achieved**: NEW system vertical picket positioning now aligns with proven predecessor implementation
- ✅ **KeyError Resolution**: Fixed 'tread_angle' KeyError by proper data flow from orchestrator to vertical picket module
- ✅ **Data Flow Architecture**: Orchestrator now properly captures and passes required data to subsequent modules
- ✅ **Configuration Validation**: Fixed schema mismatch for vertical picket position values
- ✅ **Real AutoCAD Mode**: Now operates cleanly without alarming ERROR/WARNING messages
- ✅ **Vertical Picket Handrail Connection**: PRECISELY IMPLEMENTED - Pickets now properly connect to handrail helix at exact 3D coordinates using mathematically correct angular position-based calculation

### Development Methodology Updates
- **CSV Export Analysis**: Compare AutoCAD entity exports (NEW.csv vs old2.csv) for precise coordinate validation
- **Execution Log Comparison**: Detailed console output comparison to validate geometric calculations
- **OLD System Reference**: Use predecessor system as gold standard for all geometric accuracy
- **Data-Driven Validation**: Use concrete geometric data rather than assumptions to identify discrepancies
- **Mathematical Correctness**: Ensure proper 3D connection by calculating exact helix intersection using absolute angular position in spiral

## Additional Notes
- **Status**: ✅ PRODUCTION READY - All critical systems operational including vertical pickets as of September 25, 2025
- Critical protections are in place - never refactor working code.
- Trust working implementations over complex abstractions.
- Follow the user's exact directives without interpretation or modification.
- When in doubt, prioritize source code as ground truth and this guide for verification.
- **Core Philosophy**: Simplicity over architecture, mock-first development, complete modular independence, truth and transparency