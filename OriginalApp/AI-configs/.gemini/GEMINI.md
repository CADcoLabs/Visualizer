# New_UI Project - Gemini Assistant Instructions

## Project Overview

**New_UI** is a PySide6-based desktop application for generating IBC-compliant spiral staircases in AutoCAD 2025. The project implements a modular architecture with complete module independence, supporting both mock development mode and real AutoCAD COM integration.

## Core Project Philosophy

- **Function Over Form**: Trust working, proven algorithms over theoretical architectural elegance. A simple, single-file implementation that works is superior to a complex, multi-file architecture that fails.
- **Simplicity over architecture** - Trust working implementations over complex abstractions. The center pole breakthrough came from reverting to proven simple patterns.
- **Mock-first development** - All development in mock mode, real AutoCAD for final validation.
- **Complete modular independence** - Zero cross-module dependencies. Failures are isolated.
- **Truth and transparency** - The ugliest truth is more desirable than the most beautiful lie. Absolute honesty is mandatory.

## Current Project Status

**Date**: September 26, 2025
**Status**: ✅ PRODUCTION READY - All 6 modules fully operational.
**Latest**: ✅ DYNAMIC PICKET HEIGHT (Sept 26, 2025) - Fixed cumulative error in vertical picket height calculation.
**Architecture**: PySide6 desktop UI with 6 integrated modules: center pole, treads, landing, handrail, **vertical pickets**, and IBC compliance.

### ✅ SYSTEM STATUS
- **Vertical Picket Module**: ✅ FULLY OPERATIONAL. Generates 120 IBC-compliant entities with optimal spacing automatically calculated. **Fixed critical bug with dynamic riser height calculation, ensuring stability for all stair configurations.**
- **Core Modules**: All 6 modules (center pole, treads, landing, handrail, vertical pickets, IBC compliance) are integrated and operational.
- **Test Coverage**: Comprehensive test infrastructure is operational with an 83% success rate (44/53 tests passing).
- **Performance**: All modules meet performance targets, with center pole generation at 0.15s (200x improvement).
- **Tooltip System**: Fully operational with JSON-based configuration (`config/tooltips.json`).

### ✅ Completed Components
- PySide6 UI framework with a modular tab architecture.
- **Integrated Modules**: Center Pole, Treads, Landing, Handrail, **Vertical Pickets**, and IBC Compliance.
- Mock/Real AutoCAD mode switching.
- Dark/Light theme compatibility with persistence via `QSettings`.
- CSV Import/Export functionality (File -> Import/Export CSV).
- Preferences Dialog (Help -> Preferences) for theme and IBC compliance monitoring settings.

### ✅ RECENT IMPROVEMENTS (Sept 26, 2025)
- **Vertical Picket Module Rebuilt**: Successfully abandoned a failed component-based architecture and rebuilt the module by directly transcribing the working algorithm from `Original_UnAltered`. This "Function Over Form" approach was completed in 30 minutes, proving a 582-line single file is more maintainable than a 476-line broken abstraction.
- **Architectural Principle Validated**: The success of the vertical picket module proves that trusting working code over architectural elegance is a core project principle.
- **Real AutoCAD Mode Stability**: Fixed configuration validation issues, schema mismatches, and error handling for a clean user experience in Real AutoCAD mode.

### 🚨 CRITICAL PROTECTIONS & GUIDELINES

#### ⛔ ANTI-REFACTORING COMMANDMENTS ⛔
1.  **NO "IMPROVEMENTS" TO WORKING SYSTEMS**: If it works, DO NOT TOUCH IT. Working code is sacred. The system is production-ready.
2.  **NO MODULAR EXTRACTION FROM WORKING FILES**: Do not break apart working files (e.g., `basic_parameters_tab.py`) into "cleaner" modules. This has destroyed functionality in the past.
3.  **NO ARCHITECTURAL "UPGRADES"**: Complex patterns are forbidden on working code. Trust simple, direct interface calls as proven by the vertical picket and center pole successes.
4.  **TOOLTIP MODULE IS COMPLETE**: The independent tooltip system (`CustomTooltipManager`, `tooltips.json`) is operational and must not be modified.
5.  **RESPECT FILE SIZE LIMITS**: `basic_parameters_tab.py` is at its limit (~780 lines). NO MORE CONTENT should be added. New features must be in separate, new files.

#### File Organization & Honesty
- **NO PYTHON FILES IN ROOT**: Use subdirectories (`core/`, `modules/`, `tests/`).
- **NO FILE DELETION**: Move unwanted files/folders to the `DELETED/` directory.
- **ABSOLUTE TRUTHFULNESS MANDATORY**: Be completely honest and truthful in all communications. Report the actual project status. The ugliest truth is always better than the most beautiful lie.

## Key Architecture Components

### UI Layer (`core/UI/`)
- **main_ui.py**: Primary UI orchestrator.
- **basic_parameters_tab.py**: Main parameter inputs. Uses `IBCDisplayWidget` for tooltips. **(AT FILE SIZE LIMIT)**.
- **generate_tab.py**: Generation controls, progress updates, and specification review.
- **utils/custom_tooltip_manager.py**: Manages loading tooltips from `config/tooltips.json`.

### Module Layer (`modules/`)
- **center_pole_module.py**: ✅ Integrated.
- **tread_module.py**: ✅ Integrated.
- **landing_module.py**: ✅ Integrated.
- **handrail_module.py**: ✅ Integrated.
- **vertical_picket_module.py**: ✅ Integrated.
- **ibc_compliance_module.py**: ✅ Integrated.

### Core Infrastructure (`core/`)
- **orchestrator.py**: MasterStairOrchestrator sequences module generation.
- **autocad_interface.py**: Mock/Real AutoCAD abstraction. The location of the "breakthrough" simple COM patterns.
- **base_component.py**: Abstract base class for all stair component modules.
- **config_manager.py**: Manages `config/default_config.json`.

## Critical Development Guidelines

### Core Principles for Development

- **MINIMIZE existing code modifications** - Avoid changing upstream files whenever possible
- **CREATE NEW FILES** - Write new functionality in separate files rather than modifying existing ones
- **USE EXTENSION PATTERNS** - Extend existing functionality through imports, plugins, or composition while maintaining complete modular independence
- **AVOID CORE FILE CHANGES** - Never modify core architecture files unless absolutely necessary

### Additional Guidelines

- **Reference `Original_UnAltered/`**: Study the working patterns in this directory before implementing any new code. It is the source of truth for reliable logic.
- **Test Incrementally**: Follow the mock-first, real-validate approach.
- **Keep NEW modules under 500 lines**. Do not break apart existing, working files to meet this goal.

## Launch & Test Commands

```bash
# Launch UI
launch_ui.bat

# Run comprehensive test suite
python tests/run_comprehensive_tests.py

# Run quick validation tests
python tests/run_quick_test_fixed.py

# Run core infrastructure tests
python tests/test_core_infrastructure_unittest.py
```

## Environment
- **Platform**: Windows 11
- **Python**: 3.10+
- **AutoCAD**: 2025 COM interface
- **UI Framework**: PySide6 (Qt6)
- **Shell**: Use Git Bash for any work involving real AutoCAD to avoid COM issues.