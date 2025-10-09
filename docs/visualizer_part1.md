# Spiral Stair 3D Visualizer Implementation Guide - Part 1

**Document Created**: October 7, 2025
**Purpose**: Comprehensive implementation guide for adding standalone 3D visualization to New_UI project
**Target Audience**: AI assistants and developers implementing the visualizer feature
**Technology Stack**: CadQuery + PyVista + pyvistaqt + PySide6

**NOTE**: This is Part 1 of 2. See `visualizer_part2.md` for Phases 3-5, Testing, Deployment, and Troubleshooting.

---

## Table of Contents (Part 1)

1. [Overview & Purpose](#1-overview--purpose)
2. [Technology Stack Explained](#2-technology-stack-explained)
3. [Architecture Design](#3-architecture-design)
4. [Installation & Dependencies](#4-installation--dependencies)
5. [Phase 1: Extract Geometry Logic](#5-phase-1-extract-geometry-logic)
6. [Phase 2: Create CadQuery Modules](#6-phase-2-create-cadquery-modules)

**Continue to Part 2 for:**
- Phase 3: Integrate PyVista Rendering
- Phase 4: Embed in PySide6 UI
- Phase 5: Dual-Mode System
- Testing & Validation
- Deployment Strategy
- Troubleshooting Guide
- Reference Materials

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
└── visualizer_part1.md                   # THIS DOCUMENT (Part 1)
└── visualizer_part2.md                   # Part 2: Rendering, Testing, Deployment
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

**END OF PART 1**

**Continue to `visualizer_part2.md` for:**
- Phase 3: Integrate PyVista Rendering
- Phase 4: Embed in PySide6 UI
- Phase 5: Dual-Mode System
- Testing & Validation
- Deployment Strategy
- Troubleshooting Guide
- Reference Materials
