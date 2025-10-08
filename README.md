# VISUALIZER - Spiral Stair 3D Visualization Tool

**Standalone 3D visualization for custom aluminum spiral staircases**
**Zero AutoCAD dependency • Free open-source stack • Client-presentation quality**

---

## 🎯 Project Overview

VISUALIZER provides photorealistic 3D visualization of custom aluminum spiral staircases without requiring AutoCAD. Built for non-CAD stakeholders who need to see designs but don't have CAD licenses or expertise.

**Target Users:**
- 💰 **Estimators** - Quick visualization for cost calculations
- 📋 **Project Managers** - Design review and approval
- 🤝 **Sales Team** - Interactive client presentations
- 🔧 **Fabrication Staff** - Visual verification before production

**Key Features:**
- ✅ Interactive 3D rotation, zoom, and pan
- ✅ Photorealistic aluminum materials with professional lighting
- ✅ Sub-5 second generation for typical stairs
- ✅ Export screenshots (PNG/JPEG) and 3D models (STL/OBJ/PLY)
- ✅ Same familiar UI as New_UI AutoCAD mode
- ✅ IBC compliance validation included

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+** (64-bit recommended)
- **Windows 10/11** (OpenGL 3.2+ graphics support)
- **4GB RAM minimum** (8GB recommended for complex stairs)

### Installation

```bash
# Clone or navigate to project directory
cd VISUALIZER

# Install dependencies
pip install -r requirements.txt

# Verify installation
python test_visualizer_deps.py
```

### Launch

```bash
# Launch VISUALIZER standalone
python core/UI/main_ui.py

# Or use launcher script
launch_preview.bat
```

---

## 📁 Project Structure

```
VISUALIZER/
├── core/                           # Core infrastructure
│   ├── UI/                         # PySide6 user interface
│   ├── visualizer_interface.py     # PyVista rendering
│   └── base_component.py           # Module base class
├── modules_preview/                # 9 CadQuery modules
│   ├── center_pole_module_cq.py
│   ├── tread_module_cq.py
│   ├── handrail_standard_module_cq.py
│   └── ... (6 more modules)
├── shared/                         # Shared geometry calculations
│   └── geometry_calculator.py      # Pure math functions
├── tests/                          # Test suite
├── docs/                           # Documentation
│   ├── visualizer_part1.md         # Implementation guide (Phases 1-2)
│   └── visualizer_part2.md         # Implementation guide (Phases 3-5)
└── config/                         # Configuration files
```

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **CAD Modeling** | CadQuery 2.4+ | Parametric 3D solid geometry (helix, sweep, extrude) |
| **3D Rendering** | PyVista 0.43+ | Mesh rendering with lighting and materials |
| **UI Framework** | PySide6 (Qt6) | Cross-platform desktop interface |
| **Qt Integration** | pyvistaqt 0.11+ | Embed PyVista in Qt widgets |
| **Configuration** | JSON + jsonschema | Parameter validation |

---

## 📖 Documentation

### Essential Reading

1. **[Project_Genesis.md](Project_Genesis.md)** - Mission, philosophy, architecture
2. **[../visualizer.md](../visualizer.md)** - Complete implementation guide (single file)
3. **[../visualizer_part1.md](../visualizer_part1.md)** - Phases 1-2 (Extract Geometry, Create CadQuery Modules)
4. **[../visualizer_part2.md](../visualizer_part2.md)** - Phases 3-5 (Rendering, UI, Deployment)
5. **[session_handoff.md](session_handoff.md)** - Current development status

### Implementation Phases

| Phase | Description | Status |
|-------|-------------|--------|
| **Phase 1** | Extract geometry logic from New_UI | 🔴 Not Started |
| **Phase 2** | Create 9 CadQuery modules | 🔴 Not Started |
| **Phase 3** | Integrate PyVista rendering | 🔴 Not Started |
| **Phase 4** | Embed in PySide6 UI | 🔴 Not Started |
| **Phase 5** | Dual-mode system & deployment | 🔴 Not Started |

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Test specific components
pytest tests/test_geometry_calculator.py -v
pytest tests/test_cadquery_modules.py -v
pytest tests/test_preview_integration.py -v

# Visual output tests (requires graphics)
pytest tests/test_visual_output.py -v -m visual

# Verify dependencies
python test_visualizer_deps.py
```

---

## 🎨 Usage Guide

### Basic Workflow

1. **Launch Application** - Run `launch_preview.bat` or `python core/UI/main_ui.py`
2. **Configure Parameters** - Use tabs to set stair dimensions, materials, features
3. **Generate Preview** - Click "Generate Stair" to create 3D visualization
4. **Interact** - Rotate (left-click drag), zoom (scroll), pan (middle-click drag)
5. **Export** - Save screenshots or 3D models

### Mouse Controls

- **Left-Click Drag** - Rotate view
- **Middle-Click Drag** - Pan view
- **Scroll Wheel** - Zoom in/out
- **Double-Click** - Reset camera

### Camera Presets

- **Isometric** - Default 3D view (45° angles)
- **Top** - View from above (plan view)
- **Front** - View from front elevation
- **Side** - View from side elevation

### Material Presets

- **Brushed Aluminum** - Satin finish with moderate reflectivity
- **Anodized Aluminum** - Dark finish with high reflectivity
- **Painted Aluminum** - Matte finish with low reflectivity
- **Galvanized Steel** - Gray metallic finish

### Lighting Presets

- **Studio** - Three-point lighting (default)
- **Outdoor** - Sunlight simulation
- **Presentation** - Front-heavy lighting for client presentations

---

## 🚢 Deployment

### Network Deployment Package

```bash
# Build standalone executable
pyinstaller visualizer.spec

# Deploy to network
SmartDeployToNetwork.bat

# Users launch via
\\NetworkPath\VISUALIZER\launch_preview.bat
```

### Deployment Requirements

- **No Python installation needed** (embedded in package)
- **No AutoCAD license required**
- **Graphics card with OpenGL 3.2+** (standard on modern PCs)
- **Network access** to deployment folder

---

## 🐛 Troubleshooting

### Common Issues

**Q: "ModuleNotFoundError: No module named 'OCP'"**
A: CadQuery dependency issue. Run: `pip uninstall cadquery && pip install cadquery --no-cache-dir`

**Q: Viewer window is blank after generation**
A: Check graphics drivers support OpenGL 3.2+. Update graphics drivers if needed.

**Q: Generation is very slow (>30 seconds)**
A: Reduce mesh tolerance in preferences or decrease tread count for testing.

**Q: Application crashes on startup**
A: Verify Python 3.10+ (64-bit) and run `python test_visualizer_deps.py` to check dependencies.

### Performance Optimization

- **Reduce Treads** - Fewer treads = faster generation
- **Increase Tolerance** - Higher mesh tolerance (0.5 vs 0.1) = faster but less smooth
- **Disable Components** - Turn off pickets or handrails for quick previews
- **Close Other Apps** - Free up RAM and GPU resources

---

## 🤝 Contributing

### Development Guidelines

1. **Follow New_UI Philosophy** - Simplicity first, function over form
2. **Maintain Modular Independence** - Zero cross-module dependencies
3. **Test Thoroughly** - Unit tests for all geometry calculations
4. **Document Changes** - Update session_handoff.md and relevant docs
5. **Truth in Documentation** - Never misrepresent project status

### Code Style

- **PEP 8** for Python code formatting
- **Type Hints** for all function signatures
- **Docstrings** for all public methods
- **Descriptive Names** for variables and functions

### Testing Requirements

- **Unit Tests** - All new geometry calculations must have unit tests
- **Integration Tests** - Full generation workflow tests
- **Visual Tests** - Screenshot validation for rendering quality
- **Performance Tests** - Generation time benchmarks

---

## 📊 Project Status

**Current Phase**: 🔴 Project Setup
**Next Milestone**: Phase 1 - Extract Geometry Logic
**Target Completion**: TBD

See [session_handoff.md](session_handoff.md) for detailed status.

---

## 📞 Support

- **Documentation**: See `docs/` folder and `visualizer*.md` files
- **Issues**: Report to project maintainer
- **Questions**: Consult implementation guides in parent directory

---

## 📜 License

[Specify license - likely mirrors New_UI project license]

---

## 🙏 Acknowledgments

Built on the foundation of the **New_UI** project's proven spiral stair geometry algorithms and IBC compliance logic.

**Technology Credits:**
- [CadQuery](https://cadquery.readthedocs.io/) - Parametric CAD modeling
- [PyVista](https://docs.pyvista.org/) - 3D visualization
- [PySide6](https://doc.qt.io/qtforpython/) - Qt6 Python bindings
- [pyvistaqt](https://qtdocs.pyvista.org/) - PyVista Qt integration

---

**Version**: 1.0.0
**Last Updated**: October 8, 2025
**Status**: 🔴 Development - Not Production Ready
