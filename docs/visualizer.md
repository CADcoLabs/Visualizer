# Spiral Stair 3D Visualizer Implementation Guide

**Document Created**: October 7, 2025
**Purpose**: Comprehensive implementation guide for adding standalone 3D visualization to New_UI project
**Target Audience**: AI assistants and developers implementing the visualizer feature
**Technology Stack**: CadQuery + PyVista + pyvistaqt + PySide6

---

## Table of Contents

1. [Overview & Purpose](#1-overview--purpose)
2. [Technology Stack Explained](#2-technology-stack-explained)
3. [Architecture Design](#3-architecture-design)
4. [Installation & Dependencies](#4-installation--dependencies)
5. [Phase 1: Extract Geometry Logic](#5-phase-1-extract-geometry-logic)
6. [Phase 2: Create CadQuery Modules](#6-phase-2-create-cadquery-modules)
7. [Phase 3: Integrate PyVista Rendering](#7-phase-3-integrate-pyvista-rendering)
8. [Phase 4: Embed in PySide6 UI](#8-phase-4-embed-in-pyside6-ui)
9. [Phase 5: Dual-Mode System](#9-phase-5-dual-mode-system)
10. [Testing & Validation](#10-testing--validation)
11. [Deployment Strategy](#11-deployment-strategy)
12. [Troubleshooting Guide](#12-troubleshooting-guide)
13. [Reference Materials](#13-reference-materials)

---

## 1. Overview & Purpose

### 1.1 Business Problem

**Current State**: New_UI generates spiral stairs in AutoCAD 2025, requiring:
- AutoCAD license ($1,600+/year per seat)
- CAD expertise to view/review designs
- Only CAD operators can participate in design decisions

**Target State**: Provide standalone 3D visualization for non-CAD staff:
- Estimators: Quick visualization for cost calculations
- Project Managers: Design review without AutoCAD
- Sales Team: Interactive demos for client meetings
- Fabrication Staff: Visual verification before production

### 1.2 Solution Overview

**Add a second mode to New_UI**:
- **Production Mode** (existing): Generates AutoCAD entities via COM API → DWG files
- **Preview Mode** (new): Generates 3D meshes via CadQuery → Interactive PyVista viewer

**Key Constraint**: Reuse 95% of existing codebase (UI, configuration, validation, geometry calculations)

### 1.3 Success Criteria

- ✅ Same PySide6 UI for both modes
- ✅ Photorealistic aluminum rendering
- ✅ Sub-5 second generation time
- ✅ Zero AutoCAD dependency in Preview Mode
- ✅ Interactive rotation/zoom/pan
- ✅ Export screenshots and 3D models

---

## 2. Technology Stack Explained

### 2.1 Division of Responsibilities

```
┌─────────────────────────────────────────────────────────────────┐
│                     TECHNOLOGY STACK                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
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

### 2.2 CadQuery (Parametric Modeling)

**What it does**: Creates 3D solid geometry using parametric operations

**Why we need it**: Handles complex operations that would be tedious with raw mesh math:
- Native helix creation (no manual trigonometry)
- Sweep operations (path + profile = handrail tube)
- Extrusions (2D shape → 3D solid)
- Fillets, chamfers, boolean operations

**Example**:
```python
import cadquery as cq

# Create a helix handrail (1.5" diameter tube along spiral path)
handrail = (
    cq.Workplane("XY")
    .helix(pitch=144, height=180, radius=35.625, angle=450)  # Spiral path
    .circle(0.75)  # 1.5" diameter = 0.75" radius
    .sweep()  # Sweep circle along helix path
)

# Export to mesh for PyVista
vertices, faces = handrail.val().tessellate(0.1)  # 0.1 = tolerance
```

**Dependencies**: Automatically installs `pythonocc-core` (Open CASCADE CAD kernel)

### 2.3 PyVista (3D Rendering)

**What it does**: Renders 3D meshes with lighting, materials, and interaction

**Why we need it**: Provides photorealistic visualization and user interaction:
- Real-time rotation/zoom/pan
- Metallic aluminum materials
- Professional lighting
- Screenshot export
- Measurement tools

**Example**:
```python
import pyvista as pv

# Convert CadQuery geometry to PyVista mesh
mesh = pv.wrap(cadquery_vertices_and_faces)

# Create interactive plotter
plotter = pv.Plotter()
plotter.add_mesh(mesh, color='silver', metallic=0.8, roughness=0.2)
plotter.add_light(pv.Light(position=(100, 100, 100)))
plotter.show()  # Opens interactive window
```

### 2.4 pyvistaqt (Qt Integration)

**What it does**: Embeds PyVista viewer inside PySide6 Qt widgets

**Why we need it**: Allows us to add 3D viewer directly into existing New_UI tabs

**Example**:
```python
from pyvistaqt import BackgroundPlotter
from PySide6.QtWidgets import QVBoxLayout, QFrame

# Create Qt widget container
viewer_frame = QFrame()
layout = QVBoxLayout(viewer_frame)

# Embed PyVista in Qt
plotter = BackgroundPlotter(viewer_frame)
layout.addWidget(plotter.interactor)

# Now add meshes to plotter
plotter.add_mesh(mesh, color='silver')
```

### 2.5 Technology Comparison

| Feature | CadQuery + PyVista | trimesh + PyVista | OpenSCAD |
|---------|-------------------|------------------|----------|
| Helix creation | Native `.helix()` | Manual math | No native support |
| Sweep operations | Native `.sweep()` | Manual implementation | `linear_extrude` only |
| Learning curve | Medium | Low | High (new language) |
| Rendering quality | Excellent (PyVista) | Excellent (PyVista) | Basic (external viewer) |
| Qt embedding | Yes (pyvistaqt) | Yes (pyvistaqt) | No (separate program) |
| Installation | `pip install` | `pip install` | External download |
| License | Apache 2.0 (free) | MIT (free) | GPL (free) |

**Decision**: CadQuery + PyVista provides the best balance of ease-of-use and feature completeness.

---

## 3. Architecture Design

### 3.1 Current Architecture (AutoCAD Mode)

```
USER INPUT (PySide6 UI)
    ↓
CONFIG DICT (JSON validation)
    ↓
MASTER ORCHESTRATOR
    ↓
AUTOCAD INTERFACE (COM API)
    ↓
9 MODULES (center_pole, treads, handrails, etc.)
    ↓
AUTOCAD ENTITIES (DWG file)
```

### 3.2 New Architecture (Dual Mode)

```
USER INPUT (PySide6 UI - unchanged)
    ↓
CONFIG DICT (JSON validation - unchanged)
    ↓
MASTER ORCHESTRATOR (modified to support mode)
    ↓                                    ↓
AUTOCAD INTERFACE (existing)    VISUALIZER INTERFACE (new)
    ↓                                    ↓
9 AUTOCAD MODULES               9 CADQUERY MODULES
    ↓                                    ↓
AUTOCAD ENTITIES                PYVISTA MESHES
    ↓                                    ↓
DWG FILE                        INTERACTIVE 3D VIEWER
```

### 3.3 Shared vs. Mode-Specific Components

**SHARED (95% of codebase)**:
- `core/UI/*.py` - All PySide6 tabs
- `core/config_manager.py` - Configuration validation
- `core/base_component.py` - Abstract base class
- `core/exceptions.py` - Error handling
- `core/logging_config.py` - Logging
- `config/*.json` - Parameter schemas
- All geometry calculation logic (extract to new `shared/` folder)

**AUTOCAD MODE ONLY**:
- `core/autocad_interface.py`
- `modules/*_module.py` (9 existing modules)

**PREVIEW MODE ONLY** (new):
- `core/visualizer_interface.py` (new)
- `modules_preview/*_module.py` (9 new modules)
- `shared/geometry_calculator.py` (new - extracted math)

### 3.4 Directory Structure After Implementation

```
New_UI/
├── core/
│   ├── orchestrator.py                  # MODIFIED: Mode selection
│   ├── autocad_interface.py             # EXISTING: AutoCAD mode
│   ├── visualizer_interface.py          # NEW: Preview mode
│   ├── base_component.py                # EXISTING: Shared base
│   └── UI/
│       ├── main_ui.py                   # MODIFIED: Mode toggle
│       ├── generate_tab.py              # MODIFIED: Embed viewer
│       └── (other tabs unchanged)
├── modules/                              # EXISTING: AutoCAD modules
│   ├── center_pole_module.py
│   ├── tread_module.py
│   └── (7 more modules)
├── modules_preview/                      # NEW: CadQuery modules
│   ├── center_pole_module_cq.py
│   ├── tread_module_cq.py
│   └── (7 more modules)
├── shared/                               # NEW: Extracted geometry
│   ├── geometry_calculator.py           # Pure math functions
│   └── stair_model.py                   # Abstract stair representation
└── visualizer.md                         # THIS DOCUMENT
```

---

## 4. Installation & Dependencies

### 4.1 Required Packages

**Add to `requirements.txt`**:
```
# Existing dependencies (keep these)
PySide6>=6.5.0
pywin32>=305
jsonschema>=4.17.0

# NEW: Visualization dependencies
cadquery>=2.4.0
pyvista>=0.43.0
pyvistaqt>=0.11.0
numpy>=1.24.0
scipy>=1.11.0

# Optional: Performance optimization
fast-simplification>=0.1.6
```

### 4.2 Installation Steps

```bash
# 1. Activate your Python environment
# (Assuming Python 3.10+ already installed)

# 2. Install visualization packages
pip install cadquery pyvista pyvistaqt

# 3. Verify installation
python -c "import cadquery as cq; print(cq.__version__)"
python -c "import pyvista as pv; print(pv.__version__)"
python -c "import pyvistaqt; print('pyvistaqt OK')"

# 4. Test basic functionality
python -c "import cadquery as cq; box = cq.Workplane().box(1,1,1); print('CadQuery works')"
python -c "import pyvista as pv; sphere = pv.Sphere(); print('PyVista works')"
```

### 4.3 Potential Installation Issues

**Issue 1: pythonocc-core fails to install**
```bash
# Solution: Use conda instead of pip for CadQuery
conda install -c conda-forge cadquery

# Or use pre-built wheels
pip install cadquery --find-links https://github.com/CadQuery/cadquery/releases
```

**Issue 2: VTK/PyVista conflicts**
```bash
# Solution: Install specific compatible versions
pip install pyvista==0.43.0 vtk==9.2.6
```

**Issue 3: Qt version mismatch**
```bash
# Solution: Ensure pyvistaqt matches your PySide6 version (Qt6)
pip install pyvistaqt --upgrade
```

### 4.4 Verification Script

Create `test_visualizer_deps.py` in project root:

```python
"""Verify all visualizer dependencies are correctly installed."""
import sys

def test_imports():
    """Test all required imports."""
    try:
        import cadquery as cq
        print(f"✅ CadQuery {cq.__version__}")
    except ImportError as e:
        print(f"❌ CadQuery import failed: {e}")
        return False

    try:
        import pyvista as pv
        print(f"✅ PyVista {pv.__version__}")
    except ImportError as e:
        print(f"❌ PyVista import failed: {e}")
        return False

    try:
        import pyvistaqt
        print(f"✅ pyvistaqt installed")
    except ImportError as e:
        print(f"❌ pyvistaqt import failed: {e}")
        return False

    try:
        from PySide6.QtWidgets import QApplication
        print(f"✅ PySide6 (Qt6) available")
    except ImportError as e:
        print(f"❌ PySide6 import failed: {e}")
        return False

    return True

def test_basic_functionality():
    """Test basic CadQuery and PyVista operations."""
    try:
        import cadquery as cq
        # Create simple box
        box = cq.Workplane("XY").box(10, 10, 10)
        vertices, faces = box.val().tessellate(0.1)
        print(f"✅ CadQuery geometry creation works ({len(vertices)} vertices)")
    except Exception as e:
        print(f"❌ CadQuery test failed: {e}")
        return False

    try:
        import pyvista as pv
        # Create simple mesh
        mesh = pv.Sphere(radius=10)
        print(f"✅ PyVista mesh creation works ({mesh.n_points} points)")
    except Exception as e:
        print(f"❌ PyVista test failed: {e}")
        return False

    return True

if __name__ == "__main__":
    print("Testing visualizer dependencies...\n")

    if not test_imports():
        print("\n❌ Import tests failed")
        sys.exit(1)

    if not test_basic_functionality():
        print("\n❌ Functionality tests failed")
        sys.exit(1)

    print("\n✅ All tests passed! Ready to implement visualizer.")
    sys.exit(0)
```

Run: `python test_visualizer_deps.py`

---

## 5. Phase 1: Extract Geometry Logic

### 5.1 Purpose

Extract pure mathematical calculations from existing AutoCAD modules into reusable functions that work for both AutoCAD and CadQuery modes.

**Goal**: Create `shared/geometry_calculator.py` with zero dependencies on AutoCAD.

### 5.2 What to Extract

**From existing modules, extract**:
- Helix point calculations (from `handrail_standard_module.py`)
- Tread positioning (from `tread_module.py`)
- Picket spacing (from `vertical_picket_module.py`)
- IBC compliance calculations (from `ibc_compliance_module.py`)
- Landing arc calculations (from `landing_module.py`)

**What NOT to extract**:
- AutoCAD COM API calls (`.AddLine()`, `.AddCircle()`, etc.)
- SendCommand usage
- Entity manipulation
- Layer management

### 5.3 Implementation Steps

**Step 1**: Create `shared/` directory
```bash
mkdir shared
touch shared/__init__.py
touch shared/geometry_calculator.py
```

**Step 2**: Create `shared/geometry_calculator.py` with base structure

```python
"""
Pure mathematical geometry calculations for spiral stairs.

This module contains NO dependencies on AutoCAD or CadQuery.
All functions accept configuration dictionaries and return
pure Python data structures (tuples, lists, dicts).

Used by both AutoCAD modules and CadQuery visualization modules.
"""
import math
from typing import List, Tuple, Dict, Any


class SpiralStairGeometry:
    """Pure mathematical calculations for spiral stair components."""

    @staticmethod
    def calculate_helix_points(
        radius: float,
        height: float,
        total_rotation_degrees: float,
        steps: int = 100
    ) -> List[Tuple[float, float, float]]:
        """
        Calculate 3D points along a helix path.

        Args:
            radius: Helix radius in inches
            height: Total helix height in inches
            total_rotation_degrees: Total rotation (e.g., 450 for 1.25 turns)
            steps: Number of points to calculate (more = smoother)

        Returns:
            List of (x, y, z) tuples representing helix points

        Example:
            >>> points = SpiralStairGeometry.calculate_helix_points(
            ...     radius=35.625,
            ...     height=180.0,
            ...     total_rotation_degrees=450.0,
            ...     steps=100
            ... )
            >>> len(points)
            100
            >>> points[0]  # Start point
            (35.625, 0.0, 0.0)
        """
        points = []
        total_rotation_radians = math.radians(total_rotation_degrees)

        for i in range(steps):
            t = i / (steps - 1)  # Parameter from 0 to 1
            angle = total_rotation_radians * t
            z = height * t
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            points.append((x, y, z))

        return points

    @staticmethod
    def calculate_tread_positions(
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Calculate position and rotation for each tread.

        Args:
            config: Configuration dict with keys:
                - outside_diameter: Stair diameter (inches)
                - tread_count: Number of treads
                - total_rotation: Total rotation (degrees)
                - overall_height: Stair height (inches)
                - tread_width: Tread width (inches)
                - tread_depth: Tread depth (inches)
                - tread_thickness: Tread thickness (inches)

        Returns:
            List of dicts, each containing:
                - center_point: (x, y, z) tuple for tread center
                - rotation_angle: Rotation in degrees
                - width: Tread width
                - depth: Tread depth
                - thickness: Tread thickness
                - tread_number: 1-based tread index

        Example:
            >>> config = {
            ...     'outside_diameter': 72.0,
            ...     'tread_count': 12,
            ...     'total_rotation': 360.0,
            ...     'overall_height': 120.0,
            ...     'tread_width': 30.0,
            ...     'tread_depth': 10.0,
            ...     'tread_thickness': 0.25
            ... }
            >>> treads = SpiralStairGeometry.calculate_tread_positions(config)
            >>> len(treads)
            12
            >>> treads[0]['rotation_angle']
            0.0
        """
        radius = config['outside_diameter'] / 2.0
        tread_count = config['tread_count']
        total_rotation = config['total_rotation']
        overall_height = config['overall_height']
        tread_width = config['tread_width']
        tread_depth = config['tread_depth']
        tread_thickness = config['tread_thickness']

        treads = []
        angle_increment = total_rotation / tread_count
        height_increment = overall_height / tread_count

        for i in range(tread_count):
            angle_degrees = i * angle_increment
            angle_radians = math.radians(angle_degrees)
            z = i * height_increment

            # Center point at radius
            x = radius * math.cos(angle_radians)
            y = radius * math.sin(angle_radians)

            treads.append({
                'center_point': (x, y, z),
                'rotation_angle': angle_degrees,
                'width': tread_width,
                'depth': tread_depth,
                'thickness': tread_thickness,
                'tread_number': i + 1
            })

        return treads

    @staticmethod
    def calculate_vertical_picket_spacing(
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate optimal vertical picket spacing per IBC 4-inch sphere rule.

        Args:
            config: Configuration dict with keys:
                - outside_diameter: Stair diameter (inches)
                - tread_count: Number of treads
                - picket_width: Picket width (inches)

        Returns:
            Dict containing:
                - picket_count: Number of pickets around circle
                - spacing: Gap between pickets (inches)
                - angle_increment: Degrees between pickets
                - is_compliant: True if spacing <= 4.0 inches

        Example:
            >>> config = {'outside_diameter': 72.0, 'tread_count': 12, 'picket_width': 0.75}
            >>> result = SpiralStairGeometry.calculate_vertical_picket_spacing(config)
            >>> result['is_compliant']
            True
        """
        radius = config['outside_diameter'] / 2.0
        picket_width = config.get('picket_width', 0.75)

        # Calculate circumference at picket circle
        circumference = 2 * math.pi * radius

        # IBC requires gaps <= 4 inches
        max_gap = 4.0

        # Calculate minimum number of pickets needed
        # Each picket occupies: picket_width + gap
        min_pickets = math.ceil(circumference / (picket_width + max_gap))

        # Actual spacing with this picket count
        actual_spacing = (circumference - (min_pickets * picket_width)) / min_pickets

        # Angle between pickets
        angle_increment = 360.0 / min_pickets

        return {
            'picket_count': min_pickets,
            'spacing': actual_spacing,
            'angle_increment': angle_increment,
            'is_compliant': actual_spacing <= max_gap
        }

    @staticmethod
    def calculate_landing_arc_points(
        radius: float,
        arc_angle_degrees: float,
        steps: int = 20
    ) -> List[Tuple[float, float]]:
        """
        Calculate 2D points along an arc (for landing platform outline).

        Args:
            radius: Arc radius in inches
            arc_angle_degrees: Arc sweep angle (e.g., 90 for quarter circle)
            steps: Number of points

        Returns:
            List of (x, y) tuples

        Example:
            >>> points = SpiralStairGeometry.calculate_landing_arc_points(36.0, 90.0, 10)
            >>> len(points)
            10
        """
        points = []
        arc_angle_radians = math.radians(arc_angle_degrees)

        for i in range(steps):
            t = i / (steps - 1)
            angle = arc_angle_radians * t
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            points.append((x, y))

        return points


class IBCCompliance:
    """IBC building code compliance calculations."""

    # IBC 2021 code requirements
    MAX_PICKET_GAP = 4.0  # inches (4-inch sphere rule)
    MIN_TREAD_DEPTH = 6.75  # inches
    MAX_RISER_HEIGHT = 9.5  # inches
    MIN_HEADROOM = 80.0  # inches

    @staticmethod
    def check_picket_spacing(spacing: float) -> Tuple[bool, str]:
        """
        Check if picket spacing meets IBC requirements.

        Args:
            spacing: Gap between pickets in inches

        Returns:
            Tuple of (is_compliant, message)
        """
        is_compliant = spacing <= IBCCompliance.MAX_PICKET_GAP
        message = (
            f"Picket spacing {spacing:.2f}\" is compliant (≤ {IBCCompliance.MAX_PICKET_GAP}\")"
            if is_compliant
            else f"Picket spacing {spacing:.2f}\" exceeds {IBCCompliance.MAX_PICKET_GAP}\" limit"
        )
        return is_compliant, message

    @staticmethod
    def check_tread_depth(depth: float) -> Tuple[bool, str]:
        """Check if tread depth meets IBC requirements."""
        is_compliant = depth >= IBCCompliance.MIN_TREAD_DEPTH
        message = (
            f"Tread depth {depth:.2f}\" is compliant (≥ {IBCCompliance.MIN_TREAD_DEPTH}\")"
            if is_compliant
            else f"Tread depth {depth:.2f}\" is below {IBCCompliance.MIN_TREAD_DEPTH}\" minimum"
        )
        return is_compliant, message

    @staticmethod
    def check_riser_height(height: float) -> Tuple[bool, str]:
        """Check if riser height meets IBC requirements."""
        is_compliant = height <= IBCCompliance.MAX_RISER_HEIGHT
        message = (
            f"Riser height {height:.2f}\" is compliant (≤ {IBCCompliance.MAX_RISER_HEIGHT}\")"
            if is_compliant
            else f"Riser height {height:.2f}\" exceeds {IBCCompliance.MAX_RISER_HEIGHT}\" maximum"
        )
        return is_compliant, message
```

**Step 3**: Create unit tests for geometry calculator

Create `tests/test_geometry_calculator.py`:

```python
"""Unit tests for shared geometry calculator."""
import pytest
import math
from shared.geometry_calculator import SpiralStairGeometry, IBCCompliance


class TestHelixCalculations:
    """Test helix point calculations."""

    def test_helix_basic(self):
        """Test basic helix generation."""
        points = SpiralStairGeometry.calculate_helix_points(
            radius=36.0,
            height=120.0,
            total_rotation_degrees=360.0,
            steps=100
        )

        assert len(points) == 100
        assert points[0] == pytest.approx((36.0, 0.0, 0.0), abs=0.01)
        assert points[-1][2] == pytest.approx(120.0, abs=0.01)

    def test_helix_multiple_turns(self):
        """Test helix with multiple turns."""
        points = SpiralStairGeometry.calculate_helix_points(
            radius=35.625,
            height=180.0,
            total_rotation_degrees=450.0,  # 1.25 turns
            steps=100
        )

        assert len(points) == 100
        # After 1.25 turns, should be at 90 degrees from start
        final_angle = math.atan2(points[-1][1], points[-1][0])
        assert final_angle == pytest.approx(math.radians(90), abs=0.1)


class TestTreadPositions:
    """Test tread position calculations."""

    def test_tread_count(self):
        """Test correct number of treads."""
        config = {
            'outside_diameter': 72.0,
            'tread_count': 12,
            'total_rotation': 360.0,
            'overall_height': 120.0,
            'tread_width': 30.0,
            'tread_depth': 10.0,
            'tread_thickness': 0.25
        }

        treads = SpiralStairGeometry.calculate_tread_positions(config)
        assert len(treads) == 12

    def test_tread_rotation(self):
        """Test tread angular spacing."""
        config = {
            'outside_diameter': 72.0,
            'tread_count': 12,
            'total_rotation': 360.0,
            'overall_height': 120.0,
            'tread_width': 30.0,
            'tread_depth': 10.0,
            'tread_thickness': 0.25
        }

        treads = SpiralStairGeometry.calculate_tread_positions(config)

        # Each tread should be 30 degrees apart (360/12)
        assert treads[0]['rotation_angle'] == pytest.approx(0.0)
        assert treads[1]['rotation_angle'] == pytest.approx(30.0)
        assert treads[11]['rotation_angle'] == pytest.approx(330.0)


class TestIBCCompliance:
    """Test IBC compliance checks."""

    def test_picket_spacing_compliant(self):
        """Test compliant picket spacing."""
        is_compliant, message = IBCCompliance.check_picket_spacing(3.5)
        assert is_compliant
        assert "compliant" in message.lower()

    def test_picket_spacing_noncompliant(self):
        """Test non-compliant picket spacing."""
        is_compliant, message = IBCCompliance.check_picket_spacing(5.0)
        assert not is_compliant
        assert "exceeds" in message.lower()
```

Run tests: `pytest tests/test_geometry_calculator.py -v`

### 5.4 Migration Checklist

For each existing AutoCAD module, extract geometry logic:

- [ ] `center_pole_module.py` → Extract cylinder dimensions
- [ ] `tread_module.py` → Extract tread positioning (done above)
- [ ] `landing_module.py` → Extract arc calculations (done above)
- [ ] `handrail_standard_module.py` → Extract helix calculations (done above)
- [ ] `handrail_midlanding.py` → Extract compound helix logic
- [ ] `vertical_picket_module.py` → Extract spacing (done above)
- [ ] `horizontal_picket_standard_module.py` → Extract horizontal helix logic
- [ ] `horizontal_picket_midlanding_module.py` → Extract midlanding logic
- [ ] `ibc_compliance_module.py` → Extract compliance checks (done above)

---

## 6. Phase 2: Create CadQuery Modules

### 6.1 Purpose

Create new visualization modules that use CadQuery to generate 3D geometry, mirroring the structure of existing AutoCAD modules but outputting CadQuery solids instead of AutoCAD entities.

### 6.2 Module Template

All CadQuery modules follow this structure:

```python
"""
[Component Name] visualization module using CadQuery.

Generates 3D solid geometry for preview mode.
"""
import cadquery as cq
from typing import Dict, Any, Optional
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class [ComponentName]ModuleCQ(BaseStairComponent):
    """CadQuery-based [component] generator for preview mode."""

    def __init__(self, config: Dict[str, Any]):
        """Initialize module with configuration."""
        super().__init__(config)
        self.assembly = cq.Assembly()  # Will hold all parts

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate configuration parameters.

        Reuse existing validation logic from AutoCAD module.
        """
        # Validation logic here
        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate CadQuery geometry.

        Returns:
            CadQuery Assembly containing all component parts
        """
        # Use shared/geometry_calculator.py for calculations
        # Build CadQuery solids
        # Add to self.assembly
        return self.assembly

    def get_required_parameters(self) -> list:
        """Return list of required config keys."""
        return ['param1', 'param2', ...]

    def cleanup(self) -> None:
        """Cleanup resources."""
        self.assembly = cq.Assembly()
```

### 6.3 Example: Center Pole Module (CadQuery)

Create `modules_preview/center_pole_module_cq.py`:

```python
"""
Center pole visualization module using CadQuery.

Generates cylindrical center pole for spiral stair preview.
"""
import cadquery as cq
from typing import Dict, Any
from core.base_component import BaseStairComponent


class CenterPoleModuleCQ(BaseStairComponent):
    """CadQuery-based center pole generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate center pole parameters."""
        required = ['pole_diameter', 'pole_height']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        # Validate ranges
        if config['pole_diameter'] <= 0:
            self.last_error = "Pole diameter must be positive"
            return False

        if config['pole_height'] <= 0:
            self.last_error = "Pole height must be positive"
            return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate center pole cylinder.

        Args:
            config: Must contain:
                - pole_diameter: Diameter in inches
                - pole_height: Height in inches

        Returns:
            CadQuery Assembly with pole
        """
        diameter = config['pole_diameter']
        height = config['pole_height']
        radius = diameter / 2.0

        # Create cylinder centered at origin
        pole = (
            cq.Workplane("XY")
            .circle(radius)
            .extrude(height)
        )

        # Add to assembly with name
        self.assembly.add(pole, name="center_pole", color=cq.Color("silver"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['pole_diameter', 'pole_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
```

### 6.4 Example: Handrail Module (CadQuery)

Create `modules_preview/handrail_standard_module_cq.py`:

```python
"""
Standard handrail visualization module using CadQuery.

Generates helical tube handrail for spiral stair preview.
"""
import cadquery as cq
from typing import Dict, Any
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class HandrailStandardModuleCQ(BaseStairComponent):
    """CadQuery-based standard handrail generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate handrail parameters."""
        required = [
            'outside_diameter',
            'overall_height',
            'total_rotation',
            'handrail_height',
            'handrail_diameter'
        ]

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate helical handrail tube.

        Uses CadQuery's native .helix() and .sweep() operations.

        Args:
            config: Must contain:
                - outside_diameter: Stair diameter (inches)
                - overall_height: Stair height (inches)
                - total_rotation: Total rotation (degrees)
                - handrail_height: Height above treads (inches)
                - handrail_diameter: Tube diameter (inches)

        Returns:
            CadQuery Assembly with handrail
        """
        # Calculate helix parameters
        stair_radius = config['outside_diameter'] / 2.0
        handrail_radius = stair_radius  # Handrail follows stair edge

        total_height = config['overall_height'] + config['handrail_height']
        total_rotation = config['total_rotation']
        handrail_tube_diameter = config['handrail_diameter']
        handrail_tube_radius = handrail_tube_diameter / 2.0

        # Calculate pitch (height per full turn)
        turns = total_rotation / 360.0
        pitch = total_height / turns if turns > 0 else total_height

        # Create helical path and sweep circle along it
        handrail = (
            cq.Workplane("XY")
            .helix(
                pitch=pitch,
                height=total_height,
                radius=handrail_radius,
                angle=total_rotation
            )
            .circle(handrail_tube_radius)
            .sweep()
        )

        # Add to assembly
        self.assembly.add(
            handrail,
            name="handrail_standard",
            color=cq.Color("darkgray")
        )

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return [
            'outside_diameter',
            'overall_height',
            'total_rotation',
            'handrail_height',
            'handrail_diameter'
        ]

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
```

### 6.5 Example: Tread Module (CadQuery)

Create `modules_preview/tread_module_cq.py`:

```python
"""
Tread visualization module using CadQuery.

Generates wedge-shaped treads positioned around spiral.
"""
import cadquery as cq
import math
from typing import Dict, Any
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class TreadModuleCQ(BaseStairComponent):
    """CadQuery-based tread generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate tread parameters."""
        required = [
            'outside_diameter',
            'tread_count',
            'total_rotation',
            'overall_height',
            'tread_width',
            'tread_depth',
            'tread_thickness'
        ]

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate all treads positioned around spiral.

        Returns:
            CadQuery Assembly with all treads
        """
        # Use shared geometry calculator
        tread_data = SpiralStairGeometry.calculate_tread_positions(config)

        for tread in tread_data:
            # Create rectangular tread
            tread_solid = (
                cq.Workplane("XY")
                .box(
                    tread['width'],
                    tread['depth'],
                    tread['thickness'],
                    centered=(True, False, False)
                )
            )

            # Rotate to position
            angle_radians = math.radians(tread['rotation_angle'])
            tread_solid = tread_solid.rotate((0, 0, 0), (0, 0, 1), tread['rotation_angle'])

            # Translate to position
            center = tread['center_point']
            tread_solid = tread_solid.translate(center)

            # Add to assembly
            self.assembly.add(
                tread_solid,
                name=f"tread_{tread['tread_number']}",
                color=cq.Color("lightgray")
            )

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return [
            'outside_diameter',
            'tread_count',
            'total_rotation',
            'overall_height',
            'tread_width',
            'tread_depth',
            'tread_thickness'
        ]

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
```

### 6.6 Creating Remaining Modules

**Modules to create** (follow same pattern):
- [ ] `modules_preview/center_pole_module_cq.py` (done above)
- [ ] `modules_preview/tread_module_cq.py` (done above)
- [ ] `modules_preview/handrail_standard_module_cq.py` (done above)
- [ ] `modules_preview/handrail_midlanding_module_cq.py`
- [ ] `modules_preview/landing_module_cq.py`
- [ ] `modules_preview/vertical_picket_module_cq.py`
- [ ] `modules_preview/horizontal_picket_standard_module_cq.py`
- [ ] `modules_preview/horizontal_picket_midlanding_module_cq.py`
- [ ] `modules_preview/ibc_compliance_module_cq.py`

**For each module**:
1. Copy validation logic from corresponding AutoCAD module
2. Use `shared/geometry_calculator.py` for math
3. Replace AutoCAD API calls with CadQuery operations
4. Return `cq.Assembly` instead of modifying AutoCAD document
5. Add appropriate colors for component type

---

## 7. Phase 3: Integrate PyVista Rendering

### 7.1 Purpose

Create a rendering system that converts CadQuery assemblies to PyVista meshes and displays them with professional lighting and materials.

### 7.2 Visualizer Interface

Create `core/visualizer_interface.py`:

```python
"""
Visualizer interface for preview mode.

Manages CadQuery-to-PyVista conversion and rendering.
"""
import pyvista as pv
import numpy as np
from typing import Dict, Any, List, Optional
import cadquery as cq
from io import BytesIO


class VisualizerInterface:
    """Handles 3D visualization using PyVista."""

    def __init__(self):
        """Initialize visualizer."""
        self.plotter: Optional[pv.Plotter] = None
        self.meshes: Dict[str, pv.PolyData] = {}
        self.assembly: Optional[cq.Assembly] = None

    def set_plotter(self, plotter: pv.Plotter) -> None:
        """Set the PyVista plotter instance."""
        self.plotter = plotter

    def clear(self) -> None:
        """Clear all meshes from scene."""
        if self.plotter:
            self.plotter.clear()
        self.meshes = {}

    def convert_cadquery_to_mesh(
        self,
        cq_shape: cq.Workplane,
        tolerance: float = 0.1
    ) -> pv.PolyData:
        """
        Convert CadQuery shape to PyVista mesh.

        Args:
            cq_shape: CadQuery Workplane or solid
            tolerance: Tessellation tolerance (lower = more detail)

        Returns:
            PyVista PolyData mesh
        """
        # Export to STL format in memory
        stl_buffer = BytesIO()
        cq.exporters.export(cq_shape, stl_buffer, "STL", tolerance=tolerance)
        stl_buffer.seek(0)

        # Read STL into PyVista
        mesh = pv.read(stl_buffer)

        return mesh

    def add_assembly(
        self,
        assembly: cq.Assembly,
        tolerance: float = 0.1
    ) -> None:
        """
        Add entire CadQuery assembly to scene.

        Args:
            assembly: CadQuery Assembly
            tolerance: Tessellation tolerance
        """
        self.assembly = assembly

        if not self.plotter:
            raise RuntimeError("Plotter not set. Call set_plotter() first.")

        # Iterate through assembly components
        for name, shape in assembly.traverse():
            if shape.obj is None:
                continue

            # Convert to mesh
            try:
                mesh = self.convert_cadquery_to_mesh(shape.obj, tolerance)

                # Get color from assembly (if set)
                color = shape.color if hasattr(shape, 'color') else 'lightgray'

                # Add to plotter
                self.plotter.add_mesh(
                    mesh,
                    color=color,
                    metallic=0.7,
                    roughness=0.3,
                    name=name
                )

                # Store mesh reference
                self.meshes[name] = mesh

            except Exception as e:
                print(f"Warning: Failed to convert {name}: {e}")
                continue

    def setup_lighting(self, preset: str = "studio") -> None:
        """
        Configure lighting.

        Args:
            preset: Lighting preset ('studio', 'outdoor', 'presentation')
        """
        if not self.plotter:
            return

        # Remove existing lights
        self.plotter.remove_all_lights()

        if preset == "studio":
            # Three-point lighting
            self.plotter.add_light(pv.Light(
                position=(100, 100, 100),
                intensity=0.7,
                light_type='scene light'
            ))
            self.plotter.add_light(pv.Light(
                position=(-100, -100, 50),
                intensity=0.3,
                light_type='scene light'
            ))
            self.plotter.add_light(pv.Light(
                position=(0, -100, 100),
                intensity=0.4,
                light_type='scene light'
            ))

        elif preset == "outdoor":
            # Sunlight simulation
            self.plotter.add_light(pv.Light(
                position=(200, 200, 300),
                intensity=0.9,
                light_type='scene light'
            ))
            self.plotter.add_light(pv.Light(
                position=(-50, -50, -50),
                intensity=0.2,
                light_type='scene light'
            ))

        elif preset == "presentation":
            # Front-heavy lighting
            self.plotter.add_light(pv.Light(
                position=(0, 0, 200),
                intensity=0.8,
                light_type='scene light'
            ))
            self.plotter.add_light(pv.Light(
                position=(100, 100, 100),
                intensity=0.4,
                light_type='scene light'
            ))

    def set_camera_view(self, view: str = "isometric") -> None:
        """
        Set camera viewpoint.

        Args:
            view: View preset ('isometric', 'top', 'front', 'side')
        """
        if not self.plotter:
            return

        if view == "isometric":
            self.plotter.camera_position = 'iso'
        elif view == "top":
            self.plotter.view_xy()
        elif view == "front":
            self.plotter.view_xz()
        elif view == "side":
            self.plotter.view_yz()

    def export_screenshot(self, filename: str, resolution: tuple = (1920, 1080)) -> None:
        """
        Export screenshot of current view.

        Args:
            filename: Output filename (.png)
            resolution: (width, height) in pixels
        """
        if not self.plotter:
            return

        self.plotter.screenshot(filename, window_size=resolution)

    def export_model(self, filename: str, format: str = "STL") -> None:
        """
        Export 3D model.

        Args:
            filename: Output filename
            format: Export format ('STL', 'OBJ', 'PLY')
        """
        if not self.assembly:
            return

        # Export entire assembly
        cq.exporters.export(self.assembly, filename, format)
```

### 7.3 Material Presets

Add material configuration to visualizer:

```python
# Add to VisualizerInterface class

class MaterialPresets:
    """Predefined material properties."""

    BRUSHED_ALUMINUM = {
        'color': 'silver',
        'metallic': 0.8,
        'roughness': 0.3
    }

    ANODIZED_ALUMINUM = {
        'color': 'darkgray',
        'metallic': 0.9,
        'roughness': 0.2
    }

    PAINTED_ALUMINUM = {
        'color': 'lightgray',
        'metallic': 0.4,
        'roughness': 0.5
    }

    GALVANIZED_STEEL = {
        'color': 'gray',
        'metallic': 0.7,
        'roughness': 0.4
    }

def set_material(self, component_name: str, material: Dict[str, Any]) -> None:
    """
    Apply material properties to component.

    Args:
        component_name: Name of component in assembly
        material: Material property dict (color, metallic, roughness)
    """
    if component_name in self.meshes and self.plotter:
        self.plotter.add_mesh(
            self.meshes[component_name],
            **material,
            name=component_name,
            reset_camera=False
        )
```

---

## 8. Phase 4: Embed in PySide6 UI

### 8.1 Purpose

Integrate PyVista 3D viewer into existing PySide6 UI using pyvistaqt.

### 8.2 Modify Generate Tab

Edit `core/UI/generate_tab.py` to add 3D viewer:

```python
"""
Generate tab with embedded 3D preview.

MODIFIED to support both AutoCAD and Preview modes.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QFrame, QSplitter, QLabel
)
from PySide6.QtCore import Qt, Signal
from pyvistaqt import BackgroundPlotter
import pyvista as pv


class GenerateTab(QWidget):
    """Generate tab with mode selection and 3D preview."""

    generation_requested = Signal(str)  # Emits 'autocad' or 'preview'

    def __init__(self, parent=None):
        super().__init__(parent)
        self.plotter = None
        self.setup_ui()

    def setup_ui(self):
        """Create UI layout."""
        layout = QVBoxLayout(self)

        # Mode selection
        mode_layout = QHBoxLayout()
        self.autocad_button = QPushButton("AutoCAD Production Mode")
        self.preview_button = QPushButton("Preview Mode")

        self.autocad_button.clicked.connect(lambda: self.set_mode('autocad'))
        self.preview_button.clicked.connect(lambda: self.set_mode('preview'))

        mode_layout.addWidget(self.autocad_button)
        mode_layout.addWidget(self.preview_button)
        layout.addLayout(mode_layout)

        # Splitter for controls and viewer
        splitter = QSplitter(Qt.Horizontal)

        # Left side: Control panel
        control_panel = QFrame()
        control_layout = QVBoxLayout(control_panel)

        self.generate_button = QPushButton("Generate Stair")
        self.generate_button.clicked.connect(self.on_generate_clicked)
        control_layout.addWidget(self.generate_button)

        self.status_label = QLabel("Ready")
        control_layout.addWidget(self.status_label)

        control_layout.addStretch()

        # Right side: 3D Viewer (initially hidden)
        self.viewer_frame = QFrame()
        viewer_layout = QVBoxLayout(self.viewer_frame)

        # Embed PyVista
        self.plotter = BackgroundPlotter(self.viewer_frame)
        viewer_layout.addWidget(self.plotter.interactor)

        # Viewer controls
        viewer_controls = QHBoxLayout()

        self.view_iso_btn = QPushButton("Isometric")
        self.view_iso_btn.clicked.connect(lambda: self.plotter.camera_position = 'iso')

        self.view_top_btn = QPushButton("Top")
        self.view_top_btn.clicked.connect(lambda: self.plotter.view_xy())

        self.screenshot_btn = QPushButton("Screenshot")
        self.screenshot_btn.clicked.connect(self.take_screenshot)

        viewer_controls.addWidget(self.view_iso_btn)
        viewer_controls.addWidget(self.view_top_btn)
        viewer_controls.addWidget(self.screenshot_btn)
        viewer_layout.addLayout(viewer_controls)

        # Add to splitter
        splitter.addWidget(control_panel)
        splitter.addWidget(self.viewer_frame)
        splitter.setSizes([300, 900])  # 25% controls, 75% viewer

        layout.addWidget(splitter)

        # Initially hide viewer
        self.viewer_frame.setVisible(False)
        self.current_mode = 'autocad'

    def set_mode(self, mode: str):
        """Set generation mode."""
        self.current_mode = mode

        # Update button styles
        if mode == 'autocad':
            self.autocad_button.setStyleSheet("background-color: #4CAF50; color: white;")
            self.preview_button.setStyleSheet("")
            self.viewer_frame.setVisible(False)
        else:
            self.preview_button.setStyleSheet("background-color: #2196F3; color: white;")
            self.autocad_button.setStyleSheet("")
            self.viewer_frame.setVisible(True)

        self.status_label.setText(f"Mode: {mode.upper()}")

    def on_generate_clicked(self):
        """Handle generate button click."""
        self.generation_requested.emit(self.current_mode)

    def display_assembly(self, assembly, visualizer_interface):
        """
        Display CadQuery assembly in viewer.

        Args:
            assembly: CadQuery Assembly
            visualizer_interface: VisualizerInterface instance
        """
        if not self.plotter:
            return

        # Clear existing
        self.plotter.clear()

        # Set visualizer's plotter
        visualizer_interface.set_plotter(self.plotter)

        # Add assembly
        visualizer_interface.add_assembly(assembly, tolerance=0.1)

        # Setup lighting
        visualizer_interface.setup_lighting(preset="studio")

        # Set camera
        visualizer_interface.set_camera_view("isometric")

        # Reset camera to fit all
        self.plotter.reset_camera()

        self.status_label.setText("Preview generated successfully")

    def take_screenshot(self):
        """Export screenshot of current view."""
        from PySide6.QtWidgets import QFileDialog

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Screenshot",
            "",
            "PNG Image (*.png);;JPEG Image (*.jpg)"
        )

        if filename and self.plotter:
            self.plotter.screenshot(filename, window_size=(1920, 1080))
            self.status_label.setText(f"Screenshot saved: {filename}")
```

### 8.3 Modify Main UI

Edit `core/UI/main_ui.py` to handle mode selection:

```python
# Add to MainUI class initialization

def setup_connections(self):
    """Connect signals between tabs."""
    # Existing connections...

    # NEW: Connect generate tab mode switching
    self.generate_tab.generation_requested.connect(self.on_generation_requested)

def on_generation_requested(self, mode: str):
    """
    Handle generation request.

    Args:
        mode: 'autocad' or 'preview'
    """
    # Collect configuration from all tabs
    config = self.collect_configuration()

    if mode == 'autocad':
        # Existing AutoCAD generation logic
        self.generate_autocad(config)

    elif mode == 'preview':
        # NEW: Preview mode generation
        self.generate_preview(config)

def generate_preview(self, config: dict):
    """
    Generate preview visualization.

    Args:
        config: Configuration dictionary
    """
    from core.visualizer_interface import VisualizerInterface
    from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
    from modules_preview.tread_module_cq import TreadModuleCQ
    from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
    # Import other preview modules...

    import cadquery as cq

    try:
        # Create main assembly
        main_assembly = cq.Assembly()

        # Generate each component
        if config.get('generate_pole', True):
            pole_module = CenterPoleModuleCQ(config)
            if pole_module.validate_parameters(config):
                pole_assembly = pole_module.generate_geometry(config)
                # Merge into main assembly
                for name, shape in pole_assembly.traverse():
                    main_assembly.add(shape.obj, name=name)

        if config.get('generate_treads', True):
            tread_module = TreadModuleCQ(config)
            if tread_module.validate_parameters(config):
                tread_assembly = tread_module.generate_geometry(config)
                for name, shape in tread_assembly.traverse():
                    main_assembly.add(shape.obj, name=name)

        if config.get('generate_handrail', True):
            handrail_module = HandrailStandardModuleCQ(config)
            if handrail_module.validate_parameters(config):
                handrail_assembly = handrail_module.generate_geometry(config)
                for name, shape in handrail_assembly.traverse():
                    main_assembly.add(shape.obj, name=name)

        # Create visualizer
        visualizer = VisualizerInterface()

        # Display in generate tab
        self.generate_tab.display_assembly(main_assembly, visualizer)

    except Exception as e:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(
            self,
            "Preview Error",
            f"Failed to generate preview: {str(e)}"
        )
```

---

## 9. Phase 5: Dual-Mode System

### 9.1 Purpose

Finalize integration so both AutoCAD and Preview modes work seamlessly from the same UI.

### 9.2 Orchestrator Modifications

Edit `core/orchestrator.py`:

```python
"""
Master orchestrator supporting AutoCAD and Preview modes.

MODIFIED to support dual-mode operation.
"""


class MasterStairOrchestrator:
    """Orchestrates stair generation in both AutoCAD and Preview modes."""

    def __init__(self, mode: str = 'autocad'):
        """
        Initialize orchestrator.

        Args:
            mode: 'autocad' or 'preview'
        """
        self.mode = mode
        self.config = {}
        self.interface = None

    def set_mode(self, mode: str):
        """Change operational mode."""
        if mode not in ['autocad', 'preview']:
            raise ValueError(f"Invalid mode: {mode}")
        self.mode = mode

    def initialize_interface(self, config: dict):
        """
        Initialize appropriate interface based on mode.

        Args:
            config: Configuration dictionary
        """
        if self.mode == 'autocad':
            from core.autocad_interface import AutoCADInterface
            self.interface = AutoCADInterface()
            # Existing AutoCAD initialization...

        elif self.mode == 'preview':
            from core.visualizer_interface import VisualizerInterface
            self.interface = VisualizerInterface()
            # No initialization needed for visualizer

    def generate_stair(self, config: dict):
        """
        Generate stair in current mode.

        Args:
            config: Configuration dictionary

        Returns:
            For AutoCAD mode: Success status
            For Preview mode: CadQuery Assembly
        """
        self.config = config
        self.initialize_interface(config)

        if self.mode == 'autocad':
            return self._generate_autocad(config)
        elif self.mode == 'preview':
            return self._generate_preview(config)

    def _generate_autocad(self, config: dict):
        """Generate using existing AutoCAD logic."""
        # Existing implementation...
        pass

    def _generate_preview(self, config: dict):
        """
        Generate using CadQuery modules.

        Returns:
            CadQuery Assembly
        """
        import cadquery as cq
        from modules_preview import (
            center_pole_module_cq,
            tread_module_cq,
            handrail_standard_module_cq,
            # ... other modules
        )

        main_assembly = cq.Assembly()

        # Module execution sequence (same as AutoCAD)
        modules = [
            ('center_pole', center_pole_module_cq.CenterPoleModuleCQ),
            ('treads', tread_module_cq.TreadModuleCQ),
            ('handrail', handrail_standard_module_cq.HandrailStandardModuleCQ),
            # ... other modules
        ]

        for name, ModuleClass in modules:
            try:
                # Check if this component is enabled
                if not config.get(f'generate_{name}', True):
                    continue

                # Instantiate and validate
                module = ModuleClass(config)
                if not module.validate_parameters(config):
                    print(f"Validation failed for {name}: {module.last_error}")
                    continue

                # Generate geometry
                component_assembly = module.generate_geometry(config)

                # Merge into main assembly
                for comp_name, shape in component_assembly.traverse():
                    if shape.obj is not None:
                        main_assembly.add(shape.obj, name=f"{name}_{comp_name}")

            except Exception as e:
                print(f"Error generating {name}: {e}")
                continue

        return main_assembly
```

### 9.3 Launcher Scripts

Create `launch_preview.bat`:

```batch
@echo off
REM Launch New_UI in Preview Mode

REM Set Python path (adjust if needed)
set PYTHON_EXE=python

REM Set preview mode environment variable
set SPIRAL_STAIR_MODE=preview

REM Launch UI
%PYTHON_EXE% core\UI\main_ui.py

pause
```

Create `launch_autocad.bat`:

```batch
@echo off
REM Launch New_UI in AutoCAD Production Mode

REM Set Python path (adjust if needed)
set PYTHON_EXE=python

REM Set AutoCAD mode environment variable
set SPIRAL_STAIR_MODE=autocad

REM Launch UI
%PYTHON_EXE% core\UI\main_ui.py

pause
```

### 9.4 Configuration Additions

Edit `config/default_config.json` to add preview settings:

```json
{
  "basic_parameters": {
    "outside_diameter": 72.0,
    "tread_count": 12,
    "overall_height": 120.0,
    "total_rotation": 360.0
  },

  "preview_settings": {
    "lighting_preset": "studio",
    "material_preset": "brushed_aluminum",
    "mesh_tolerance": 0.1,
    "camera_view": "isometric"
  }
}
```

---

## 10. Testing & Validation

### 10.1 Unit Tests for CadQuery Modules

Create `tests/test_cadquery_modules.py`:

```python
"""Unit tests for CadQuery preview modules."""
import pytest
import cadquery as cq
from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
from modules_preview.tread_module_cq import TreadModuleCQ
from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ


class TestCenterPoleModule:
    """Test CadQuery center pole generation."""

    def test_basic_generation(self):
        """Test basic pole creation."""
        config = {
            'pole_diameter': 6.0,
            'pole_height': 120.0
        }

        module = CenterPoleModuleCQ(config)
        assert module.validate_parameters(config)

        assembly = module.generate_geometry(config)
        assert assembly is not None

        # Check assembly has parts
        parts = list(assembly.traverse())
        assert len(parts) > 0

    def test_validation_failure(self):
        """Test validation catches bad parameters."""
        config = {
            'pole_diameter': -5.0,  # Invalid
            'pole_height': 120.0
        }

        module = CenterPoleModuleCQ(config)
        assert not module.validate_parameters(config)
        assert module.last_error is not None


class TestTreadModule:
    """Test CadQuery tread generation."""

    def test_tread_count(self):
        """Test correct number of treads generated."""
        config = {
            'outside_diameter': 72.0,
            'tread_count': 12,
            'total_rotation': 360.0,
            'overall_height': 120.0,
            'tread_width': 30.0,
            'tread_depth': 10.0,
            'tread_thickness': 0.25
        }

        module = TreadModuleCQ(config)
        assert module.validate_parameters(config)

        assembly = module.generate_geometry(config)

        # Count parts in assembly
        parts = list(assembly.traverse())
        # Should have 12 treads
        assert len([p for p in parts if 'tread_' in p[0]]) == 12


class TestHandrailModule:
    """Test CadQuery handrail generation."""

    def test_helix_creation(self):
        """Test helical handrail generation."""
        config = {
            'outside_diameter': 72.0,
            'overall_height': 120.0,
            'total_rotation': 360.0,
            'handrail_height': 36.0,
            'handrail_diameter': 1.5
        }

        module = HandrailStandardModuleCQ(config)
        assert module.validate_parameters(config)

        assembly = module.generate_geometry(config)
        assert assembly is not None

        # Verify has handrail part
        parts = list(assembly.traverse())
        assert any('handrail' in p[0] for p in parts)
```

Run: `pytest tests/test_cadquery_modules.py -v`

### 10.2 Integration Tests

Create `tests/test_preview_integration.py`:

```python
"""Integration tests for preview mode."""
import pytest
import cadquery as cq
from core.orchestrator import MasterStairOrchestrator


class TestPreviewIntegration:
    """Test full preview workflow."""

    def test_full_stair_generation(self):
        """Test generating complete stair in preview mode."""
        config = {
            'outside_diameter': 72.0,
            'tread_count': 12,
            'total_rotation': 360.0,
            'overall_height': 120.0,
            'tread_width': 30.0,
            'tread_depth': 10.0,
            'tread_thickness': 0.25,
            'pole_diameter': 6.0,
            'pole_height': 120.0,
            'handrail_height': 36.0,
            'handrail_diameter': 1.5,
            'generate_pole': True,
            'generate_treads': True,
            'generate_handrail': True
        }

        orchestrator = MasterStairOrchestrator(mode='preview')
        assembly = orchestrator.generate_stair(config)

        assert assembly is not None
        assert isinstance(assembly, cq.Assembly)

        # Verify has multiple components
        parts = list(assembly.traverse())
        assert len(parts) > 10  # Should have pole + 12 treads + handrail
```

### 10.3 Visual Validation

Create `tests/test_visual_output.py`:

```python
"""Visual validation tests using off-screen rendering."""
import pytest
import pyvista as pv
from core.visualizer_interface import VisualizerInterface
from core.orchestrator import MasterStairOrchestrator


@pytest.mark.visual
class TestVisualOutput:
    """Test visual rendering quality."""

    def test_screenshot_generation(self, tmp_path):
        """Test screenshot export."""
        # Generate stair
        config = {
            'outside_diameter': 72.0,
            'tread_count': 12,
            'total_rotation': 360.0,
            'overall_height': 120.0,
            'tread_width': 30.0,
            'tread_depth': 10.0,
            'tread_thickness': 0.25,
            'pole_diameter': 6.0,
            'pole_height': 120.0,
            'handrail_height': 36.0,
            'handrail_diameter': 1.5,
            'generate_pole': True,
            'generate_treads': True,
            'generate_handrail': True
        }

        orchestrator = MasterStairOrchestrator(mode='preview')
        assembly = orchestrator.generate_stair(config)

        # Create off-screen plotter
        plotter = pv.Plotter(off_screen=True)

        # Render
        visualizer = VisualizerInterface()
        visualizer.set_plotter(plotter)
        visualizer.add_assembly(assembly)
        visualizer.setup_lighting("studio")
        visualizer.set_camera_view("isometric")

        # Export screenshot
        output_file = tmp_path / "test_stair.png"
        visualizer.export_screenshot(str(output_file))

        # Verify file created
        assert output_file.exists()
        assert output_file.stat().st_size > 10000  # At least 10KB
```

Run visual tests: `pytest tests/test_visual_output.py -v -m visual`

---

## 11. Deployment Strategy

### 11.1 PyInstaller Packaging

Create `visualizer.spec`:

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['core/UI/main_ui.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config/*.json', 'config'),
        ('core/UI/icons/*', 'core/UI/icons'),
    ],
    hiddenimports=[
        'cadquery',
        'pyvista',
        'pyvistaqt',
        'vtk',
        'OCP',  # CadQuery OpenCascade dependency
        'numpy',
        'scipy',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SpiralStairVisualizer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='core/UI/icons/app_icon.ico'  # If you have an icon
)
```

Build command:
```bash
pyinstaller visualizer.spec
```

### 11.2 Network Deployment

Update `SmartDeployToNetwork.bat`:

```batch
@echo off
REM Deploy both AutoCAD and Preview modes to network

REM Build standalone executable
echo Building standalone executable...
pyinstaller visualizer.spec

REM Copy to network
echo Copying to network deployment folder...
xcopy /E /Y /I dist\SpiralStairVisualizer.exe network_deployment\

REM Copy launchers
copy launch_preview.bat network_deployment\
copy launch_autocad.bat network_deployment\

echo Deployment complete!
pause
```

### 11.3 User Documentation

Create `network_deployment/README_PREVIEW.txt`:

```
SPIRAL STAIR VISUALIZER - PREVIEW MODE
=======================================

OVERVIEW:
---------
The Preview Mode allows you to visualize spiral stair designs in 3D
without requiring AutoCAD. This is perfect for:
- Estimators calculating costs
- Project managers reviewing designs
- Sales team presenting to clients
- Anyone who needs to see the design but doesn't use CAD

REQUIREMENTS:
-------------
- Windows 10/11
- 4GB RAM minimum (8GB recommended)
- Graphics card with OpenGL 3.2+ (standard on modern PCs)
- NO AutoCAD license required
- NO Python installation required

LAUNCHING PREVIEW MODE:
-----------------------
1. Double-click "launch_preview.bat"
2. The application opens in Preview Mode
3. Configure parameters in the tabs (same as AutoCAD mode)
4. Click "Generate Stair" to create 3D preview
5. Use mouse to rotate, zoom, and pan the view

CONTROLS:
---------
- Left-click drag: Rotate view
- Middle-click drag: Pan view
- Scroll wheel: Zoom in/out
- "Isometric" button: Reset to default view
- "Top" button: View from above
- "Screenshot" button: Export image

EXPORTING:
----------
- Screenshot: Click "Screenshot" button, choose location
- 3D Model: File menu → Export → Choose STL/OBJ format

SWITCHING TO AUTOCAD MODE:
---------------------------
To generate actual AutoCAD drawings for production:
1. Close Preview Mode
2. Double-click "launch_autocad.bat" instead
3. Requires AutoCAD 2025 running with open drawing

TROUBLESHOOTING:
----------------
Q: Viewer is blank after clicking Generate
A: Check that all parameters are filled in all tabs

Q: Application crashes on startup
A: Update graphics drivers, ensure OpenGL 3.2+ support

Q: Preview is slow or choppy
A: Reduce number of treads or close other applications

SUPPORT:
--------
Contact: [Your contact info]
Documentation: See Project_Genesis.md and visualizer.md
```

---

## 12. Troubleshooting Guide

### 12.1 Common Installation Issues

**Problem**: `ModuleNotFoundError: No module named 'OCP'`

**Solution**:
```bash
# CadQuery dependency issue - reinstall
pip uninstall cadquery
pip install cadquery --no-cache-dir
```

---

**Problem**: PyVista window won't open

**Solution**:
```bash
# Qt backend issue
import os
os.environ['QT_API'] = 'pyside6'
```

Or add to `main_ui.py`:
```python
import os
os.environ['QT_API'] = 'pyside6'
```

---

**Problem**: `ImportError: DLL load failed while importing vtk`

**Solution**:
```bash
# VTK binary issue - reinstall with specific version
pip uninstall vtk pyvista
pip install vtk==9.2.6
pip install pyvista==0.43.0
```

---

### 12.2 Runtime Issues

**Problem**: Blank PyVista viewer

**Symptoms**: Viewer window shows but is completely blank

**Diagnosis**:
```python
# Test PyVista separately
import pyvista as pv
sphere = pv.Sphere()
plotter = pv.Plotter()
plotter.add_mesh(sphere)
plotter.show()
# If this works, issue is in assembly conversion
```

**Solutions**:
1. Check assembly is not empty: `len(list(assembly.traverse())) > 0`
2. Verify tolerance: Try `tolerance=0.5` (higher = faster but less detail)
3. Check for geometry errors in CadQuery modules

---

**Problem**: Generation is very slow (>30 seconds)

**Symptoms**: UI freezes during generation

**Solutions**:
1. Use threading (already implemented in generate_tab.py)
2. Reduce mesh tolerance: `tolerance=0.5` instead of `0.1`
3. Simplify geometry: Fewer pickets, lower helix resolution
4. Use fast-simplification: `pip install fast-simplification`

```python
from fast_simplification import simplify_mesh

# After converting to PyVista mesh
simplified = simplify_mesh(mesh, target_reduction=0.5)
```

---

**Problem**: Out of memory errors

**Symptoms**: Application crashes with large stairs (20+ treads)

**Solutions**:
1. Increase mesh tolerance (less detail = less memory)
2. Generate components individually instead of all at once
3. Use mesh simplification
4. Close other applications

---

### 12.3 Visual Quality Issues

**Problem**: Handrail looks faceted/not smooth

**Solution**: Lower tessellation tolerance

```python
# In handrail_standard_module_cq.py
mesh = self.convert_cadquery_to_mesh(handrail, tolerance=0.05)  # Lower = smoother
```

---

**Problem**: Components are misaligned

**Diagnosis**: Check geometry calculator math

**Solution**: Compare with AutoCAD module calculations

```python
# Add debug logging
print(f"Tread position: {tread['center_point']}")
print(f"Rotation angle: {tread['rotation_angle']}")
```

---

**Problem**: Materials look flat/not metallic

**Solution**: Adjust PyVista rendering parameters

```python
plotter.add_mesh(
    mesh,
    color='silver',
    metallic=0.9,  # Increase for more metallic
    roughness=0.1,  # Decrease for shinier
    pbr=True  # Enable physically-based rendering
)
```

---

## 13. Reference Materials

### 13.1 Documentation Links

**CadQuery**:
- Official Docs: https://cadquery.readthedocs.io/
- Examples: https://cadquery.readthedocs.io/en/latest/examples.html
- API Reference: https://cadquery.readthedocs.io/en/latest/apireference.html

**PyVista**:
- Official Docs: https://docs.pyvista.org/
- Examples Gallery: https://docs.pyvista.org/examples/index.html
- Qt Integration: https://docs.pyvista.org/user-guide/jupyter/qt_plotting.html

**pyvistaqt**:
- GitHub: https://github.com/pyvista/pyvistaqt
- Examples: https://qtdocs.pyvista.org/

### 13.2 Internal Project Files

**Reference existing modules**:
- `modules/handrail_standard_module.py` - Helix calculations
- `modules/tread_module.py` - Tread positioning
- `modules/vertical_picket_module.py` - IBC spacing
- `Original_UnAltered/` - Proven algorithms

**Reference documentation**:
- `Project_Genesis.md` - Core philosophy
- `session_handoff.md` - Current status
- `PROJECT_OVERVIEW_FLOWCHART.md` - Architecture
- `Future_Features.md` - Roadmap

### 13.3 Code Examples Summary

**CadQuery Basics**:
```python
# Cylinder
pole = cq.Workplane("XY").circle(3.0).extrude(120.0)

# Box
tread = cq.Workplane("XY").box(30, 10, 0.25)

# Helix with sweep
handrail = (
    cq.Workplane("XY")
    .helix(pitch=144, height=180, radius=36, angle=360)
    .circle(0.75)
    .sweep()
)
```

**PyVista Basics**:
```python
import pyvista as pv

# Create plotter
plotter = pv.Plotter()

# Add mesh
plotter.add_mesh(mesh, color='silver', metallic=0.8)

# Show
plotter.show()
```

**pyvistaqt Integration**:
```python
from pyvistaqt import BackgroundPlotter
from PySide6.QtWidgets import QVBoxLayout, QFrame

frame = QFrame()
layout = QVBoxLayout(frame)
plotter = BackgroundPlotter(frame)
layout.addWidget(plotter.interactor)
```

---

## Appendix A: Complete File Checklist

### New Files to Create

- [ ] `shared/__init__.py`
- [ ] `shared/geometry_calculator.py`
- [ ] `shared/stair_model.py`
- [ ] `modules_preview/__init__.py`
- [ ] `modules_preview/center_pole_module_cq.py`
- [ ] `modules_preview/tread_module_cq.py`
- [ ] `modules_preview/landing_module_cq.py`
- [ ] `modules_preview/handrail_standard_module_cq.py`
- [ ] `modules_preview/handrail_midlanding_module_cq.py`
- [ ] `modules_preview/vertical_picket_module_cq.py`
- [ ] `modules_preview/horizontal_picket_standard_module_cq.py`
- [ ] `modules_preview/horizontal_picket_midlanding_module_cq.py`
- [ ] `modules_preview/ibc_compliance_module_cq.py`
- [ ] `core/visualizer_interface.py`
- [ ] `tests/test_geometry_calculator.py`
- [ ] `tests/test_cadquery_modules.py`
- [ ] `tests/test_preview_integration.py`
- [ ] `tests/test_visual_output.py`
- [ ] `test_visualizer_deps.py`
- [ ] `launch_preview.bat`
- [ ] `launch_autocad.bat`
- [ ] `visualizer.spec`
- [ ] `network_deployment/README_PREVIEW.txt`

### Files to Modify

- [ ] `requirements.txt` - Add CadQuery, PyVista dependencies
- [ ] `core/UI/generate_tab.py` - Embed PyVista viewer
- [ ] `core/UI/main_ui.py` - Add mode switching
- [ ] `core/orchestrator.py` - Support dual modes
- [ ] `config/default_config.json` - Add preview settings

---

## Appendix B: Implementation Timeline

**Week 1**: Foundation
- Install dependencies
- Create `shared/geometry_calculator.py`
- Extract geometry from 3 AutoCAD modules
- Unit tests for geometry calculator

**Week 2**: CadQuery Modules
- Create 4 CadQuery modules (pole, treads, handrail, landing)
- Unit tests for each module
- Integration testing

**Week 3**: Rendering
- Create `visualizer_interface.py`
- Implement PyVista rendering
- Material and lighting presets
- Screenshot export

**Week 4**: UI Integration
- Modify `generate_tab.py` for viewer embedding
- Modify `main_ui.py` for mode switching
- Create remaining 5 CadQuery modules
- End-to-end testing

**Week 5**: Polish & Deploy
- Performance optimization
- Visual quality tuning
- PyInstaller packaging
- Network deployment
- User documentation

---

## Document Revision History

| Date | Version | Changes |
|------|---------|---------|
| 2025-10-07 | 1.0 | Initial comprehensive guide created |

---

**END OF DOCUMENT**

This guide provides complete implementation instructions for adding standalone 3D visualization to the New_UI spiral stair project using CadQuery and PyVista.
