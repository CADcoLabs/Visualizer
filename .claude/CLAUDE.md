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

## Project Status: Phase 2 - In Progress

### Current Phase Status

**Phase 1: Extract Geometry Logic** - ✅ COMPLETE
- `shared/geometry_calculator.py` created and fully unit-tested
- Pure mathematical calculations extracted from AutoCAD modules
- Zero dependencies on AutoCAD or CadQuery

**Phase 2: Create CadQuery Modules** - 🟢 IN PROGRESS
- ✅ `modules_preview/center_pole_module_cq.py` - Implemented and tested
- ✅ `modules_preview/tread_module_cq.py` - Implemented and logic-tested (blocker resolved)
- ⏸️ 7 remaining modules ready to implement

**Recent Resolution**: The `tread_module_cq.py` blocker was resolved on October 8, 2025. The issue was a data structure mismatch (incorrect dictionary keys), not a CadQuery Assembly problem. Module has been fixed and logic-tested successfully.

**Phases 3-5**: Not yet started
- Phase 3: Integrate PyVista Rendering
- Phase 4: Embed in PySide6 UI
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
- `UI/` - PySide6 user interface components (future)

**Visualizer Interface** (future `core/visualizer_interface.py`):
- CadQuery-to-PyVista conversion pipeline
- Material presets (brushed aluminum, anodized, painted, galvanized steel)
- Lighting presets (studio, outdoor, presentation)
- Camera control and screenshot/model export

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
├── modules_preview/                # CadQuery geometry modules
│   ├── center_pole_module_cq.py    # ✅ Complete
│   ├── tread_module_cq.py          # 🔴 BLOCKED
│   └── (7 more modules pending)
├── shared/                         # Shared geometry calculations
│   └── geometry_calculator.py      # Pure math functions
├── reference_modules/              # Reference AutoCAD modules
│   ├── center_pole_module.py
│   ├── tread_module.py
│   └── (other reference modules)
├── OriginalApp/                    # Original AutoCAD application
│   └── (complete original codebase for reference)
├── tests/                          # Test suite
│   ├── test_geometry_calculator.py # ✅ Passing
│   ├── test_cadquery_modules.py    # 🔴 Failing (tread test)
│   └── test_visualizer_deps.py     # Dependency verification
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

## Working with CadQuery Modules

### Module Template Structure

All CadQuery modules follow this pattern:

```python
import cadquery as cq
from typing import Dict, Any
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry

class ComponentModuleCQ(BaseStairComponent):
    """CadQuery-based component generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate configuration parameters."""
        # Validation logic
        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """Generate CadQuery geometry."""
        # Use shared/geometry_calculator.py for calculations
        # Build CadQuery solids
        # Add to self.assembly
        return self.assembly

    def get_required_parameters(self) -> list:
        """Return list of required config keys."""
        return ['param1', 'param2']

    def cleanup(self) -> None:
        """Cleanup resources."""
        self.assembly = cq.Assembly()
```

### CadQuery Best Practices

**Helix Creation:**
```python
handrail = (
    cq.Workplane("XY")
    .helix(pitch=144, height=180, radius=36, angle=360)
    .circle(0.75)  # Tube radius
    .sweep()  # Sweep circle along helix
)
```

**Box/Cylinder Creation:**
```python
pole = cq.Workplane("XY").circle(3.0).extrude(120.0)
tread = cq.Workplane("XY").box(30, 10, 0.25)
```

**Assembly Usage:**
```python
assembly = cq.Assembly()
assembly.add(solid, name="component_name", color=cq.Color("silver"))
```

## Resolved Issues

### ✅ RESOLVED: tread_module_cq.py Data Structure Issue (October 8, 2025)

**Root Cause**: Data structure mismatch between `shared/geometry_calculator.py` and `tread_module_cq.py`

**Problem Details**:
- Module was accessing non-existent keys: `tread['center_point']`, `tread['rotation_angle']`, `tread['tread_number']`
- Actual keys returned: `z_position`, `start_angle_deg`, `end_angle_deg`, `index`, `is_mid_landing`, `riser_height`, `tread_angle_deg`
- Geometry calculator expects nested `basic_parameters` config, but test passed flat dictionary

**Solution Implemented**:
1. Added config normalization to handle both flat and nested formats
2. Updated module to use correct dictionary keys from geometry calculator
3. Calculate position (x, y, z) from `start_angle_deg`, `z_position`, and `outside_diameter`
4. Create individual CadQuery solids at calculated positions

**Verification**: Created `tests/test_tread_logic.py` - all tests pass without CadQuery dependency

**Status**: Module is ready for CadQuery integration testing once dependencies are installed

## Testing Strategy

### Unit Tests
- Geometry calculator functions (helix points, tread positions, IBC compliance)
- Individual CadQuery module validation and generation

### Integration Tests (Future)
- Full stair generation through orchestrator
- CadQuery Assembly completeness validation

### Visual Tests (Future)
- Off-screen rendering to validate screenshot generation
- Material and lighting preset verification
- Performance benchmarks (sub-5 second target)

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

## Development Workflow

### Current Priority

1. **RESOLVE BLOCKER**: Fix `tread_module_cq.py` Assembly issue
2. Implement remaining 7 CadQuery modules (landing, handrails, pickets)
3. Proceed to Phase 3: PyVista rendering integration
4. Phase 4: PySide6 UI embedding
5. Phase 5: Dual-mode system and deployment

### When Adding New Modules

1. Inherit from `BaseStairComponent`
2. Use `shared/geometry_calculator.py` for ALL mathematical calculations
3. Return `cq.Assembly` objects with named components
4. Add comprehensive error handling and cleanup
5. Write unit tests before marking complete
6. Update this file and `session_handoff.md` with progress

## Memory Context

### Recent Work (October 8, 2025)

1. Phase 1 completed successfully with full geometry calculator implementation
2. `center_pole_module_cq.py` implemented and all tests passing
3. `tread_module_cq.py` blocker identified as data structure mismatch (not CadQuery issue)
4. Fixed tread module to use correct dictionary keys from geometry calculator
5. Added config normalization for both flat and nested formats
6. Created standalone logic test (`tests/test_tread_logic.py`) - all tests pass
7. Documentation updated to reflect blocker resolution

### Next Session Priorities

1. Install CadQuery dependencies: `pip install cadquery pyvista pyvistaqt`
2. Run full integration test: `pytest tests/test_cadquery_modules.py::TestTreadModuleCQ -v`
3. Implement remaining 7 CadQuery modules using established pattern
4. Continue Phase 2 development toward completion

## Important Instruction Reminders

- Do NOT add any authorship credits to ANY files
- Do what has been asked; nothing more, nothing less
- NEVER create files unless absolutely necessary
- ALWAYS prefer editing existing files to creating new ones
- NEVER proactively create documentation files (*.md) or README files unless explicitly requested
- The ultimate validation is the user testing in real world scenarios

---

**Document Version**: 1.0
**Created**: October 8, 2025
**Last Updated**: October 8, 2025
