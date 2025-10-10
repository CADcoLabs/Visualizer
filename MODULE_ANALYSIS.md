# VISUALIZER Module Analysis

## Module Breakdown Table

| Module Name | Primary Function | Key Components/Files | Inputs/Outputs | Dependencies |
|-------------|------------------|---------------------|----------------|-------------|
| **Shared Geometry Calculator** | Pure mathematical calculations for spiral stair geometry | `shared/geometry_calculator.py` - `SpiralStairGeometry`, `IBCCompliance` | Config dict → Math calculations → Geometry data | Math, config validation |
| **CadQuery Module Layer** | 9 independent parametric CAD modules | `modules_preview/` - 9 modules including `center_pole_module_cq.py`, `tread_module_cq.py`, etc. | Shared geometry → CadQuery Assembly objects | CadQuery, base_component |
| **Preview Orchestrator** | Coordinates complete stair assembly generation | `core/preview_orchestrator.py` - `PreviewOrchestrator` class | Config dict → Module coordination → Assembly | All CadQuery modules, shared geometry |
| **Visualizer Interface** | CadQuery-to-PyVista conversion and rendering | `core/visualizer_interface.py` - material presets, lighting configurations | Assembly → PyVista mesh → Rendered display | PyVista, pyvistaqt, materials |
| **PySide6 UI Layer** | Cross-platform desktop interface | `core/UI/main_ui.py` - `SpiralStairUI`, tab components | User input → Config processing → Display | PySide6, Qt widgets |
| **PyVista Renderer** | 3D mesh rendering with materials and lighting | `core/UI/pyvista_viewer_widget.py` - `PyVistaViewerWidget` | PyVista mesh → Interactive 3D display | PyVista, VTK, OpenGL |

## Detailed Module Analysis

### 1. Shared Geometry Calculator

**Role**: Provides pure mathematical calculations for helix generation, tread positioning, and IBC compliance validation as the single source of truth for all geometric calculations.

**Design Rationale**: Implements the "extract, don't duplicate" principle, ensuring 95% code reuse from OriginalApp while maintaining technology independence.

**Key Components**:
- `SpiralStairGeometry.calculate_helix_points()` - Calculates 3D points along helix paths
- `SpiralStairGeometry.calculate_tread_positions()` - Determines tread positions and rotations
- `IBCCompliance` - Static class with IBC validation rules and methods

**Patterns**: Static utility methods with pure mathematical functions, no external dependencies.

### 2. CadQuery Module Layer

**Role**: Nine independent modules mirror OriginalApp structure but generate CadQuery Assembly objects instead of AutoCAD entities.

**Design Rationale**: Modular independence allows each component to be developed and tested in isolation, following the BaseStairComponent pattern.

**Key Components**:
- `center_pole_module_cq.py` - Generates cylindrical center pole
- `tread_module_cq.py` - Creates tread geometry with proper positioning
- `handrail_standard_module_cq.py` - Implements helix-based handrail generation
- `ibc_compliance_module_cq.py` - Visualizes IBC compliance violations

**Patterns**: Each module extends `BaseStairComponent` with validation, parameter checking, and assembly generation methods.

### 3. Preview Orchestrator

**Role**: Central coordinator that combines all CadQuery modules into a complete stair assembly.

**Design Rationale**: Manages module dependencies and generation sequence while maintaining UI responsiveness through background threading.

**Key Components**:
- `PreviewOrchestrator` class with `_initialize_modules()` and `generate_complete_stair()`
- Module coordination logic with dependency resolution
- Background threading for non-blocking generation

**Patterns**: Facade pattern providing unified interface to complex assembly generation process.

### 4. Visualizer Interface

**Role**: Converts CadQuery solid geometry to PyVista triangular meshes with realistic materials and professional lighting.

**Design Rationale**: Bridges parametric CAD operations with real-time 3D rendering while maintaining performance targets.

**Key Components**:
- `MaterialProperties` dataclass for aluminum material presets
- `LightingPreset` dataclass for studio/outdoor lighting
- `cadquery_to_pyvista()` conversion method
- Material mapping and lighting application

**Patterns**: Strategy pattern for materials/lighting, factory pattern for mesh conversion.

### 5. PySide6 UI Layer

**Role**: Cross-platform desktop interface with component-based tabs for parameter input and visualization.

**Design Rationale**: Modular design enables independent development of parameter tabs while maintaining consistent user experience.

**Key Components**:
- `SpiralStairUI` main window class
- Tab components (Basic Parameters, Pickets, Handrail, etc.)
- Viewer integration through Qt signal-slot communication
- Theme management with light/dark mode support

**Patterns**: Model-View-Controller architecture with signal-slot communication for loose coupling.

### 6. PyVista Renderer

**Role**: Interactive 3D rendering using pyvistaqt to embed PyVista within Qt widgets.

**Design Rationale**: Provides professional visualization capabilities while maintaining smooth performance through optimized rendering pipelines.

**Key Components**:
- `PyVistaViewerWidget` for Qt widget integration
- Camera controls and view presets
- Wireframe mode and material switching
- Screenshot and 3D model export functionality

**Patterns**: Widget embedding pattern, observer pattern for interactive controls.

## Integration Patterns

### Data Flow Architecture
1. **Configuration Flow**: User input → Config validation → Geometry calculation → CadQuery generation
2. **Rendering Pipeline**: CadQuery Assembly → Mesh conversion → Material application → Lighting setup → Display
3. **UI Communication**: Signal-slot connections for real-time updates and user interactions

### Dependency Management
- **Loose Coupling**: Each layer depends only on interfaces, not concrete implementations
- **Dependency Injection**: Config dictionaries passed between modules for flexibility
- **Single Responsibility**: Each module has one primary function with clear boundaries

### Performance Optimization
- **Background Processing**: Long-running operations use threading to maintain UI responsiveness
- **Lazy Loading**: Modules initialized only when needed
- **Mesh Optimization**: Efficient triangle generation for sub-5 second rendering times
