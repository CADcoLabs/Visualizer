# VISUALIZER Project Genesis Document

## I. Project Mission and Core Purpose

The VISUALIZER project solves the problem of AutoCAD-dependent design review for custom aluminum spiral staircases. Traditional workflows require expensive AutoCAD licenses ($1,600+/year per seat) and CAD expertise just to view and review stair designs, excluding non-CAD stakeholders from the design decision process.

**Target Audience**: Non-CAD staff who need to visualize spiral stair designs without AutoCAD:
- **Estimators**: Quick 3D visualization for accurate cost calculations
- **Project Managers**: Design review and approval without CAD expertise
- **Sales Team**: Interactive 3D demos for client presentations
- **Fabrication Staff**: Visual verification before production begins

**Primary Goals**:
- Provide standalone 3D visualization using free/open-source technology stack (zero AutoCAD dependency)
- Reuse 95% of OriginalApp's proven geometry calculations and IBC compliance logic
- Generate photorealistic aluminum renderings with interactive rotation/zoom/pan
- Achieve sub-5 second generation time for typical stair configurations
- Enable screenshot and 3D model export for documentation and client presentations

**Core Capabilities & Success Criteria**:
- **Same PySide6 UI**: Familiar interface for users already trained on OriginalApp
- **Dual-Mode Architecture**: Seamless coexistence with OriginalApp's AutoCAD production mode
- **Photorealistic Rendering**: Metallic aluminum materials with professional lighting presets
- **Zero Installation Barrier**: Network deployment package requires no Python or dependencies
- **Export Capabilities**: High-resolution screenshots (PNG/JPEG) and 3D models (STL/OBJ/PLY)

## II. Guiding Principles and Design Philosophy

The VISUALIZER project inherits and extends OriginalApp's "simplicity-first, modularity-driven" philosophy while adding visualization-specific principles.

**Core Philosophies**:
- **Maximum Code Reuse**: Extract and share geometry calculation logic with OriginalApp - don't reinvent the math
- **Technology Appropriateness**: Use CadQuery for parametric CAD operations (helix, sweep, extrude) rather than manual mesh mathematics
- **Rendering Quality vs. Performance**: Balance visual fidelity with generation speed - target sub-5 second renders
- **Proven Patterns Over Innovation**: Follow OriginalApp's successful architectural patterns (modular independence, mock-first development)
- **Function Over Form**: Prioritize working visualization over architectural perfection

**Core Principles for Development**:
- **EXTRACT, DON'T DUPLICATE** - Pull pure mathematical geometry calculations into shared modules
- **CREATE PARALLEL MODULES** - Mirror OriginalApp's 9 modules with CadQuery equivalents
- **MINIMIZE OriginalApp MODIFICATIONS** - Only modify OriginalApp to extract shared geometry logic
- **TEST VISUAL OUTPUT** - Validate rendering quality with screenshot comparisons
- **MAINTAIN INDEPENDENCE** - VISUALIZER can function standalone if needed

### Development Workflow Principles

- **Strict Separation of Concerns**: The `shared/geometry_calculator.py` module must remain the single source of truth for all mathematical calculations. CadQuery modules in `modules_preview/` must *only* consume this shared module for calculations and focus strictly on 3D geometry generation. No mathematical logic should reside within the CadQuery modules.

- **Incremental, Test-Driven Implementation**: Each module should be developed and tested in isolation. For Phase 2, this means implementing and verifying one CadQuery module at a time (e.g., build `center_pole_module_cq.py`, write and pass its unit test, then move to the next module). This iterative process minimizes integration risk.

- **Adherence to Implementation Guides**: The detailed implementation guides (`visualizer_part1.md`, `visualizer_part2.md`) are the primary source of truth for the step-by-step development process. They should be followed closely to ensure all requirements and architectural patterns are met.

## III. Static Architectural Overview

The architecture parallels OriginalApp's structure but replaces AutoCAD COM API with CadQuery + PyVista rendering pipeline.

**Primary Components and Responsibilities**:
- **Shared Geometry Layer** (`shared/`): Pure Python mathematical calculations (helix points, tread positions, IBC compliance) with ZERO dependencies on AutoCAD or CadQuery
- **UI Layer** (`core/UI/`): PySide6 desktop interface (potentially shared with OriginalApp or standalone)
- **CadQuery Module Layer** (`modules_preview/`): 9 independent modules generating CadQuery solid geometry instead of AutoCAD entities
- **Visualizer Interface** (`core/visualizer_interface.py`): CadQuery-to-PyVista conversion, lighting, materials, camera control
- **Rendering Layer**: PyVista + pyvistaqt for 3D mesh display within Qt widgets

**Fundamental Interactions and Data Flows**:
- User → UI inputs → Config dict → Shared geometry calculations → CadQuery solid generation
- CadQuery Assembly → STL export → PyVista mesh → Rendered display with lighting/materials
- User interaction → Camera/lighting adjustments → Screenshot/model export

**Modular Independence**:
- Each CadQuery module operates autonomously (same as OriginalApp's AutoCAD modules)
- Modules use shared geometry calculator for math, return CadQuery Assembly objects
- Visualizer interface coordinates rendering but modules remain decoupled

## IV. The Unchanging Technology Stack

- **Python 3.10+**: Core scripting language (same as OriginalApp)
- **PySide6 (Qt6)**: Cross-platform desktop UI framework (shared with OriginalApp)
- **CadQuery 2.4+**: Parametric CAD modeling (helix, sweep, extrude operations)
- **PyVista 0.43+**: 3D mesh rendering with lighting and materials
- **pyvistaqt 0.11+**: PyVista embedding within PySide6 Qt widgets
- **JSON**: Configuration and parameter schemas (same as OriginalApp)

**Critical Dependencies**:
- `pythonocc-core`: OpenCASCADE CAD kernel (auto-installed with CadQuery)
- `vtk`: Visualization Toolkit (dependency of PyVista)
- `numpy`, `scipy`: Numerical computing for geometry calculations

## V. Critical Data Structures and Models

**Shared Data Models** (with OriginalApp):
- **Configuration DTO**: Nested dictionary of user-defined stair parameters (outside_diameter, tread_count, total_rotation, etc.)
- **IBC Compliance Rules**: Constants and validation functions (4-inch sphere rule, tread depth minimums, riser height maximums)

**VISUALIZER-Specific Models**:
- **CadQuery Assembly**: Tree structure of named solid geometry components
- **PyVista PolyData**: Triangular mesh representation of 3D geometry
- **Material Presets**: Dictionaries defining color, metallic, roughness properties (brushed aluminum, anodized, painted, galvanized steel)
- **Lighting Presets**: Three-point studio lighting, outdoor sunlight simulation, presentation front-lighting

## VI. Hard System Constraints and Non-Negotiable Requirements

- **Zero AutoCAD Dependency**: Must function without any AutoCAD installation or COM API access
- **Geometry Accuracy**: Shared geometry calculations must produce identical results to OriginalApp's AutoCAD mode
- **Visual Quality**: Rendered output must be presentation-quality for client meetings
- **Performance Target**: Sub-5 second generation for typical 12-tread stairs
- **Code Reuse Minimum**: 95% reuse of OriginalApp's configuration, validation, and geometry logic
- **Modular Independence**: Zero cross-module runtime dependencies (same as OriginalApp)
- **File Organization**: No Python files in the root directory; use appropriate subdirectories
- **Discarded Files**: Move to `DELETED/` directory, never delete
- **Truth and Transparency**: Absolute honesty in all communications and documentation

## CRITICAL TRUTHFULNESS COMMITMENT FOR ALL DOCUMENTATION

**BEFORE WRITING ANYTHING ANYWHERE, VERIFY THE THINGS WRITTEN ARE 100% TRUE. ESPECIALLY WHEN UPDATING `session_handoff.md` AND `.claude/CLAUDE.md` FILES.**

**NEVER:**
- Misrepresent the state of work or progress
- Ignore direct user instructions about project status
- Write anything that contradicts what the user has explicitly stated

**ALWAYS:**
- Listen carefully to user statements about project status
- Reflect the user's exact words and intent in all documentation
- Prioritize truthfulness over embellishment

**Dishonesty and untruthfulness are detestable behaviors that damage trust. Absolute honesty is essential.**

## VII. Navigating the Codebase

**High-Level Directory Map**:
```
VISUALIZER/
├── core/                           # Core infrastructure
│   ├── UI/                         # PySide6 user interface
│   ├── visualizer_interface.py     # PyVista rendering coordination
│   ├── base_component.py           # Abstract base for modules
│   ├── config_manager.py           # Configuration validation
│   ├── exceptions.py               # Custom exceptions
│   └── logging_config.py           # Logging configuration
├── modules_preview/                # 9 CadQuery geometry modules
│   ├── center_pole_module_cq.py
│   ├── tread_module_cq.py
│   ├── landing_module_cq.py
│   ├── handrail_standard_module_cq.py
│   ├── handrail_midlanding_module_cq.py
│   ├── vertical_picket_module_cq.py
│   ├── horizontal_picket_standard_module_cq.py
│   ├── horizontal_picket_midlanding_module_cq.py
│   └── ibc_compliance_module_cq.py
├── shared/                         # Shared with OriginalApp
│   ├── geometry_calculator.py      # Pure math functions
│   └── stair_model.py              # Abstract stair representation
├── tests/                          # Test suite
│   ├── test_geometry_calculator.py
│   ├── test_cadquery_modules.py
│   ├── test_preview_integration.py
│   └── test_visual_output.py
├── docs/                           # Documentation
│   ├── visualizer_part1.md         # Implementation guide (Phases 1-2)
│   ├── visualizer_part2.md         # Implementation guide (Phases 3-5)
│   └── architecture/               # Architecture documentation
└── config/                         # Configuration files
    ├── default_config.json
    └── tooltips.json
```

**Critical Modules and Documents to Study First**:
1. **`../visualizer.md`** (parent directory): Complete implementation guide with all phases
2. **`shared/geometry_calculator.py`**: Pure mathematical calculations extracted from OriginalApp
3. **`modules_preview/center_pole_module_cq.py`**: Simplest CadQuery module to understand the pattern
4. **`modules_preview/handrail_standard_module_cq.py`**: Complex example using CadQuery's helix and sweep operations
5. **`core/visualizer_interface.py`**: CadQuery-to-PyVista conversion and rendering coordination
6. **OriginalApp's `Original_UnAltered/`**: Reference for proven geometry algorithms

**Knowledge Base Resources**:
- **`docs/Build123d_Resources.md`**: Comprehensive collection of build123d libraries, extensions, tutorials, and examples for advanced CadQuery operations

## XV. AI Agent Assistance Strategy

**Available Specialized Agents**:
The project includes specialized AI agents available in `.claude/agents/` that should be proactively utilized based on task requirements:

**Domain-Specific Experts**:
- **autocad-specialist-droid**: AutoCAD APIs, .NET, AutoLISP, Python automation, MCP server implementation
- **multi-droid / super-droid**: Ultimate CadQuery subagents for porting AutoCAD plugins to standalone CadQuery systems
- **pyside6-expert-droid**: Cross-platform GUIs, Tkinter-to-PySide6 migration, AutoCAD COM integration  
- **python-pro-droid**: Advanced Python features, async/await, performance optimization, design patterns

**Development Quality Agents**:
- **code-review**: Thorough code review for functionality, maintainability, security and architecture
- **run-lint-suite**: Project linters, formatting fixes, codebase style requirements

**When to Use Specialized Agents**:
- **CadQuery Development**: Use multi-droid/super-droid for complex parametric modeling operations
- **AutoCAD Integration**: Use autocad-specialist-droid for COM API and AutoCAD-specific challenges
- **GUI Development**: Use pyside6-expert-droid for PySide6 interface implementation
- **Python Optimization**: Use python-pro-droid for advanced Python patterns and performance
- **Code Quality**: Use code-review for thorough validation, run-lint-suite for formatting standards

**Agent Collaboration Patterns**:
- **multi-droid + pyside6-expert-droid**: CadQuery modeling with PySide6 GUI integration
- **autocad-specialist-droid + multi-droid**: AutoCAD-to-CadQuery porting workflows
- **python-pro-droid + code-review**: Advanced Python implementation with quality validation
- **run-lint-suite + any agent**: Ensure code quality standards are maintained

**Proactive Agent Usage**:
- Don't wait for problems - use domain specialists preventatively for complex tasks
- Leverage multi-droid for CadQuery-specific challenges and parametric modeling best practices
- Use code-review proactively to maintain high code quality throughout development
- Apply run-lint-suite regularly to ensure consistent formatting and style standards

## VIII. Development Workflow and Phases

**Phase 1: Extract Geometry Logic**
- Create `shared/geometry_calculator.py` with pure mathematical functions
- Extract helix calculations, tread positioning, IBC compliance from OriginalApp
- Unit test all extracted geometry functions

**Phase 2: Create CadQuery Modules**
- Implement 9 modules mirroring OriginalApp's structure
- Use CadQuery operations (circle, extrude, helix, sweep, box)
- Return CadQuery Assembly objects instead of modifying AutoCAD document

**Phase 3: Integrate PyVista Rendering**
- Build `visualizer_interface.py` for CadQuery-to-PyVista conversion
- Implement lighting presets (studio, outdoor, presentation)
- Configure material properties (brushed aluminum, anodized, painted)

**Phase 4: Embed in PySide6 UI**
- Use pyvistaqt BackgroundPlotter for Qt widget embedding
- Add mode selection (AutoCAD Production vs. Preview)
- Implement camera controls and screenshot export

**Phase 5: Dual-Mode System**
- Integrate with OriginalApp's orchestrator for mode switching
- Create launcher scripts for standalone and integrated modes
- Network deployment package

## IX. Testing Strategy

**Unit Tests**:
- Geometry calculator functions (helix points, tread positions, IBC compliance)
- Individual CadQuery module validation and generation

**Integration Tests**:
- Full stair generation through orchestrator
- CadQuery Assembly completeness (all expected components present)

**Visual Tests**:
- Off-screen rendering to validate screenshot generation
- Material and lighting preset verification
- Performance benchmarks (sub-5 second target)

**Regression Tests**:
- Compare geometry calculator output to OriginalApp's AutoCAD mode
- Validate IBC compliance calculations match exactly

## X. Deployment and Distribution

**Development Mode**:
- Direct Python execution: `python core/UI/main_ui.py`
- Requires Python 3.10+, PySide6, CadQuery, PyVista installed

**Network Deployment**:
- PyInstaller packaging with all dependencies bundled
- Zero-installation launcher scripts
- Shared network drive distribution (similar to OriginalApp)

**User Documentation**:
- Quick start guide for estimators, project managers, sales team
- Control reference (mouse rotation/zoom/pan, camera presets)
- Export workflow (screenshots, 3D models)
- Troubleshooting common issues (graphics drivers, OpenGL support)

## XI. Critical Success Factors

1. **Geometry Accuracy**: Shared calculations must produce identical results to OriginalApp
2. **Visual Quality**: Renderings must be client-presentation ready
3. **Performance**: Sub-5 second generation for typical stairs
4. **Ease of Use**: Non-CAD users can operate without training
5. **Deployment Simplicity**: Zero-installation network package

## XII. Future Enhancements

- **Animation**: Rotate stair assembly for 360-degree client presentations
- **Measurement Tools**: Interactive distance and angle measurements
- **Material Library**: Additional finishes (powder coating colors, custom anodizing)
- **Lighting Customization**: User-adjustable light positions and intensities
- **VR Export**: Export to formats compatible with virtual reality viewers
- **Web Version**: Browser-based viewer using Three.js (no desktop installation)

---

**Document Version**: 1.0
**Created**: October 8, 2025
**Last Updated**: October 8, 2025
