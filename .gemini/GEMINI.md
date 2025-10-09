# VISUALIZER Project Analysis

## Project Overview

The VISUALIZER project is a Python-based desktop application designed to provide standalone 3D visualization for custom aluminum spiral staircases. It aims to solve the business problem of requiring expensive AutoCAD licenses and specialized expertise for design review. The application is targeted at non-CAD staff, such as estimators, project managers, and sales teams, to enable them to visualize, review, and present stair designs.

The project follows a dual-mode architecture:
*   **Production Mode**: The existing functionality that integrates with AutoCAD to generate production-ready DWG files.
*   **Preview Mode**: The new visualization functionality that operates independently of AutoCAD.

The technology stack includes:
*   **UI**: PySide6 (Qt6)
*   **Parametric CAD Modeling**: CadQuery
*   **3D Rendering**: PyVista
*   **Core Language**: Python 3.10+

The architecture is designed for modularity and code reuse, with a strict separation of concerns. A key component is the `shared/geometry_calculator.py` module, which contains all the pure mathematical logic for stair geometry, shared between both the AutoCAD and visualization modes.

## Project Rules

1.  **User Authority**: The user is the master architect and designer. No improvements, modifications, or project direction changes will be made without explicit consent.
2.  **No Deletion**: Files and folders are not to be deleted. They must be moved to the `DELETED/` directory.
3.  **Root Directory Cleanliness**: No `.py` files are allowed in the project's root directory. All Python scripts must be housed in an appropriate subdirectory.

## Critical Directives

1.  **Advise, Then Wait**: When asked to "advise", "review", or "analyze", the response must be limited to providing advice and recommendations. Do not take any implementation action, no matter how logical or trivial it seems, without explicit user approval to proceed. Acting without consent is a major violation of trust.

## Building and Running

### Dependencies

The project's dependencies are listed in `requirements.txt`. To install them, run:

```bash
pip install -r requirements.txt
```

A verification script is also available to ensure all dependencies are correctly installed:

```bash
python test_visualizer_deps.py
```

### Running the Application

The main entry point for the UI is `core/UI/main_ui.py`. To run the application, execute:

```bash
python core/UI/main_ui.py
```

The application can be launched in two modes, which can be controlled via launcher scripts or environment variables:

*   **Preview Mode**: `launch_preview.bat`
*   **AutoCAD Mode**: `launch_autocad.bat`

## Development Conventions

The project adheres to a set of guiding principles and a phased development workflow, as detailed in `Project_Genesis.md` and the `visualizer_part*.md` implementation guides.

### Core Principles

*   **Separation of Concerns**: Mathematical logic is strictly confined to `shared/geometry_calculator.py`. CadQuery modules in `modules_preview/` are responsible only for 3D geometry generation.
*   **Incremental Development**: The project is developed in phases, with each module built and tested in isolation.
*   **Adherence to Guides**: The `visualizer_part1.md` and `visualizer_part2.md` documents are the primary source of truth for the implementation process.
*   **Code Reuse**: A primary goal is to reuse at least 95% of the existing `New_UI`'s geometry calculations and IBC compliance logic.

### Testing

The project has a comprehensive testing strategy:
*   **Unit Tests**: For the geometry calculator and individual CadQuery modules. Located in `tests/test_geometry_calculator.py` and `tests/test_cadquery_modules.py`.
*   **Integration Tests**: For the full stair generation process. Located in `tests/test_preview_integration.py`.
*   **Visual Tests**: For validating the rendered output. Located in `tests/test_visual_output.py`.

Tests can be run using `pytest`.