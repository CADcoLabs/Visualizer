"""
Full stair PyVista viewer prototype.

Generates and displays a complete spiral stair assembly:
- Center pole
- Multiple treads
- Handrails (if implemented)
"""
import sys
import cadquery as cq
import pyvista as pv
from pathlib import Path
import json

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.cq_to_pyvista_converter import CadQueryToPyVistaConverter
from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
# Import additional modules as they become available:
# from modules_preview.tread_module_cq import TreadModuleCQ


def load_default_config():
    """Load default configuration."""
    config_path = project_root / "config" / "default_config.json"
    with open(config_path, 'r') as f:
        return json.load(f)


def test_full_stair_viewer():
    """Test full stair viewer with all components."""
    print("=" * 70)
    print("FULL STAIR PYVISTA VIEWER PROTOTYPE TEST")
    print("=" * 70)

    # Load configuration
    print("\n[Step 1] Loading configuration...")
    config = load_default_config()
    basic_params = config['basic_parameters']

    print(f"  - Outside Diameter: {basic_params['outside_diameter']}")
    print(f"  - Height: {basic_params['overall_height']}")
    print(f"  - Rotation: {basic_params['total_rotation']} deg")
    print(f"  - Clockwise: {basic_params['is_clockwise']}")

    # Create combined assembly
    print("\n[Step 2] Generating stair components...")
    master_assembly = cq.Assembly()

    # Generate center pole
    pole_config = {
        'pole_diameter': basic_params['center_pole_diameter'],
        'pole_height': basic_params['overall_height']
    }
    pole_module = CenterPoleModuleCQ(pole_config)
    pole_assembly = pole_module.generate_geometry(pole_config)
    print(f"  [OK] Center pole generated")

    # Add pole to master assembly
    for name, component in pole_assembly.traverse():
        if component.obj is not None:
            master_assembly.add(component.obj, name=name)

    # TODO: Add treads when tread_module_cq is ready
    # TODO: Add handrails when handrail modules are ready

    # Convert to mesh
    print("\n[Step 3] Converting to PyVista mesh...")
    mesh = CadQueryToPyVistaConverter.assembly_to_mesh(master_assembly)
    print(f"  [OK] Mesh: {mesh.n_points} points, {mesh.n_cells} cells")

    # Display
    print("\n[Step 4] Launching 3D viewer...")
    plotter = pv.Plotter(window_size=[1200, 800])

    # Add mesh with metallic aluminum appearance
    plotter.add_mesh(mesh,
                    color='#D3D3D3',  # Light gray (aluminum)
                    show_edges=True,
                    metallic=0.7,
                    roughness=0.4,
                    edge_color='gray')

    # Add lighting
    plotter.add_light(pv.Light(position=(100, 100, 100), intensity=0.8))
    plotter.add_light(pv.Light(position=(-100, -100, 100), intensity=0.5))

    # Camera and axes
    plotter.add_axes()
    plotter.show_grid()
    plotter.camera_position = 'iso'
    plotter.reset_camera()

    # Title
    plotter.add_text("Spiral Stair Preview - Full Assembly",
                    position='upper_edge',
                    font_size=14,
                    color='black')

    plotter.show()

    print("\n[OK] Full stair viewer test completed!")
    return True


if __name__ == "__main__":
    success = test_full_stair_viewer()
    sys.exit(0 if success else 1)