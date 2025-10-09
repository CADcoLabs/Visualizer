"""
Test PyVista embedded in PySide6 Qt widget using pyvistaqt.

This validates the pyvistaqt BackgroundPlotter for future UI integration.
"""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
import pyvista as pv
from pyvistaqt import BackgroundPlotter

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.cq_to_pyvista_converter import CadQueryToPyVistaConverter
from modules_preview.center_pole_module_cq import CenterPoleModuleCQ


class ViewerTestWindow(QMainWindow):
    """Test window with embedded PyVista viewer."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyVistaQt Embedded Viewer Test")
        self.setGeometry(100, 100, 1000, 700)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Create PyVista BackgroundPlotter (embedded in Qt)
        self.plotter = BackgroundPlotter(show=False)
        layout.addWidget(self.plotter)

        # Generate and display geometry
        self.generate_geometry()

    def generate_geometry(self):
        """Generate and display center pole."""
        config = {
            'pole_diameter': 5.563,
            'pole_height': 144.0
        }

        pole_module = CenterPoleModuleCQ(config)
        assembly = pole_module.generate_geometry(config)
        mesh = CadQueryToPyVistaConverter.assembly_to_mesh(assembly)

        self.plotter.add_mesh(mesh,
                             color='lightgray',
                             show_edges=True,
                             metallic=0.5,
                             roughness=0.3)

        self.plotter.add_axes()
        self.plotter.show_grid()
        self.plotter.camera_position = 'iso'
        self.plotter.reset_camera()


def test_pyvistaqt_widget():
    """Test PyVista Qt widget integration."""
    print("=" * 70)
    print("PYVISTAQT WIDGET INTEGRATION TEST")
    print("=" * 70)
    print("\nLaunching Qt application with embedded PyVista viewer...")
    print("Close the window to complete the test.\n")

    app = QApplication.instance() or QApplication(sys.argv)
    window = ViewerTestWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    exit_code = test_pyvistaqt_widget()
    sys.exit(exit_code)
