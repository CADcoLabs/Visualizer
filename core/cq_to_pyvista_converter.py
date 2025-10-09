"""CadQuery to PyVista mesh converter."""
import cadquery as cq
import pyvista as pv
import tempfile
import os
from typing import Optional

class CadQueryToPyVistaConverter:
    """Converts CadQuery Assembly to PyVista PolyData meshes."""

    @staticmethod
    def assembly_to_mesh(assembly: cq.Assembly,
                         linear_deflection: float = 0.1,
                         angular_deflection: float = 0.1) -> pv.PolyData:
        """
        Convert CadQuery Assembly to PyVista mesh via STL export.

        Args:
            assembly: CadQuery Assembly object
            linear_deflection: Mesh tessellation quality (smaller = finer)
            angular_deflection: Angular tessellation quality (smaller = finer)

        Returns:
            PyVista PolyData mesh
        """
        # Create temporary STL file
        with tempfile.NamedTemporaryFile(suffix='.stl', delete=False) as tmp:
            stl_path = tmp.name

        try:
            # Export assembly to STL
            assembly.save(stl_path,
                         exportType='STL',
                         tolerance=linear_deflection,
                         angularTolerance=angular_deflection)

            # Load STL into PyVista
            mesh = pv.read(stl_path)

            return mesh

        finally:
            # Clean up temporary file
            if os.path.exists(stl_path):
                os.remove(stl_path)

    @staticmethod
    def workplane_to_mesh(workplane: cq.Workplane,
                         linear_deflection: float = 0.1) -> pv.PolyData:
        """
        Convert CadQuery Workplane to PyVista mesh.

        Args:
            workplane: CadQuery Workplane containing solid
            linear_deflection: Mesh tessellation quality

        Returns:
            PyVista PolyData mesh
        """
        # Create temporary assembly
        assembly = cq.Assembly()
        assembly.add(workplane, name="part")

        return CadQueryToPyVistaConverter.assembly_to_mesh(
            assembly, linear_deflection=linear_deflection
        )