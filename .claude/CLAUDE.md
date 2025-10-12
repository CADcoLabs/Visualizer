# CLAUDE.md

## Project Overview

**VISUALIZER**: Standalone 3D visualization for aluminum spiral staircases using CadQuery + PyVista + PySide6. Enables non-CAD users to view stair designs without AutoCAD licenses.

**Status**: Phase 4 Complete (Iterating) - All geometry extraction, CadQuery modules, PyVista rendering, and PySide6 UI integration complete. Phase 5 (Dual-Mode System & Deployment) not started.

**Note**: CadQuery is optional - UI launches without it for configuration/validation work.

## Architecture

**Stack**: CadQuery (parametric CAD) → PyVista (3D rendering) → pyvistaqt (Qt embedding) → PySide6 (UI)

**Key Layers**:
- `shared/geometry_calculator.py` - Pure Python math, zero AutoCAD/CadQuery dependencies
- `modules_preview/` - 9 CadQuery modules (center_pole, tread, landing, handrail_standard, handrail_midlanding, vertical_picket, horizontal_picket_standard, horizontal_picket_midlanding, ibc_compliance)
- `core/` - Infrastructure (base_component, config_manager, exceptions, logging_config, user_preferences_manager, UI/)
- `core/UI/` - main_ui, pyvista_viewer_widget, viewer_controls_panel, preferences_dialog, theme_manager
- `core/visualizer_interface.py` - CadQuery-to-PyVista conversion, materials, lighting, export

## Commands

```bash
# Launch
Launch_Visualizer.bat
python scripts\simple_launch.py

# Install & verify
pip install -r requirements.txt
python tests/test_visualizer_deps.py

# Tests
pytest tests/ -v
pytest tests/test_geometry_calculator.py -v
pytest tests/ --cov=shared --cov=modules_preview -v
```

## Dependencies

Python 3.10+, PySide6 ≥6.5.0, cadquery ≥2.4.0 (optional), pyvista ≥0.43.0, pyvistaqt ≥0.11.0, numpy ≥1.24.0, scipy ≥1.11.0

## Design Principles

1. **EXTRACT, DON'T DUPLICATE** - Shared math in `shared/`
2. **CREATE PARALLEL MODULES** - Mirror New_UI with CadQuery
3. **MINIMIZE NEW_UI MODIFICATIONS** - Only extract shared logic
4. **TEST VISUAL OUTPUT** - Validate rendering quality
5. **MAINTAIN INDEPENDENCE** - VISUALIZER standalone capable
6. **STRICT SEPARATION** - `geometry_calculator.py` is single source of math truth
7. **CORE MISSION** - Generate 3D previews of spiral staircases from configuration data (not a general CAD file viewer)

## File Organization

- **NEVER place Python files in root directory** - Always use subdirectories: `core/`, `modules_preview/`, `shared/`, `tests/`, etc.
- **NEVER delete files** - Move to `DELETED/` folder (gitignored)
- Keep root clean: documentation and requirements.txt only

## Recent Work

**January 12, 2025:**
- CadQuery made optional dependency - UI launches without it for configuration work
- `core/preview_orchestrator.py` and `core/visualizer_interface.py` updated with optional imports
- STEP/IGES import experiment moved to `DELETED/import_experiment/` (not aligned with core mission)
- Focus confirmed: Generate 3D previews of spiral staircases from configuration data

**October 10, 2025:**
- Camera→View terminology update throughout
- Theme selector in preferences (Light, Dark, Gradient Blue-Pink, Gradient Purple)
- View options persistence (wireframe, background color, mesh color)
- New defaults: dark gray background (#2a2a2a), wireframe ON, white mesh

## Documentation References

- `Project_Genesis.md` - Core project philosophy and principles
- `session_handoff.md` - Current status and blockers
- `OriginalApp/docs/visualizer.md` - Complete implementation guide (Phases 1-5)
- CadQuery: https://cadquery.readthedocs.io/
- PyVista: https://docs.pyvista.org/
- pyvistaqt: https://github.com/pyvista/pyvistaqt

## Truthfulness Commitment

**CRITICAL**: Before writing to documentation (especially `session_handoff.md` and `.claude/CLAUDE.md`), verify 100% accuracy. Never misrepresent project status or progress. Always reflect user's exact words and intent. Dishonesty is unacceptable.

## Important Rules

- NO authorship credits
- Do what's asked; nothing more, nothing less
- NEVER create files unless absolutely necessary
- ALWAYS prefer editing existing files
- NEVER proactively create documentation unless requested
- Ultimate validation is user testing in real world scenarios
