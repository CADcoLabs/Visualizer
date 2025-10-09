"""
Minimal PyVista viewer prototype test.

This test validates the complete CadQuery → PyVista pipeline:
1. Generate CadQuery geometry (center pole)
2. Convert to PyVista mesh
3. Display in interactive 3D viewer
"""
import sys
import cadquery as cq
import pyvista as pv
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.cq_to_pyvista_converter import CadQueryToPyVistaConverter
from modules_preview.center_pole_module_cq import CenterPoleModuleCQ


def test_minimal_viewer():
    """Test minimal viewer with center pole."""
    print("=" * 70)
    print("MINIMAL PYVISTA VIEWER PROTOTYPE TEST")
    print("=" * 70)

    # Step 1: Generate CadQuery geometry
    print("\n[Step 1] Generating center pole geometry with CadQuery...")
    config = {
        'pole_diameter': 5.563,  # inches
        'pole_height': 144.0     # inches (12 feet)
    }

    pole_module = CenterPoleModuleCQ(config)

    if not pole_module.validate_parameters(config):
        print(f"[FAIL] Validation failed: {pole_module.last_error}")
        return False

    assembly = pole_module.generate_geometry(config)
    print(f"[OK] Center pole generated: {config['pole_diameter']}\" diameter, {config['pole_height']}\" height")

    # Step 2: Convert to PyVista mesh
    print("\n[Step 2] Converting CadQuery Assembly to PyVista mesh...")
    try:
        mesh = CadQueryToPyVistaConverter.assembly_to_mesh(assembly)
        print(f"[OK] Mesh created: {mesh.n_points} points, {mesh.n_cells} cells")
    except Exception as e:
        print(f"[FAIL] Conversion failed: {e}")
        return False

    # Step 3: Display in PyVista viewer
    print("\n[Step 3] Launching PyVista 3D viewer...")
    print("\nViewer Controls:")
    print("  - Left Mouse: Rotate")
    print("  - Middle Mouse: Pan")
    print("  - Scroll Wheel: Zoom")
    print("  - 'q': Quit viewer")
    print("\nClose the viewer window to complete the test.\n")

    try:
        plotter = pv.Plotter(window_size=[800, 600])
        plotter.add_mesh(mesh,
                        color='lightgray',
                        show_edges=True,
                        metallic=0.5,
                        roughness=0.3)

        plotter.add_axes()
        plotter.show_grid()
        plotter.camera_position = 'iso'  # Isometric view
        plotter.reset_camera()

        plotter.add_text("Center Pole - Minimal Viewer Test",
                        position='upper_edge',
                        font_size=12)

        plotter.show()

        print("\n[OK] Viewer test completed successfully!")
        return True

    except Exception as e:
        print(f"\n[FAIL] Viewer display failed: {e}")
        return False


if __name__ == "__main__":
    success = test_minimal_viewer()
    sys.exit(0 if success else 1)
