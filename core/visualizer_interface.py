"""
PyVista visualizer interface for CadQuery assemblies.

Converts CadQuery solid geometry to PyVista triangular meshes with
materials, lighting, and camera controls for 3D visualization.
"""

# Optional CadQuery import
try:
    import cadquery as cq
    CADQUERY_AVAILABLE = True
except ImportError:
    CADQUERY_AVAILABLE = False
    cq = None

import pyvista as pv
import numpy as np
import tempfile
import os
import logging
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

# PySide6 imports for Qt integration
try:
    from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QComboBox, QSlider, QCheckBox, QGroupBox, QGridLayout, QSpinBox, QDoubleSpinBox, QFileDialog, QMessageBox, QProgressBar
    from PySide6.QtCore import Qt, Signal, QObject, QThread
    pyqtSignal = Signal  # Alias for compatibility
    from PySide6.QtGui import QFont, QPixmap
    from pyvistaqt import QtInteractor, BackgroundPlotter
    PYSIDE6_AVAILABLE = True
except ImportError:
    PYSIDE6_AVAILABLE = False
    QWidget = object
    QtInteractor = object
    BackgroundPlotter = object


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


class VisualizerInterface(QObject if PYSIDE6_AVAILABLE else object):
    """
    CadQuery to PyVista conversion and rendering coordinator.
    
    Handles:
    - CadQuery Assembly to PyVista mesh conversion
    - Material assignment and rendering properties
    - Lighting preset management
    - Camera positioning and controls
    - Export functionality (screenshots, 3D models)
    - PySide6 Qt widget integration
    """
    
    # Qt signals for UI integration
    if PYSIDE6_AVAILABLE:
        rendering_started = pyqtSignal()
        rendering_completed = pyqtSignal(bool)  # success flag
        screenshot_taken = pyqtSignal(str)  # filename
        model_exported = pyqtSignal(str, str)  # filename, format
        status_updated = pyqtSignal(str)  # status message
    
    def __init__(self):
        super().__init__() if PYSIDE6_AVAILABLE else None
        self.logger = logging.getLogger("core.visualizer_interface")
        self.plotter = None
        self.mesh_cache = {}
        self.current_assembly = None
        self.qt_widget = None
        self.background_plotter = None
        self.current_lighting = "studio"
        self.current_material_mapping = {}

        # Define material presets
        self.materials = self._create_material_presets()

        # Define lighting presets
        self.lighting_presets = self._create_lighting_presets()

        self.PYSIDE6_AVAILABLE = PYSIDE6_AVAILABLE
        self.CADQUERY_AVAILABLE = CADQUERY_AVAILABLE
        self.logger.info(f"Visualizer interface initialized - PySide6 {'available' if PYSIDE6_AVAILABLE else 'not available'}, CadQuery {'available' if CADQUERY_AVAILABLE else 'not available'}")
    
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
    
    def cadquery_to_pyvista(self, assembly) -> pv.PolyData:
        """
        Convert CadQuery Assembly to PyVista mesh.
        
        Args:
            assembly: CadQuery Assembly object
            
        Returns:
            PyVista PolyData mesh with named components and colors
        """
        self.logger.info("Converting CadQuery Assembly to PyVista mesh")
        
        # Create temporary directory for STL export
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Export each component as STL with color information
            stl_files = []
            component_names = []
            component_colors = []
            visited_assemblies = set()  # Track visited assembly objects to prevent infinite recursion

            # Create a helper function to recursively process assembly objects
            def process_assembly_recursive(assembly_obj, parent_path=""):
                """Recursively process assembly objects to extract all shapes."""
                # Prevent infinite recursion by tracking visited assembly objects
                assembly_id = id(assembly_obj)
                if assembly_id in visited_assemblies:
                    self.logger.debug(f"Skipping already visited assembly: {parent_path}")
                    return
                visited_assemblies.add(assembly_id)

                for key, obj in assembly_obj.objects.items():
                    # Construct the full path for this object
                    if parent_path:
                        current_path = f"{parent_path}/{key}"
                    else:
                        current_path = key

                    # Get the component name from the path (last part after the last '/')
                    component_name = current_path.split('/')[-1]

                    # Handle different types of objects in assembly
                    if hasattr(obj, 'obj') and obj.obj is not None:
                        if isinstance(obj.obj, cq.Assembly):
                            # Nested assembly - process recursively
                            self.logger.debug(f"Found nested assembly for component: {current_path}")
                            process_assembly_recursive(obj.obj, current_path)
                        elif isinstance(obj.obj, (cq.Shape, cq.occ_impl.shapes.Shape)):
                            # Single shape (could be Solid, Compound, etc.)
                            shape = obj.obj
                            self.logger.debug(f"Found shape object: {type(shape)} for component: {current_path}")
                            # Export to STL file - extract leaf name for file
                            leaf_name = key.split('/')[-1] if '/' in key else key
                            stl_file = temp_path / f"{leaf_name}.stl"
                            cq.exporters.export(shape, str(stl_file))
                            stl_files.append(stl_file)
                            component_names.append(leaf_name)
                            
                            # Get color from the assembly object if available
                            color = getattr(obj, 'color', None)
                            if color is not None:
                                # Convert CadQuery color to RGB tuple if possible
                                if isinstance(color, cq.Color):
                                    # CadQuery color object - use toTuple() method
                                    rgba_values = color.toTuple()
                                    if len(rgba_values) >= 3:
                                        rgb_color = (rgba_values[0], rgba_values[1], rgba_values[2])
                                    else:
                                        # Default to gray if not enough values
                                        rgb_color = (0.8, 0.8, 0.8)
                                else:
                                    # Assume it's already a tuple or RGB values
                                    if isinstance(color, tuple) and len(color) >= 3:
                                        rgb_color = (color[0], color[1], color[2])
                                    else:
                                        # Default to gray if color can't be determined
                                        rgb_color = (0.8, 0.8, 0.8)
                            else:
                                # Default to gray if no color specified
                                rgb_color = (0.8, 0.8, 0.8)
                            component_colors.append(rgb_color)
                        
                        else:
                            self.logger.debug(f"Object is neither Assembly nor Shape: {type(obj.obj)} for component: {current_path}")
                    elif hasattr(obj, 'val') and hasattr(obj.val, '__call__'):
                        # Handle objects with val() method that returns shape
                        try:
                            shape = obj.val()
                            if isinstance(shape, (cq.Shape, cq.occ_impl.shapes.Shape)):
                                self.logger.debug(f"Found shape object via val(): {type(shape)} for component: {current_path}")
                                # Export to STL file
                                leaf_name = key.split('/')[-1] if '/' in key else key
                                stl_file = temp_path / f"{leaf_name}.stl"
                                cq.exporters.export(shape, str(stl_file))
                                stl_files.append(stl_file)
                                component_names.append(leaf_name)
                                
                                # Get color from the assembly object if available
                                color = getattr(obj, 'color', None)
                                if color is not None:
                                    # Convert CadQuery color to RGB tuple if possible
                                    if isinstance(color, cq.Color):
                                        # CadQuery color object - use toTuple() method
                                        rgba_values = color.toTuple()
                                        if len(rgba_values) >= 3:
                                            rgb_color = (rgba_values[0], rgba_values[1], rgba_values[2])
                                        else:
                                            # Default to gray if not enough values
                                            rgb_color = (0.8, 0.8, 0.8)
                                    else:
                                        # Assume it's already a tuple or RGB values
                                        if isinstance(color, tuple) and len(color) >= 3:
                                            rgb_color = (color[0], color[1], color[2])
                                        else:
                                            # Default to gray if color can't be determined
                                            rgb_color = (0.8, 0.8, 0.8)
                                else:
                                    # Default to gray if no color specified
                                    rgb_color = (0.8, 0.8, 0.8)
                                component_colors.append(rgb_color)
                            else:
                                self.logger.debug(f"val() did not return a Shape: {type(shape)} for component: {current_path}")
                        except Exception as e:
                            self.logger.debug(f"Could not get shape via val() for component: {current_path}: {e}")
                    elif hasattr(obj, 'shapes') and obj.shapes:
                        # Multiple shapes in assembly
                        for i, shape in enumerate(obj.shapes):
                            if isinstance(shape, (cq.Shape, cq.occ_impl.shapes.Shape)):
                                shape_component_name = f"{component_name}_{i+1}"
                                self.logger.debug(f"Found shape object in shapes list: {type(shape)} for component: {current_path}_{i+1}")
                                # Export to STL file
                                stl_file = temp_path / f"{shape_component_name}.stl"
                                cq.exporters.export(shape, str(stl_file))
                                stl_files.append(stl_file)
                                component_names.append(shape_component_name)
                                
                                # Get color from the assembly object if available
                                color = getattr(obj, 'color', None)
                                if color is not None:
                                    # Convert CadQuery color to RGB tuple if possible
                                    if isinstance(color, cq.Color):
                                        # CadQuery color object - use toTuple() method
                                        rgba_values = color.toTuple()
                                        if len(rgba_values) >= 3:
                                            rgb_color = (rgba_values[0], rgba_values[1], rgba_values[2])
                                        else:
                                            # Default to gray if not enough values
                                            rgb_color = (0.8, 0.8, 0.8)
                                    else:
                                        # Assume it's already a tuple or RGB values
                                        if isinstance(color, tuple) and len(color) >= 3:
                                            rgb_color = (color[0], color[1], color[2])
                                        else:
                                            # Default to gray if color can't be determined
                                            rgb_color = (0.8, 0.8, 0.8)
                                else:
                                    # Default to gray if no color specified
                                    rgb_color = (0.8, 0.8, 0.8)
                                component_colors.append(rgb_color)
                            else:
                                self.logger.debug(f"shapes list contains non-Shape: {type(shape)} for component: {current_path}")
                    else:
                        # Try to process as an assembly even if it doesn't have .obj
                        try:
                            # For objects that might be assemblies themselves
                            if hasattr(obj, 'objects'):
                                self.logger.debug(f"Processing assembly without .obj: {current_path}")
                                process_assembly_recursive(obj, current_path)
                            else:
                                self.logger.debug(f"No shape found for component: {current_path}")
                        except:
                            self.logger.debug(f"Could not process object as assembly: {current_path}")

            # Process the main assembly
            process_assembly_recursive(assembly)
            
            # Check if we found any components
            if not stl_files:
                self.logger.warning("No components found in CadQuery Assembly after processing")
                raise ValueError("No components found in CadQuery Assembly")

            # Load all STL files and combine into single mesh
            meshes = []
            for stl_file, name, color in zip(stl_files, component_names, component_colors):
                mesh = pv.read(str(stl_file))
                mesh.field_data["component_name"] = [name]
                # Store the color information in the mesh
                color_array = np.full((mesh.n_points, 3), color)
                mesh['color'] = color_array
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
        Apply materials to mesh components. Uses the color information from the mesh if available,
        otherwise applies materials based on the mapping.

        Args:
            mesh: PyVista mesh
            material_mapping: Dictionary mapping component names to material names

        Returns:
            Mesh with applied materials
        """
        self.logger.debug("Applying materials to mesh components")
        
        # Check if color information is already in the mesh (from CadQuery)
        if 'color' in mesh.array_names:
            # Color is already set from CadQuery assembly, use it
            self.logger.debug("Using colors from CadQuery assembly")
            # Just add material properties based on mapping
            metallic = np.zeros(mesh.n_points)
            roughness = np.zeros(mesh.n_points)
            specular = np.zeros(mesh.n_points)
        
            # Apply materials per component based on field data
            component_names = mesh.field_data.get("component_name", [])
        
            for i, component_name in enumerate(component_names):
                # Get material name for this component
                material_name = material_mapping.get(component_name, "brushed_aluminum")
                material = self.materials.get(material_name, self.materials["brushed_aluminum"])
            
                # Apply material properties to points in this component
                # Note: In practice, we might need a more sophisticated approach to map components to specific mesh parts
                metallic[:] = material.metallic
                roughness[:] = material.roughness
                specular[:] = material.specular
        
            # Add material properties to mesh
            mesh["metallic"] = metallic
            mesh["roughness"] = roughness
            mesh["specular"] = specular
        else:
            # Fallback to original material mapping method
            self.logger.debug("Applying materials using original material mapping")
            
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

    def setup_camera(self, plotter: pv.Plotter) -> None:
        """
        Configure camera for perspective view and add orientation widget.
        
        Args:
            plotter: The PyVista plotter instance.
        """
        if not plotter:
            return
            
        self.logger.info("Setting up camera for AutoCAD-like perspective view.")
        
        # Ensure perspective mode is enabled
        plotter.camera.parallel_projection = False
        
        # Set Field of View (FOV) to match AutoCAD's default
        plotter.camera.view_angle = 39.6
        
        # Add interactive orientation widget (View Cube)
        self.logger.info("Adding camera orientation widget.")
        plotter.add_camera_orientation_widget(animate=True, n_frames=20)
    
    def visualize_stair(self, 
                       assembly, 
                       lighting: str = "studio",
                       material_mapping: Optional[Dict[str, str]] = None,
                       show_axes: bool = True,
                       background: str = "white",
                       show_edges: bool = False,
                       edge_color: str = "black",
                       edge_line_width: float = 1.0) -> pv.Plotter:
        """
        Create 3D visualization of stair assembly.
        
        Args:
            assembly: CadQuery Assembly of stair components
            lighting: Lighting preset name
            material_mapping: Component name to material name mapping
            show_axes: Whether to show coordinate axes
            background: Background color
            show_edges: Whether to show edges (wireframe) for "shaded with edges" effect
            edge_color: Color of edges when show_edges is True
            edge_line_width: Width of edge lines when show_edges is True
            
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
            show_edges=show_edges,
            smooth_shading=True,
            lighting=True,
            edge_color=edge_color,
            line_width=edge_line_width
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
    
    def export_screenshot(self, filename: str = None, width: int = 1920, height: int = 1080) -> bool:
        """
        Export current view as screenshot.
        
        Args:
            filename: Output filename (auto-generated if None)
            width: Image width in pixels
            height: Image height in pixels
            
        Returns:
            True if successful, False otherwise
        """
        if self.background_plotter is None:
            self.logger.error("No active background plotter for screenshot export")
            return False
        
        try:
            # Generate filename if not provided
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"spiral_stair_screenshot_{timestamp}.png"
            
            # Use background plotter for screenshot
            self.background_plotter.screenshot(filename, window_size=[width, height])
            self.logger.info(f"Screenshot exported: {filename}")
            
            # Emit signal for Qt integration
            if PYSIDE6_AVAILABLE:
                self.screenshot_taken.emit(filename)
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to export screenshot: {e}")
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
            
        if self.background_plotter:
            self.background_plotter.close()
            self.background_plotter = None
            
        if self.qt_widget:
            self.qt_widget = None
        
        self.current_assembly = None
        self.mesh_cache.clear()
        self.logger.info("Visualizer interface cleaned up")
    
    # PySide6 Integration Methods
    
    def create_qt_widget(self, parent=None) -> 'QWidget':
        """
        Create a PySide6 widget with embedded PyVista visualization.
        
        Args:
            parent: Parent QWidget
            
        Returns:
            QWidget with embedded 3D visualization
        """
        if not PYSIDE6_AVAILABLE:
            raise ImportError("PySide6 is not available. Install with: pip install PySide6")
        
        self.logger.info("Creating PySide6 widget with embedded PyVista visualization")
        
        # Create main widget
        main_widget = QWidget(parent)
        layout = QVBoxLayout(main_widget)
        
        # Create control panel
        control_panel = self._create_control_panel()
        layout.addWidget(control_panel)
        
        # Create PyVista Qt interactor
        self.qt_widget = QtInteractor(main_widget)
        layout.addWidget(self.qt_widget)
        
        # Store reference to background plotter
        self.background_plotter = self.qt_widget.plotter
        
        # Setup initial scene
        self._setup_default_scene()
        
        self.qt_widget.setMinimumSize(800, 600)
        return main_widget
    
    def _create_control_panel(self) -> 'QWidget':
        """Create control panel for visualization settings."""
        if not PYSIDE6_AVAILABLE:
            return None
            
        control_group = QGroupBox("Visualization Controls")
        layout = QGridLayout(control_group)
        
        # Lighting controls
        layout.addWidget(QLabel("Lighting:"), 0, 0)
        self.lighting_combo = QComboBox()
        self.lighting_combo.addItems(self.get_available_lighting_presets())
        self.lighting_combo.setCurrentText(self.current_lighting)
        self.lighting_combo.currentTextChanged.connect(self._on_lighting_changed)
        layout.addWidget(self.lighting_combo, 0, 1)
        
        # Material presets
        layout.addWidget(QLabel("Material:"), 0, 2)
        self.material_combo = QComboBox()
        self.material_combo.addItems(["Aluminum", "Steel", "Custom"])
        self.material_combo.currentTextChanged.connect(self._on_material_changed)
        layout.addWidget(self.material_combo, 0, 3)
        
        # Edge display controls
        layout.addWidget(QLabel("Show Edges:"), 1, 0)
        self.edges_checkbox = QCheckBox()
        self.edges_checkbox.setChecked(False)
        self.edges_checkbox.stateChanged.connect(self._on_edges_changed)
        layout.addWidget(self.edges_checkbox, 1, 1)
        
        # Edge color controls
        layout.addWidget(QLabel("Edge Color:"), 1, 2)
        self.edge_color_combo = QComboBox()
        self.edge_color_combo.addItems(["black", "white", "red", "green", "blue", "yellow"])
        self.edge_color_combo.setCurrentText("black")
        self.edge_color_combo.currentTextChanged.connect(self._on_edge_color_changed)
        layout.addWidget(self.edge_color_combo, 1, 3)
        
        # Camera presets
        layout.addWidget(QLabel("View:"), 2, 0)
        self.camera_combo = QComboBox()
        self.camera_combo.addItems(["Isometric", "Front", "Side", "Top", "Perspective"])
        self.camera_combo.currentTextChanged.connect(self._on_camera_changed)
        layout.addWidget(self.camera_combo, 2, 1)
        
        # Export buttons
        self.screenshot_btn = QPushButton("Screenshot")
        self.screenshot_btn.clicked.connect(self._take_screenshot)
        layout.addWidget(self.screenshot_btn, 2, 2)
        
        self.export_3d_btn = QPushButton("Export 3D")
        self.export_3d_btn.clicked.connect(self._export_3d_model)
        layout.addWidget(self.export_3d_btn, 2, 3)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("QLabel { color: green; font-weight: bold; }")
        layout.addWidget(self.status_label, 3, 0, 1, 2)
        
        # Progress bar for long operations
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar, 3, 2, 1, 2)
        
        return control_group
    
    def _setup_default_scene(self) -> None:
        """Setup default 3D scene with axes and lighting."""
        if self.background_plotter:
            self.background_plotter.add_axes()
            self.background_plotter.add_light(pv.Light(position=(5, 5, 5), intensity=1.0))
            self.background_plotter.add_light(pv.Light(position=(-3, 5, 3), intensity=0.6))
            self.background_plotter.set_background("white")
            
            # Setup camera and orientation widget
            self.setup_camera(self.background_plotter)
            
            self.background_plotter.view_isometric()
    
    def visualize_stair_in_widget(self, assembly, material_mapping: Dict[str, str] = None, show_edges: bool = False, edge_color: str = "black", edge_line_width: float = 1.0) -> None:
        """
        Visualize stair assembly in the embedded Qt widget.
        
        Args:
            assembly: CadQuery Assembly
            material_mapping: Component to material mapping
            show_edges: Whether to show edges (wireframe) for "shaded with edges" effect
            edge_color: Color of edges when show_edges is True
            edge_line_width: Width of edge lines when show_edges is True
        """
        if not self.background_plotter:
            self.logger.error("No Qt widget available. Call create_qt_widget() first.")
            return
            
        try:
            self.status_updated.emit("Generating 3D visualization...")
            self.rendering_started.emit()
            
            # Clear existing scene
            self.background_plotter.clear()
            self._setup_default_scene()
            
            # Convert and visualize
            mesh = self.cadquery_to_pyvista(assembly)
            
            if material_mapping is None:
                material_mapping = self._get_default_material_mapping()
            
            mesh = self.apply_materials(mesh, material_mapping)
            
            # Add mesh to plotter
            actor = self.background_plotter.add_mesh(
                mesh,
                show_edges=show_edges,
                smooth_shading=True,
                lighting=True,
                edge_color=edge_color,
                line_width=edge_line_width
            )
            
            # Apply lighting preset
            self.setup_lighting(self.background_plotter, self.current_lighting)
            
            # Reset view
            self.background_plotter.reset_camera()
            
            self.current_assembly = assembly
            self.current_material_mapping = material_mapping
            
            self.status_updated.emit("Visualization complete")
            self.rendering_completed.emit(True)
            
        except Exception as e:
            self.logger.error(f"Failed to visualize stair in widget: {e}")
            self.status_updated.emit(f"Error: {str(e)}")
            self.rendering_completed.emit(False)
    
    def _get_default_material_mapping(self) -> Dict[str, str]:
        """Get default material mapping for stair components."""
        return {
            "center_pole": "center_pole",
            "treads": "treads",
            "handrail_*": "handrails",
            "picket_*": "pickets",
            "landing": "landing",
            "ibc_*": "compliance_good"
        }
    
    # Qt Signal Handlers
    
    def _on_lighting_changed(self, lighting_name: str) -> None:
        """Handle lighting preset change."""
        self.current_lighting = lighting_name
        if self.background_plotter and self.current_assembly:
            self.setup_lighting(self.background_plotter, lighting_name)
            self.status_updated.emit(f"Lighting: {lighting_name}")
    
    def _on_material_changed(self, material_name: str) -> None:
        """Handle material preset change."""
        if material_name == "Aluminum":
            mapping = self._get_default_material_mapping()
        elif material_name == "Steel":
            mapping = {
                "center_pole": "galvanized_steel",
                "treads": "galvanized_steel",
                "handrail_*": "galvanized_steel",
                "picket_*": "galvanized_steel",
                "landing": "galvanized_steel",
                "ibc_*": "compliance_good"
            }
        else:  # Custom
            mapping = self.current_material_mapping
        
        if self.current_assembly:
            show_edges = self.edges_checkbox.isChecked()
            edge_color = self.edge_color_combo.currentText()
            self.visualize_stair_in_widget(
                self.current_assembly, 
                mapping, 
                show_edges=show_edges, 
                edge_color=edge_color
            )
        self.status_updated.emit(f"Material: {material_name}")
    
    def _on_camera_changed(self, camera_name: str) -> None:
        """Handle camera preset change."""
        if not self.background_plotter:
            return
            
        camera_views = {
            "Isometric": lambda: self.background_plotter.view_isometric(),
            "Front": lambda: self.background_plotter.view_vector((0, 0, 1), (0, 1, 0)),
            "Side": lambda: self.background_plotter.view_vector((1, 0, 0), (0, 0, 1)),
            "Top": lambda: self.background_plotter.view_vector((0, 1, 0), (0, 0, -1)),
            "Perspective": lambda: self.background_plotter.view_isometric()
        }
        
        if camera_name in camera_views:
            camera_views[camera_name]()
            self.status_updated.emit(f"View: {camera_name}")
    
    def _on_edges_changed(self, state: int) -> None:
        """Handle edges visibility change."""
        show_edges = bool(state)
        if self.current_assembly:
            edge_color = self.edge_color_combo.currentText()
            material_mapping = self.current_material_mapping or self._get_default_material_mapping()
            self.visualize_stair_in_widget(
                self.current_assembly, 
                material_mapping=material_mapping,
                show_edges=show_edges,
                edge_color=edge_color
            )
        self.status_updated.emit(f"Show Edges: {'On' if show_edges else 'Off'}")
    
    def _on_edge_color_changed(self, color: str) -> None:
        """Handle edge color change."""
        if self.current_assembly:
            show_edges = self.edges_checkbox.isChecked()
            # Re-visualize with updated color
            material_mapping = self.current_material_mapping or self._get_default_material_mapping()
            self.visualize_stair_in_widget(
                self.current_assembly, 
                material_mapping=material_mapping,
                show_edges=show_edges,
                edge_color=color
            )
        self.status_updated.emit(f"Edge Color: {color}")
    
    def _take_screenshot(self) -> None:
        """Take screenshot from Qt widget."""
        if self.export_screenshot():
            self.status_updated.emit("Screenshot saved")
        else:
            self.status_updated.emit("Screenshot failed")
    
    def _export_3d_model(self) -> None:
        """Export 3D model from Qt widget."""
        if not PYSIDE6_AVAILABLE:
            return
            
        # File dialog for export
        filename, selected_filter = QFileDialog.getSaveFileName(
            None, "Export 3D Model", "", 
            "STL Files (*.stl);;OBJ Files (*.obj);;PLY Files (*.ply)"
        )
        
        if filename:
            # Determine format from extension
            format_map = {
                ".stl": "stl",
                ".obj": "obj", 
                ".ply": "ply"
            }
            
            file_ext = Path(filename).suffix.lower()
            export_format = format_map.get(file_ext, "stl")
            
            if self.export_3d_model_with_format(filename, export_format):
                self.status_updated.emit(f"3D model exported: {filename}")
                if PYSIDE6_AVAILABLE:
                    self.model_exported.emit(filename, export_format)
            else:
                self.status_updated.emit("3D export failed")
    
    def export_3d_model_with_format(self, filename: str, format: str = "stl") -> bool:
        """
        Export current assembly as 3D model file with specified format.
        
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
            
            self.logger.info(f"3D model exported: {filename} ({format})")
            return True
        except Exception as e:
            self.logger.error(f"Failed to export 3D model: {e}")
            return False