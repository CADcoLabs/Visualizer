# Spiral Stair 3D Visualizer Implementation Guide - Part 2

**Document Created**: October 7, 2025
**Purpose**: Comprehensive implementation guide for adding standalone 3D visualization to New_UI project
**Target Audience**: AI assistants and developers implementing the visualizer feature
**Technology Stack**: CadQuery + PyVista + pyvistaqt + PySide6

**NOTE**: This is Part 2 of 2. See `visualizer_part1.md` for Overview, Architecture, Installation, and Phases 1-2.

---

## Table of Contents (Part 2)

7. [Phase 3: Integrate PyVista Rendering](#7-phase-3-integrate-pyvista-rendering)
8. [Phase 4: Embed in PySide6 UI](#8-phase-4-embed-in-pyside6-ui)
9. [Phase 5: Dual-Mode System](#9-phase-5-dual-mode-system)
10. [Testing & Validation](#10-testing--validation)
11. [Deployment Strategy](#11-deployment-strategy)
12. [Troubleshooting Guide](#12-troubleshooting-guide)
13. [Reference Materials](#13-reference-materials)

**See Part 1 for:**
- Overview & Purpose
- Technology Stack Explained
- Architecture Design
- Installation & Dependencies
- Phase 1: Extract Geometry Logic
- Phase 2: Create CadQuery Modules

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
Documentation: See Project_Genesis.md and visualizer_part1.md/visualizer_part2.md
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
| 2025-10-07 | 1.0 | Initial comprehensive guide created (Part 2) |

---

**END OF PART 2**

**See Part 1 (`visualizer_part1.md`) for:**
- Overview & Purpose
- Technology Stack Explained
- Architecture Design
- Installation & Dependencies
- Phase 1: Extract Geometry Logic
- Phase 2: Create CadQuery Modules

---

**This completes the comprehensive implementation guide for adding standalone 3D visualization to the New_UI spiral stair project using CadQuery and PyVista.**
