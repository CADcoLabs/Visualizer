# UI Iteration Guide for BMAD Brownfield Project

## Overview
This guide documents the iterative development process for the PySide6 UI in the refactored brownfield Spiral Stair Creator System. The project uses BMAD methodology to accelerate iterations, focusing on UI + one module at a time to address slow progress (over a week with many iterations). The old Tkinter UI was replaced with PySide6 for modern desktop experience, maintaining modular independence.

The goal is to create comprehensive, maintainable documentation to complete development efficiently. This guide prioritizes UI iterations, covering workflow, best practices, and BMAD integration.

## Project Context
- **Brownfield Nature**: Modules refactored for zero-dependencies; UI rebuilt in PySide6.
- **Reference**: Old version in `Original_UnAltered/` for functional reference only.
- **Current State**: UI stable but iterative improvements needed for speed and usability.
- **BMAD Role**: Orchestrates roles (e.g., bmad-ux-expert for design, bmad-dev for implementation) to reduce iteration time.

## UI Iteration Workflow
The process follows UI + one-module focus, using BMAD for coordination.

```mermaid
flowchart TD
    A[Start Iteration] --> B[Assess Current UI/Module]
    B --> C[BMAD Role Assignment: bmad-ux-expert for Design]
    C --> D[Draft UI Changes: PySide6 Components]
    D --> E[Implement: bmad-dev Mode]
    E --> F[Test: bmad-qa Mode]
    F --> G[Review: bmad-pm Mode]
    G --> H[Document Changes]
    H --> I[Measure Progress]
    I --> J{Iteration Complete?}
    J -->|No| B
    J -->|Yes| K[End Iteration]
```

### Step-by-Step Process
1. **Assess Current State**:
   - Review session_handoff.md and docs/UI_TESTING_GUIDE.md.
   - Identify pain points (e.g., layout issues, signal errors).

2. **BMAD Role Assignment**:
   - *agent bmad-ux-expert: Evaluate usability.
   - *agent bmad-architect: Plan modular changes.

3. **Draft UI Changes**:
   - Use PySide6 for tabs (QTabWidget), layouts (QVBoxLayout, QGridLayout).
   - Focus on one tab (e.g., basic_parameters_tab.py).
   - Example: Add vertical centering with spacers.

4. **Implement Changes**:
   - Edit files like core/UI/basic_parameters_tab.py.
   - Ensure signal connections (e.g., parameters_changed()).

5. **Test Iteratively**:
   - Run launch_ui.bat in mock mode.
   - Validate with pytest for UI components.

6. **Review and Document**:
   - Update this guide with changes.
   - Measure iteration time reduction via BMAD.

## PySide6 Best Practices for Iterations
- **Modular Tabs**: Each tab as independent class (e.g., BasicParametersTab).
- **Signal Handling**: Use Qt signals/slots for loose coupling.
- **Dark Theme**: Set QPalette for compatibility.
- **Iteration Speed Tips**:
  - Hot-reload with F5 in VS Code.
  - BMAD *task for automated testing.
  - Limit to one feature per iteration (e.g., layout fix).

## UI + One-Module Workflow
- **Select Module**: Start with center_pole_module.py.
- **Integration Steps**:
  1. UI captures params (e.g., diameter from dropdown).
  2. Orchestrator calls module.generate_geometry().
  3. Mock/Real mode toggle in advanced_settings_tab.py.
- **Iteration Loop**: UI change → Module test → Full generation test.
- **BMAD Acceleration**: Use bmad-dev for code, bmad-qa for validation.

## Known Issues and Resolutions
- **Slow Iterations**: Addressed by BMAD role coordination (e.g., bmad-sm for sprint planning).
- **Signal Errors**: Fixed in recent sessions; document in troubleshooting.
- **Reference Docs**: Use docs/UI_TESTING_GUIDE.md for testing.

## Next Iterations
- Enhance IBC compliance display in UI.
- Integrate handrail_tab.py with handrail_module.py.

This guide will evolve with iterations. For updates, use documentation-writer mode.