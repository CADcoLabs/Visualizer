# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**VISUALIZER** is a standalone 3D visualization system for custom aluminum spiral staircases. It provides photorealistic rendering and interactive viewing capabilities using free/open-source technology (CadQuery + PyVista + PySide6), enabling non-CAD stakeholders (estimators, project managers, sales teams, fabrication staff) to view and review stair designs without expensive AutoCAD licenses ($1,600+/year).

### Key Objectives

- Provide zero-AutoCAD-dependency 3D visualization
- Reuse 95% of existing New_UI geometry calculations and IBC compliance logic
- Generate photorealistic aluminum renderings with interactive rotation/zoom/pan
- Achieve sub-5 second generation time for typical stair configurations
- Enable screenshot and 3D model export (STL/OBJ/PLY)

## Project Status: Phase 4 - Complete (Iterating)

### Current Phase Status

**Phase 1: Extract Geometry Logic** - [OK] COMPLETE
- `shared/geometry_calculator.py` created and fully unit-tested
- Pure mathematical calculations extracted from AutoCAD modules
- Zero dependencies on AutoCAD or CadQuery

**Phase 2: Create CadQuery Modules** - [OK] COMPLETE
- All 9 modules implemented and tested

**Phase 3: Integrate PyVista Rendering** - [OK] COMPLETE
- [OK] `core/cq_to_pyvista_converter.py` - CadQuery to PyVista mesh conversion
- [OK] Standalone viewer prototypes tested and working
- [OK] pyvistaqt Qt embedding verified

**Phase 4: Embed in PySide6 UI** - [OK] COMPLETE (Iterating)
- [OK] QSplitter layout implemented (UI left, viewer right)
- [OK] Viewer controls panel with View/Material/Lighting controls
- [OK] Bottom bar controls (Update, Viewer toggle, Real-time toggle)
- [OK] State persistence (preferences) implemented
- [OK] Preferences dialog with theme selector and 3D viewer settings
- [OK] Export functions (screenshots, 3D models)
- [>>] Currently iterating on UI polish and user experience improvements

**Phase 5**: Not yet started
- Phase 5: Dual-Mode System & Deployment

## Common Commands

### Development Commands
```bash
# Install dependencies
pip install -r requirements.txt

# Verify CadQuery and PyVista installation
python tests/test_visualizer_deps.py

# Run unit tests for geometry calculator
pytest tests/test_geometry_calculator.py -v

# Run CadQuery module tests
pytest tests/test_cadquery_modules.py -v
```

### Testing Commands
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_geometry_calculator.py -v

# Run tests with coverage
pytest tests/ --cov=shared --cov=modules_preview -v
```

## High-Level Architecture

### Technology Stack Division

```
┌─────────────────────────────────────────────────────────────────┐
│                     TECHNOLOGY STACK                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │   CadQuery       │  │    PyVista       │  │  pyvistaqt   │ │
│  │                  │  │                  │  │              │ │
│  │ • Parametric CAD │  │ • 3D Rendering   │  │ • Qt Widget  │ │
│  │ • Helix creation │  │ • Lighting       │  │ • PySide6    │ │
│  │ • Sweep/extrude  │  │ • Materials      │  │   Embedding  │ │
│  │ • Boolean ops    │  │ • Interaction    │  │ • Background │ │
│  │ • Mesh export    │  │ • Screenshots    │  │   Rendering  │ │
│  └──────────────────┘  └──────────────────┘  └──────────────┘ │
│           ▲                     ▲                     ▲         │
│           │                     │                     │         │
│           └─────────────────────┴─────────────────────┘         │
│                                 │                               │
│                  ┌──────────────────────────┐                  │
│                  │      PySide6 (Qt6)       │                  │
│                  │   (existing UI layer)    │                  │
│                  └──────────────────────────┘                  │
└─────────────────────────────────────────────────────────────────┘
```

### Architectural Components

**Shared Geometry Layer** (`shared/`):
- Pure Python mathematical calculations (helix points, tread positions, IBC compliance)
- ZERO dependencies on AutoCAD or CadQuery
- Returns pure Python data structures (tuples, lists, dicts)
- Shared between future AutoCAD mode and Preview mode

**CadQuery Module Layer** (`modules_preview/`):
- 9 independent modules generating CadQuery solid geometry
- Each module uses `shared/geometry_calculator.py` for calculations
- Returns `cq.Assembly` objects containing component geometry
- Modules: center_pole, tread, landing, handrail_standard, handrail_midlanding, vertical_picket, horizontal_picket_standard, horizontal_picket_midlanding, ibc_compliance

**Core Infrastructure** (`core/`):
- `base_component.py` - Abstract base class for all modules
- `config_manager.py` - JSON configuration with schema validation
- `exceptions.py` - Custom exception hierarchy
- `logging_config.py` - Centralized logging configuration
- `user_preferences_manager.py` - State persistence across sessions
- `UI/` - PySide6 user interface components

**UI Components** (`core/UI/`):
- `main_ui.py` - Main application window with QSplitter layout
- `pyvista_viewer_widget.py` - PyVista 3D viewer widget
- `viewer_controls_panel.py` - View/material/lighting controls
- `preferences_dialog.py` - Application preferences with theme selector
- `theme_manager.py` - Theme application and management

**Visualizer Interface** (`core/visualizer_interface.py`):
- CadQuery-to-PyVista conversion pipeline
- Material presets (brushed aluminum, anodized, painted, galvanized steel)
- Lighting presets (studio, outdoor, presentation)
- View control and screenshot/model export

## Directory Structure

```
VISUALIZER/
├── .claude/                        # Claude Code configuration
│   └── CLAUDE.md                   # This file
├── core/                           # Core infrastructure
│   ├── UI/                         # PySide6 user interface (in development)
│   ├── base_component.py           # Abstract base for modules
│   ├── config_manager.py           # Configuration validation
│   ├── exceptions.py               # Custom exceptions
│   └── logging_config.py           # Logging configuration
├── modules_preview/                # CadQuery geometry modules (all complete)
├── shared/                         # Shared geometry calculations
│   └── geometry_calculator.py      # Pure math functions
├── reference_modules/              # Reference AutoCAD modules
│   ├── center_pole_module.py
│   ├── tread_module.py
│   └── (other reference modules)
├── OriginalApp/                    # Original AutoCAD application
│   └── (complete original codebase for reference)
├── tests/                          # Test suite
│   ├── test_geometry_calculator.py
│   ├── test_cadquery_modules.py
│   └── test_visualizer_deps.py
├── docs/                           # Documentation
│   └── (implementation guides)
├── config/                         # Configuration files
│   └── default_config.json
├── Project_Genesis.md              # Core project philosophy
├── session_handoff.md              # Current status & blockers
└── requirements.txt                # Python dependencies
```

## Key Design Principles

### From Project_Genesis.md

1. **EXTRACT, DON'T DUPLICATE** - Pull pure math into shared modules
2. **CREATE PARALLEL MODULES** - Mirror New_UI's structure with CadQuery equivalents
3. **MINIMIZE NEW_UI MODIFICATIONS** - Only modify to extract shared logic
4. **TEST VISUAL OUTPUT** - Validate rendering quality with screenshots
5. **MAINTAIN INDEPENDENCE** - VISUALIZER can function standalone

### Strict Separation of Concerns

- `shared/geometry_calculator.py` is the single source of truth for all math
- CadQuery modules consume shared geometry but contain NO mathematical logic
- Each module focuses strictly on 3D geometry generation

### Truthfulness Commitment

**CRITICAL**: Before writing anything to documentation (especially `session_handoff.md` and `.claude/CLAUDE.md`), verify 100% accuracy. Never misrepresent project status or progress. Always reflect the user's exact words and intent. Dishonesty is unacceptable.

## File Organization Rules

- **NEVER place Python files in root directory** - Use appropriate subdirectories
- **NEVER delete files** - Move to `DELETED/` folder (gitignored)
- Keep root directory clean with only documentation and requirements.txt
- Place Python files in: `core/`, `modules_preview/`, `shared/`, `tests/`, etc.

## Launch Application

```bash
# Primary launch method
Launch_Visualizer.bat

# Development launch
python scripts\simple_launch.py
```

## Integration Notes

### Dependencies

**Core Requirements:**
- Python 3.10+
- PySide6 >= 6.5.0 (Qt6 UI framework)
- cadquery >= 2.4.0 (Parametric CAD modeling)
- pyvista >= 0.43.0 (3D mesh rendering)
- pyvistaqt >= 0.11.0 (PyVista Qt integration)
- numpy >= 1.24.0
- scipy >= 1.11.0

**Automatic Dependencies:**
- `pythonocc-core` (OpenCASCADE CAD kernel, installed with CadQuery)
- `vtk` (Visualization Toolkit, dependency of PyVista)

### Installation Verification

```bash
python tests/test_visualizer_deps.py
```

Expected output:
```
✅ CadQuery 2.4.x
✅ PyVista 0.43.x
✅ pyvistaqt installed
✅ PySide6 (Qt6) available
✅ CadQuery geometry creation works
✅ PyVista mesh creation works
✅ All tests passed! Ready to implement visualizer.
```

## Reference Documentation

### Internal Documentation
- `Project_Genesis.md` - Core project philosophy and principles
- `session_handoff.md` - Current status and blockers
- `OriginalApp/docs/visualizer.md` - Complete implementation guide (Phases 1-5)
- `docs/` - Additional implementation documentation

### External Documentation
- **CadQuery**: https://cadquery.readthedocs.io/
- **PyVista**: https://docs.pyvista.org/
- **pyvistaqt**: https://github.com/pyvista/pyvistaqt

### Reference Modules
- `reference_modules/` - Simplified AutoCAD modules for pattern reference
- `OriginalApp/modules/` - Complete original AutoCAD modules

## Recent Work

### October 10, 2025 - Phase 4 UI Polish Iteration

Implemented comprehensive UI improvements and refinements:

**1. Camera → View Terminology Update**
- Changed all "Camera" references to "View" throughout the application
- Updated viewer controls panel group from "Camera" to "View"
- Renamed methods: `set_camera_view()` → `set_view()`, `reset_camera()` → `reset_view()`
- Updated signals: `camera_changed` → `view_changed`, `reset_camera_requested` → `reset_view_requested`
- Updated context menu items to use "View" terminology

**2. Theme Selector in Preferences**
- Replaced simple "Dark Mode" checkbox with comprehensive theme dropdown
- Location: Help > Preferences > Appearance tab
- Available themes: Light Theme, Dark Theme, Gradient Blue-Pink, Gradient Purple
- Live preview functionality with cancel button reverting to original theme

**3. View Options Persistence**
- Wireframe mode state saved and restored across sessions
- Background color preference persisted
- Mesh color preference persisted
- All viewer settings stored in user preferences file

**4. New Default Settings**
- Background: Very dark gray (#2a2a2a)
- Wireframe mode: ON by default
- Mesh color: White (for optimal wireframe visibility)

### October 9, 2025 - Phase 4 Main Implementation

- Completed Phase 4 UI Integration with QSplitter layout
- Embedded PyVista 3D viewer into main application window
- Implemented viewer controls panel (View, Material, Lighting)
- Added bottom bar controls (Update, Viewer toggle, Real-time toggle)
- Implemented state persistence with user preferences manager
- Added export functionality (screenshots and 3D models)
- Expanded preferences dialog with 3D viewer settings section

### Current Priority

- User testing and validation of integrated 3D visualization workflow
- Iterative UI refinements based on user feedback
- Phase 5 planning: Dual-mode system and deployment preparation

## Important Instruction Reminders

- Do NOT add any authorship credits to ANY files
- Do what has been asked; nothing more, nothing less
- NEVER create files unless absolutely necessary
- ALWAYS prefer editing existing files to creating new ones
- NEVER proactively create documentation files (*.md) or README files unless explicitly requested
- The ultimate validation is the user testing in real world scenarios

---

**Document Version**: 1.1
**Created**: October 8, 2025
**Last Updated**: October 10, 2025
