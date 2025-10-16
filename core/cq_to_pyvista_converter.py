"""CadQuery to PyVista mesh converter."""
import cadquery as cq
import pyvista as pv
import tempfile
import os
from typing import Optional, Tuple

class CadQueryToPyVistaConverter:
    """Converts CadQuery Assembly to PyVista PolyData meshes."""

    @staticmethod
    def assembly_to_mesh(assembly: cq.Assembly,
                         linear_deflection: float = 0.1,
                         angular_deflection: float = 0.1) -> Tuple[pv.PolyData, pv.PolyData]:
        """
        Convert CadQuery Assembly to PyVista mesh and extract feature edges.

        Args:
            assembly: CadQuery Assembly object
            linear_deflection: Mesh tessellation quality (smaller = finer)
            angular_deflection: Angular tessellation quality (smaller = finer)

        Returns:
            A tuple containing:
            - main_mesh (pv.PolyData): The full, standard mesh.
            - edge_mesh (pv.PolyData): A mesh containing only the feature edges.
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
            main_mesh = pv.read(stl_path)

            # Extract feature edges
            edge_mesh = main_mesh.extract_feature_edges(feature_angle=45)

            return main_mesh, edge_mesh

        finally:
            # Clean up temporary file
            if os.path.exists(stl_path):
                os.remove(stl_path)

    @staticmethod
    def workplane_to_mesh(workplane: cq.Workplane,
                         linear_deflection: float = 0.1) -> Tuple[pv.PolyData, pv.PolyData]:
        """
        Convert CadQuery Workplane to PyVista mesh and extract feature edges.

        Args:
            workplane: CadQuery Workplane containing solid
            linear_deflection: Mesh tessellation quality

        Returns:
            A tuple containing:
            - main_mesh (pv.PolyData): The full, standard mesh.
            - edge_mesh (pv.PolyData): A mesh containing only the feature edges.
        """
        # Create temporary assembly
        assembly = cq.Assembly()
        assembly.add(workplane, name="part")

        return CadQueryToPyVistaConverter.assembly_to_mesh(
            assembly, linear_deflection=linear_deflection
        )