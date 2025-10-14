"""
PyVista Viewer Widget
Wrapper around pyvistaqt QtInteractor for 3D visualization in Qt applications.
"""

from typing import List, Optional
import pyvista as pv
from pyvistaqt import QtInteractor
from PySide6.QtWidgets import QWidget, QVBoxLayout, QMenu
from PySide6.QtCore import Signal, Qt


class PyVistaViewerWidget(QWidget):
    """
    Qt widget containing a PyVista 3D viewer.

    Provides methods to update geometry, change camera views, apply materials,
    and export screenshots/models.
    """

    # Signals
    screenshot_saved = Signal(str)  # Emits filepath when screenshot saved
    export_completed = Signal(str)  # Emits filepath when export completed

    def __init__(self, parent=None):
        """Initialize the PyVista viewer widget."""
        super().__init__(parent)

        # Create layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create PyVista plotter (QtInteractor from pyvistaqt)
        self.plotter = QtInteractor(self)
        layout.addWidget(self.plotter.interactor)

        # Configure plotter
        self.plotter.set_background("#2a2a2a")  # Very dark gray default
        self.plotter.enable_anti_aliasing()

        # Setup camera for AutoCAD-like perspective view
        self.setup_camera()

        # Set default view (isometric)
        self.set_view("isometric")

        # Add default lighting
        self.set_lighting_preset("studio")

        # Store current actors for updates
        self.current_actors = []

        # Store current rendering modes - default to wireframe ON
        self.wireframe_mode = True
        self.show_edges_mode = False  # For "shaded with edges" effect

        # Setup right-click context menu
        self.setup_context_menu()

        # Show instructional text initially
        self.show_initial_message()

    def setup_camera(self):
        """
        Configure camera for orthographic projection with orientation widget.

        Uses parallel projection (no perspective distortion) so plan views show
        true geometry without the Fibonacci spiral effect. Adds an interactive
        View Cube for quick view switching.
        """
        # Enable orthographic/parallel projection (NO perspective distortion)
        # This ensures plan views show true circular geometry without tapering
        self.plotter.camera.parallel_projection = True

        # Add interactive orientation widget (View Cube)
        # This appears in the upper-right corner and allows clicking to snap to standard views
        self.plotter.add_camera_orientation_widget(animate=True, n_frames=20)

    def show_initial_message(self):
        """Display instructional text before first geometry is loaded."""
        text = "Click 'Update' to generate 3D preview"
        self.plotter.add_text(text, position='upper_edge', font_size=14, color='black')

    def clear(self):
        """Clear all geometry from the viewer."""
        self.plotter.clear()
        self.current_actors = []
        self.show_initial_message()

    def update_geometry(self, meshes: List[pv.PolyData]):
        """
        Update the viewer with new geometry.

        Args:
            meshes: List of PyVista mesh objects to display
        """
        # Clear existing geometry
        self.plotter.clear()

        # Add new meshes to the plotter and store the actual actors returned by add_mesh
        for mesh in meshes:
            # Check if the mesh has color information from CadQuery
            has_color_info = 'color' in mesh.array_names
            
            if self.wireframe_mode:
                # Wireframe mode
                mesh_actor = self.plotter.add_mesh(
                    mesh,
                    show_edges=False,
                    smooth_shading=True,
                    lighting=True,
                    color="white",  # White for wireframe
                    style='wireframe'
                )
            elif self.show_edges_mode:
                # Shaded with edges mode
                mesh_actor = self.plotter.add_mesh(
                    mesh,
                    scalars='color' if has_color_info else None,  # Use color array if available
                    rgb=True if has_color_info else False,      # Treat as RGB if color info exists
                    show_edges=True,  # Show mesh edges
                    smooth_shading=True,
                    lighting=True,
                    style='surface',
                    edge_color='black',  # Black edges for contrast
                    line_width=1.0
                )
            elif has_color_info:
                # Surface mode with CadQuery colors
                mesh_actor = self.plotter.add_mesh(
                    mesh,
                    scalars='color',  # Use the color array from the mesh
                    rgb=True,         # Treat the scalars as RGB values
                    show_edges=False,
                    smooth_shading=True,
                    lighting=True,
                    style='surface'
                )
            else:
                # Surface mode with default color
                mesh_actor = self.plotter.add_mesh(
                    mesh,
                    show_edges=False,
                    smooth_shading=True,
                    lighting=True,
                    color="lightgray",  # Default color
                    style='surface'
                )

        # Reset camera to show all geometry
        self.plotter.reset_camera()

        # Store the actual actors in the plotter renderer (after they've been added)
        self.current_actors = list(self.plotter.renderer.actors.values())

        # Render
        self.plotter.render()

    def set_view(self, view: str):
        """
        Set viewer to a preset view.

        Args:
            view: View name ("top", "front", "side", "isometric")
        """
        view = view.lower()

        if view == "top":
            self.plotter.view_xy()
        elif view == "front":
            self.plotter.view_xz()
        elif view == "side":
            self.plotter.view_yz()
        elif view == "isometric":
            self.plotter.view_isometric()
        else:
            print(f"Unknown view: {view}")

        self.plotter.render()

    def reset_view(self):
        """Reset view to default isometric."""
        self.plotter.reset_camera()
        self.set_view("isometric")

    def set_material(self, material: str):
        """
        Apply material properties to all meshes.

        Args:
            material: Material name ("Brushed Aluminum", "Anodized", "Painted", "Galvanized Steel")
        """
        # Material properties (color, metallic, roughness)
        materials = {
            "Brushed Aluminum": {"color": "silver", "metallic": 0.8, "roughness": 0.3},
            "Anodized": {"color": "lightgray", "metallic": 0.6, "roughness": 0.4},
            "Painted": {"color": "white", "metallic": 0.1, "roughness": 0.6},
            "Galvanized Steel": {"color": "darkgray", "metallic": 0.7, "roughness": 0.5}
        }

        if material not in materials:
            print(f"Unknown material: {material}")
            return

        props = materials[material]

        # Apply to all mesh actors (skip text actors)
        for actor in self.plotter.renderer.actors.values():
            # Only apply to mesh actors (not text actors)
            if hasattr(actor, 'prop') and hasattr(actor.prop, 'metallic'):
                actor.prop.color = props["color"]
                actor.prop.metallic = props["metallic"]
                actor.prop.roughness = props["roughness"]

        self.plotter.render()

    def set_lighting_preset(self, preset: str):
        """
        Apply lighting preset.

        Args:
            preset: Lighting preset name ("studio", "outdoor", "presentation")
        """
        preset = preset.lower()

        # Remove existing lights
        self.plotter.remove_all_lights()

        if preset == "studio":
            # Three-point studio lighting
            light1 = pv.Light(position=(10, 10, 10), intensity=0.8)
            light2 = pv.Light(position=(-10, -10, 10), intensity=0.4)
            light3 = pv.Light(position=(0, 10, -10), intensity=0.3)
            self.plotter.add_light(light1)
            self.plotter.add_light(light2)
            self.plotter.add_light(light3)

        elif preset == "outdoor":
            # Outdoor sunlight simulation
            light = pv.Light(position=(10, 10, 20), intensity=1.0)
            self.plotter.add_light(light)

        elif preset == "presentation":
            # Front-facing presentation lighting
            light = pv.Light(position=(0, 0, 10), intensity=1.0)
            self.plotter.add_light(light)

        else:
            print(f"Unknown lighting preset: {preset}")

        self.plotter.render()

    def save_screenshot(self, filepath: str) -> bool:
        """
        Save a screenshot of the current view.

        Args:
            filepath: Output file path (PNG or JPEG)

        Returns:
            True if successful, False otherwise
        """
        try:
            self.plotter.screenshot(filepath)
            self.screenshot_saved.emit(filepath)
            return True
        except Exception as e:
            print(f"Error saving screenshot: {e}")
            return False

    def set_wireframe_mode(self, enabled: bool):
        """
        Toggle wireframe rendering mode.

        Args:
            enabled: True for wireframe, False for solid
        """
        self.wireframe_mode = enabled
        # Disable shaded with edges when wireframe mode is enabled
        if enabled:
            self.show_edges_mode = False

        # Update the geometry to reflect the new mode
        # We need to store the current meshes and re-display them
        current_meshes = []
        # Extract meshes from current actors - we'll need to get current data differently
        # This is a limitation - we can't extract the original mesh from the actor easily
        
        # For now, since PyVistaViewerWidget doesn't store the source mesh data,
        # we'll need to request a full update from the parent viewer manager
        # The proper approach would be to call update_geometry again with the same data
        # which would automatically use the new mode settings
        
        # So we'll just trigger a re-render with the current data using the new modes
        # This requires that the parent class calls update_geometry again
        self.plotter.render()

    def set_shaded_with_edges_mode(self, enabled: bool):
        """
        Toggle 'shaded with edges' rendering mode (solid with visible mesh edges).

        Args:
            enabled: True for shaded with edges, False for normal solid
        """
        self.show_edges_mode = enabled
        # Disable wireframe mode when shaded with edges is enabled
        if enabled:
            self.wireframe_mode = False

        # Similar to wireframe mode, we'll just trigger a re-render
        self.plotter.render()

    def set_background_color(self, color: str):
        """
        Set viewer background color.

        Args:
            color: Color name or hex code (e.g., "lightgray", "#f0f0f0")
        """
        self.plotter.set_background(color)
        self.plotter.render()

    def set_mesh_color(self, color: str):
        """
        Set drawing/mesh color for all actors.

        Args:
            color: Color name or hex code (e.g., "silver", "#c0c0c0")
        """
        # Apply color to all mesh actors (skip text actors)
        for actor in self.plotter.renderer.actors.values():
            # Only apply to mesh actors (not text actors)
            if hasattr(actor, 'prop') and hasattr(actor.prop, 'color'):
                actor.prop.color = color

        self.plotter.render()

    def export_model(self, filepath: str, format: str = "stl") -> bool:
        """
        Export current geometry to 3D model file.

        Args:
            filepath: Output file path
            format: Export format ("stl", "obj", "ply")

        Returns:
            True if successful, False otherwise
        """
        try:
            # NOTE: This is a simplified implementation
            # In production, you'd export the original CadQuery Assembly
            # For now, export the current PyVista meshes

            # Combine all meshes
            combined = pv.MultiBlock()
            for actor in self.current_actors:
                combined.append(actor)

            # Export based on format
            format = format.lower()
            if format == "stl":
                combined.save(filepath)
            elif format == "obj":
                combined.save(filepath)
            elif format == "ply":
                combined.save(filepath)
            else:
                print(f"Unknown export format: {format}")
                return False

            self.export_completed.emit(filepath)
            return True

        except Exception as e:
            print(f"Error exporting model: {e}")
            return False

    def setup_context_menu(self):
        """Setup right-click context menu in viewer."""

        # Override the interactor's context menu
        self.plotter.interactor.setContextMenuPolicy(Qt.CustomContextMenu)
        self.plotter.interactor.customContextMenuRequested.connect(self.show_context_menu)

    def show_context_menu(self, position):
        """
        Show context menu at cursor position.

        Args:
            position: Cursor position
        """
        menu = QMenu(self)

        # Screenshot action
        screenshot_action = menu.addAction("📷 Screenshot")
        screenshot_action.triggered.connect(self.request_screenshot)

        # Reset view action
        reset_action = menu.addAction("🔄 Reset View")
        reset_action.triggered.connect(self.reset_view)

        menu.addSeparator()

        # View submenu
        view_menu = menu.addMenu("View")
        view_menu.addAction("Top").triggered.connect(lambda: self.set_view("top"))
        view_menu.addAction("Front").triggered.connect(lambda: self.set_view("front"))
        view_menu.addAction("Side").triggered.connect(lambda: self.set_view("side"))
        view_menu.addAction("Isometric").triggered.connect(lambda: self.set_view("isometric"))

        # Show menu at cursor
        menu.exec_(self.plotter.interactor.mapToGlobal(position))

    def request_screenshot(self):
        """Request screenshot (will be handled by parent with file dialog)."""
        # Emit signal for parent to handle file dialog
        # For now, save to default location
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = f"spiral_stair_preview_{timestamp}.png"
        self.save_screenshot(filepath)

    def cleanup(self):
        """
        Properly shut down PyVista plotter and release resources.

        This method ensures:
        - Rendering threads terminate cleanly
        - OpenGL context is released
        - VTK pipeline shuts down properly
        - Qt event loop integration is cleaned up

        Call this in the main window's closeEvent to prevent zombie processes.
        """
        if hasattr(self, 'plotter') and self.plotter is not None:
            try:
                # Clear all actors and renderers first
                self.plotter.clear()

                # Close the plotter - this shuts down the rendering thread
                # and releases VTK/OpenGL resources
                self.plotter.close()

                print("PyVista viewer cleanup completed successfully")
            except Exception as e:
                # Ignore errors during shutdown - we're exiting anyway
                print(f"Note: Error during PyVista cleanup (safe to ignore): {e}")
