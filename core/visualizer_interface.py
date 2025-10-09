"""
PyVista visualizer interface for CadQuery assemblies.

Converts CadQuery solid geometry to PyVista triangular meshes with
materials, lighting, and camera controls for 3D visualization.
"""

import cadquery as cq
import pyvista as pv
import numpy as np
import tempfile
import os
import logging
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class MaterialProperties:
    """Material properties for realistic rendering."""
    name: str
    color: Tuple[float, float, float]  # RGB 0-1
    metallic: float = 0.5  # 0 = non-metallic, 1 = fully metallic
    roughness: float = 0.3  # 0 = smooth, 1 = rough
    specular: float = 0.5  # Specular reflection


@dataclass
class LightingPreset:
    """Lighting configuration for different rendering scenarios."""
    name: str
    light_positions: List[Tuple[float, float, float]]
    light_intensities: List[float]
    light_colors: List[Tuple[float, float, float]]
    ambient_intensity: float = 0.3


class VisualizerInterface:
    """
    CadQuery to PyVista conversion and rendering coordinator.
    
    Handles:
    - CadQuery Assembly to PyVista mesh conversion
    - Material assignment and rendering properties
    - Lighting preset management
    - Camera positioning and controls
    - Export functionality (screenshots, 3D models)
    """
    
    def __init__(self):
        self.logger = logging.getLogger("core.visualizer_interface")
        self.plotter = None
        self.mesh_cache = {}
        self.current_assembly = None
        
        # Define material presets
        self.materials = self._create_material_presets()
        
        # Define lighting presets
        self.lighting_presets = self._create_lighting_presets()
        
        self.logger.info("Visualizer interface initialized")
    
    def _create_material_presets(self) -> Dict[str, MaterialProperties]:
        """Create predefined material presets for stair components."""
        return {
            # Aluminum materials
            "brushed_aluminum": MaterialProperties(
                name="Brushed Aluminum",
                color=(0.85, 0.85, 0.88),
                metallic=0.9,
                roughness=0.4,
                specular=0.6
            ),
            "anodized_aluminum": MaterialProperties(
                name="Anodized Aluminum", 
                color=(0.82, 0.82, 0.84),
                metallic=0.85,
                roughness=0.25,
                specular=0.7
            ),
            "painted_aluminum": MaterialProperties(
                name="Painted Aluminum",
                color=(0.9, 0.9, 0.9),
                metallic=0.3,
                roughness=0.5,
                specular=0.4
            ),
            "galvanized_steel": MaterialProperties(
                name="Galvanized Steel",
                color=(0.75, 0.75, 0.78),
                metallic=0.95,
                roughness=0.35,
                specular=0.8
            ),
            
            # Component-specific materials
            "center_pole": MaterialProperties(
                name="Center Pole",
                color=(0.82, 0.82, 0.84),
                metallic=0.9,
                roughness=0.3,
                specular=0.7
            ),
            "treads": MaterialProperties(
                name="Treads",
                color=(0.85, 0.85, 0.88),
                metallic=0.8,
                roughness=0.4,
                specular=0.6
            ),
            "handrails": MaterialProperties(
                name="Handrails",
                color=(0.8, 0.8, 0.82),
                metallic=0.85,
                roughness=0.25,
                specular=0.7
            ),
            "pickets": MaterialProperties(
                name="Pickets",
                color=(0.82, 0.82, 0.84),
                metallic=0.8,
                roughness=0.3,
                specular=0.6
            ),
            "landing": MaterialProperties(
                name="Landing Platform",
                color=(0.85, 0.85, 0.88),
                metallic=0.75,
                roughness=0.4,
                specular=0.5
            ),
            
            # IBC compliance visualization
            "compliance_good": MaterialProperties(
                name="Compliant",
                color=(0.2, 0.8, 0.2),  # Green
                metallic=0.1,
                roughness=0.6,
                specular=0.3
            ),
            "compliance_warning": MaterialProperties(
                name="Warning",
                color=(1.0, 0.8, 0.0),  # Yellow
                metallic=0.1,
                roughness=0.6,
                specular=0.3
            ),
            "compliance_error": MaterialProperties(
                name="Non-Compliant",
                color=(0.8, 0.2, 0.2),  # Red
                metallic=0.1,
                roughness=0.6,
                specular=0.3
            )
        }
    
    def _create_lighting_presets(self) -> Dict[str, LightingPreset]:
        """Create predefined lighting configurations."""
        return {
            "studio": LightingPreset(
                name="Studio Lighting",
                light_positions=[
                    (5, 5, 5),    # Key light
                    (-3, 5, 3),   # Fill light  
                    (0, -3, 4)    # Rim light
                ],
                light_intensities=[1.0, 0.6, 0.4],
                light_colors=[(1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)],
                ambient_intensity=0.3
            ),
            "outdoor": LightingPreset(
                name="Outdoor Sunlight",
                light_positions=[
                    (10, 10, 10),  # Sun
                    (-5, 3, 2),    # Sky light
                    (0, -5, 3)     # Ground reflection
                ],
                light_intensities=[1.2, 0.3, 0.2],
                light_colors=[(1.0, 0.95, 0.8), (0.8, 0.9, 1.0), (0.9, 0.8, 0.7)],
                ambient_intensity=0.4
            ),
            "presentation": LightingPreset(
                name="Presentation Front Lighting",
                light_positions=[
                    (3, 2, 4),     # Main front light
                    (-2, 3, 3),    # Side fill
                    (0, 0, 5)      # Top light
                ],
                light_intensities=[0.8, 0.4, 0.3],
                light_colors=[(1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)],
                ambient_intensity=0.5
            )
        }
    
    def cadquery_to_pyvista(self, assembly: cq.Assembly) -> pv.PolyData:
        """
        Convert CadQuery Assembly to PyVista mesh.
        
        Args:
            assembly: CadQuery Assembly object
            
        Returns:
            PyVista PolyData mesh with named components
        """
        self.logger.info("Converting CadQuery Assembly to PyVista mesh")
        
        # Create temporary directory for STL export
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Export each component as STL
            stl_files = []
            component_names = []
            
            for key, obj in assembly.objects.items():
                # Debug: Check what type obj actually is
                self.logger.info(f"Assembly object key: {key}, type: {type(obj)}")
                
                # Get component name from key (remove path-like prefixes)
                if '/' in key:
                    name = key.split('/')[-1]  # Get last part of path
                else:
                    name = key
                
                # Get the actual shape from the assembly object
                if hasattr(obj, 'obj') and obj.obj is not None:
                    # CadQuery Assembly object with wrapped Solid/Shape
                    shape = obj.obj
                    self.logger.info(f"Found shape object: {type(shape)} for component: {name}")
                elif hasattr(obj, 'shapes') and obj.shapes:
                    # Multiple shapes in assembly
                    shape = obj.shapes[0]  # Take first shape
                else:
                    # Skip if no shape found
                    self.logger.warning(f"No shape found for component: {name}")
                    continue
                
                # Export to STL file
                stl_file = temp_path / f"{name}.stl"
                cq.exporters.export(shape, str(stl_file))
                
                stl_files.append(stl_file)
                component_names.append(name)
            
            # Load all STL files and combine into single mesh
            meshes = []
            for stl_file, name in zip(stl_files, component_names):
                mesh = pv.read(str(stl_file))
                mesh.field_data["component_name"] = [name]
                meshes.append(mesh)
            
            # Combine all meshes
            if meshes:
                combined_mesh = meshes[0]
                for mesh in meshes[1:]:
                    combined_mesh = combined_mesh + mesh
                
                self.logger.info(f"Successfully converted {len(meshes)} components to PyVista mesh")
                return combined_mesh
            else:
                raise ValueError("No components found in CadQuery Assembly")
    
    def apply_materials(self, mesh: pv.PolyData, material_mapping: Dict[str, str]) -> pv.PolyData:
        """
        Apply materials to mesh components.
        
        Args:
            mesh: PyVista mesh
            material_mapping: Dictionary mapping component names to material names
            
        Returns:
            Mesh with applied materials
        """
        self.logger.info("Applying materials to mesh components")
        
        # Create arrays for material properties
        colors = np.zeros((mesh.n_points, 3))
        metallic = np.zeros(mesh.n_points)
        roughness = np.zeros(mesh.n_points)
        specular = np.zeros(mesh.n_points)
        
        # Apply materials per component
        component_names = mesh.field_data.get("component_name", [])
        
        for i, component_name in enumerate(component_names):
            # Get material name for this component
            material_name = material_mapping.get(component_name, "brushed_aluminum")
            material = self.materials.get(material_name, self.materials["brushed_aluminum"])
            
            # Apply material properties (simplified - in practice would need proper mapping)
            colors[:] = material.color
            metallic[:] = material.metallic
            roughness[:] = material.roughness
            specular[:] = material.specular
        
        # Add material properties to mesh
        mesh["color"] = colors
        mesh["metallic"] = metallic
        mesh["roughness"] = roughness
        mesh["specular"] = specular
        
        return mesh
    
    def setup_lighting(self, plotter: pv.Plotter, preset_name: str = "studio") -> None:
        """
        Apply lighting preset to plotter.
        
        Args:
            plotter: PyVista plotter
            preset_name: Name of lighting preset
        """
        if preset_name not in self.lighting_presets:
            preset_name = "studio"
        
        preset = self.lighting_presets[preset_name]
        self.logger.info(f"Applying lighting preset: {preset.name}")
        
        # Clear existing lights (PyVista doesn't have clear_lights, so we just add new ones)
        # plotter.clear_lights()  # Not available in current PyVista version
        
        # Add lights from preset
        for i, (pos, intensity, color) in enumerate(zip(
            preset.light_positions, 
            preset.light_intensities, 
            preset.light_colors
        )):
            plotter.add_light(
                pv.Light(
                    position=pos,
                    focal_point=(0, 0, 0),
                    color=color,
                    intensity=intensity
                )
            )
        
        # Set ambient lighting
        plotter.enable_shadows()
    
    def visualize_stair(self, 
                       assembly: cq.Assembly, 
                       lighting: str = "studio",
                       material_mapping: Optional[Dict[str, str]] = None,
                       show_axes: bool = True,
                       background: str = "white") -> pv.Plotter:
        """
        Create 3D visualization of stair assembly.
        
        Args:
            assembly: CadQuery Assembly of stair components
            lighting: Lighting preset name
            material_mapping: Component name to material name mapping
            show_axes: Whether to show coordinate axes
            background: Background color
            
        Returns:
            PyVista plotter with rendered stair
        """
        self.logger.info("Creating 3D visualization of stair assembly")
        
        # Convert to PyVista mesh
        mesh = self.cadquery_to_pyvista(assembly)
        
        # Apply materials
        if material_mapping is None:
            material_mapping = {
                "center_pole": "center_pole",
                "tread_*": "treads", 
                "handrail_*": "handrails",
                "picket_*": "pickets",
                "landing": "landing",
                "ibc_*": "compliance_good"
            }
        
        mesh = self.apply_materials(mesh, material_mapping)
        
        # Create plotter
        plotter = pv.Plotter(window_size=[1200, 800])
        plotter.set_background(background)
        
        # Add mesh to plotter
        actor = plotter.add_mesh(
            mesh, 
            show_edges=False,
            smooth_shading=True,
            lighting=True
        )
        
        # Setup lighting
        self.setup_lighting(plotter, lighting)
        
        # Add optional elements
        if show_axes:
            plotter.add_axes()
        
        # Set camera to good viewing angle
        plotter.view_isometric()
        
        # Add help text
        help_text = """
        Controls:
        - Left Mouse: Rotate
        - Right Mouse: Zoom  
        - Middle Mouse: Pan
        - 'r': Reset camera
        - 's': Screenshot
        """
        plotter.add_text(help_text, position="lower_left", font_size=10)
        
        self.current_assembly = assembly
        self.plotter = plotter
        
        return plotter
    
    def export_screenshot(self, filename: str, width: int = 1920, height: int = 1080) -> bool:
        """
        Export current view as screenshot.
        
        Args:
            filename: Output filename
            width: Image width in pixels
            height: Image height in pixels
            
        Returns:
            True if successful, False otherwise
        """
        if self.plotter is None:
            self.logger.error("No active plotter for screenshot export")
            return False
        
        try:
            self.plotter.screenshot(filename, window_size=[width, height])
            self.logger.info(f"Screenshot exported: {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to export screenshot: {e}")
            return False
    
    def export_3d_model(self, filename: str, format: str = "stl") -> bool:
        """
        Export current assembly as 3D model file.
        
        Args:
            filename: Output filename
            format: Export format (stl, obj, ply)
            
        Returns:
            True if successful, False otherwise
        """
        if self.current_assembly is None:
            self.logger.error("No assembly available for 3D export")
            return False
        
        try:
            if format.lower() == "stl":
                cq.exporters.export(self.current_assembly, filename)
            else:
                # For other formats, use PyVista
                mesh = self.cadquery_to_pyvista(self.current_assembly)
                mesh.save(filename)
            
            self.logger.info(f"3D model exported: {filename}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to export 3D model: {e}")
            return False
    
    def get_available_materials(self) -> List[str]:
        """Get list of available material presets."""
        return list(self.materials.keys())
    
    def get_available_lighting_presets(self) -> List[str]:
        """Get list of available lighting presets."""
        return list(self.lighting_presets.keys())
    
    def cleanup(self) -> None:
        """Clean up resources."""
        if self.plotter:
            self.plotter.close()
            self.plotter = None
        
        self.current_assembly = None
        self.mesh_cache.clear()
        self.logger.info("Visualizer interface cleaned up")
