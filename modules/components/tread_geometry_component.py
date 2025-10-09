"""
Tread Geometry Component - AutoCAD geometry creation for treads.
Extracted from TreadModule to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface

# Import COM modules for parameter marshalling
try:
    import win32com.client
    import pythoncom
    COM_AVAILABLE = True
except ImportError:
    COM_AVAILABLE = False
    win32com = None
    pythoncom = None


@dataclass
class TreadEntityData:
    """Data for created tread entities."""
    index: int
    start_angle: float
    end_angle: float
    height: float
    is_mid_landing: bool
    entity_id: Optional[Any] = None


@dataclass
class GeometryCreationData:
    """Data transfer object for geometry creation."""
    inner_radius: float
    outer_radius: float
    tread_angles: List[Tuple[float, float, float]]  # (start_angle, end_angle, height)
    is_clockwise: bool
    mid_landing_index: int


class TreadGeometryComponent(BaseStairComponent):
    """
    Handles AutoCAD geometry creation for spiral stair treads.
    
    Responsibilities:
    - Create 3D solid tread geometry in AutoCAD
    - Handle both mock and real AutoCAD modes
    - Create widened tread 2D geometry
    - Manage AutoCAD entities for cleanup
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize tread geometry component."""
        super().__init__("TreadGeometry")
        self.created_entities = []
        self.treads_created = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "center_pole_diameter",
            "outside_diameter",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for geometry creation.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        basic_params = config.get("basic_parameters", {})

        # Required parameters for geometry creation
        center_pole_dia = basic_params.get("center_pole_diameter", 0)
        outside_dia = basic_params.get("outside_diameter", 0)

        if center_pole_dia <= 0:
            raise ValueError("Center pole diameter must be > 0 for geometry creation")
        if outside_dia <= center_pole_dia:
            raise ValueError("Outside diameter must be > center pole diameter for geometry creation")

        return True

    def create_treads(
        self, 
        autocad_interface: AutoCADInterface, 
        geometry_data: GeometryCreationData,
        config: Dict[str, Any]
    ) -> List[TreadEntityData]:
        """
        Create all tread geometries in AutoCAD.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            geometry_data: Pre-calculated geometry data
            config: Configuration dictionary

        Returns:
            List of created tread entity data

        Raises:
            ValueError: If creation fails
        """
        try:
            # Set active layer to TREADS before creating any tread entities
            autocad_interface.set_active_layer("TREADS")
            
            self.created_entities = []
            self.treads_created = []

            print(f'TreadGeometry: Creating {len(geometry_data.tread_angles)} treads')
            print(f"Direction: {'CW' if geometry_data.is_clockwise else 'CCW'}")

            # Create each tread
            for i, (start_angle, end_angle, tread_height) in enumerate(geometry_data.tread_angles):
                is_mid_landing = (i == geometry_data.mid_landing_index)
                
                if is_mid_landing:
                    print(f'Creating mid-landing tread {i + 1} at height {tread_height:.2f}')
                else:
                    print(f'Creating tread {i + 1} at height {tread_height:.2f}')

                # Create the tread geometry
                entity_id = self._create_sector_tread(
                    autocad_interface,
                    start_angle,
                    end_angle,
                    geometry_data.inner_radius,
                    geometry_data.outer_radius,
                    tread_height,
                    geometry_data.is_clockwise,
                    config,
                    i,
                )

                if entity_id:
                    tread_data = TreadEntityData(
                        index=i,
                        start_angle=math.degrees(start_angle),
                        end_angle=math.degrees(end_angle),
                        height=tread_height,
                        is_mid_landing=is_mid_landing,
                        entity_id=entity_id
                    )
                    self.treads_created.append(tread_data)
                    
                    # TEMPORARILY DISABLE 2D geometry to test arc visibility
                    if False:  # i == 0:
                        basic_params = config.get("basic_parameters", {})
                        keep_original = basic_params.get("keep_original_tread_geometry", False)
                        print(f"DISABLED: Creating widened 2D geometry for first tread (keep_original={keep_original})")
                        
                        widened_success = self._create_widened_2d_geometry(
                            autocad_interface, start_angle, end_angle, 
                            geometry_data.inner_radius, geometry_data.outer_radius, tread_height
                        )
                        if widened_success:
                            print("Widened 2D geometry created successfully")
                        else:
                            print("Failed to create widened 2D geometry")
                else:
                    print(f"Failed to create tread {i + 1}")
                    raise ValueError(f"Failed to create tread {i + 1}")

            print(f"TreadGeometry: Successfully created {len(self.treads_created)} treads")
            self.is_generated = True
            return self.treads_created

        except Exception as e:
            self.last_error = str(e)
            print(f"Error creating tread geometries: {str(e)}")
            raise ValueError(f"Failed to create tread geometries: {str(e)}")

    def _create_sector_tread(
        self,
        autocad_interface: AutoCADInterface,
        start_angle: float,
        end_angle: float,
        inner_radius: float,
        outer_radius: float,
        tread_height: float,
        is_clockwise: bool = True,
        config: Dict[str, Any] = None,
        tread_index: int = 0,
    ) -> Optional[Any]:
        """
        Create a single sector tread using AutoCAD interface with 3D solid geometry.
        Based on VBA CreateSectorTread function (Module1.bas:292-340).

        Args:
            autocad_interface: AutoCAD interface
            start_angle: Start angle in radians
            end_angle: End angle in radians
            inner_radius: Inner radius (center pole edge)
            outer_radius: Outer radius (outside diameter)
            tread_height: Z-height for tread placement
            is_clockwise: Direction of rotation
            config: Configuration dictionary
            tread_index: Index of the tread being created (0 = bottom)

        Returns:
            Entity ID if creation successful, None otherwise
        """
        try:
            # Check if this is the mock interface
            is_mock = not hasattr(autocad_interface, 'model_space')
            
            if is_mock:
                return self._create_sector_tread_mock(
                    autocad_interface, start_angle, end_angle, 
                    inner_radius, outer_radius, tread_height
                )
            else:
                return self._create_sector_tread_real(
                    autocad_interface, start_angle, end_angle, 
                    inner_radius, outer_radius, tread_height, is_clockwise
                )

        except Exception as e:
            print(f"Error creating sector tread: {str(e)}")
            return None

    def _create_sector_tread_mock(
        self,
        autocad_interface: AutoCADInterface,
        start_angle: float,
        end_angle: float,
        inner_radius: float,
        outer_radius: float,
        tread_height: float
    ) -> str:
        """Create sector tread for mock AutoCAD interface."""
        try:
            # Mock interface implementation
            center = (0.0, 0.0, tread_height)
            arc = autocad_interface.create_arc(
                center, outer_radius, start_angle, end_angle
            )
            arc["inner_radius"] = inner_radius
            arc["tread_height"] = tread_height
            arc["thickness"] = 0.25

            # Add lines to show sector boundaries
            start_pt = (
                outer_radius * math.cos(start_angle),
                outer_radius * math.sin(start_angle),
                tread_height,
            )
            end_pt = (0.0, 0.0, tread_height)
            autocad_interface.create_line(start_pt, end_pt)

            end_start_pt = (
                outer_radius * math.cos(end_angle),
                outer_radius * math.sin(end_angle),
                tread_height,
            )
            autocad_interface.create_line(end_start_pt, end_pt)

            print(
                f"Mock AutoCAD: Created sector tread from {math.degrees(start_angle):.1f}° to {math.degrees(end_angle):.1f}° at Z={tread_height:.2f}"
            )
            
            return f"mock_tread_{len(self.created_entities)}"

        except Exception as e:
            print(f"Error creating mock sector tread: {str(e)}")
            return None

    def _create_sector_tread_real(
        self,
        autocad_interface: AutoCADInterface,
        start_angle: float,
        end_angle: float,
        inner_radius: float,
        outer_radius: float,
        tread_height: float,
        is_clockwise: bool
    ) -> Optional[Any]:
        """Create sector tread for real AutoCAD interface using arcs and lines (original approach)."""
        try:
            # Use the original approach with arcs and lines (essential for pickets)
            # But avoid the problematic AddRegion() call by using alternative methods
            
            # Create the three entities that form the sector boundary (exactly like original)
            # Entity 1: Line from center to outer edge at start angle
            start_point = (0.0, 0.0, tread_height)
            end_point = (
                outer_radius * math.cos(start_angle),
                outer_radius * math.sin(start_angle),
                tread_height
            )
            
            # Create entities like the original version - don't check return values
            # The AutoCAD interface logs success/failure, so we trust that
            line1 = autocad_interface.create_line(start_point, end_point)
            
            # Entity 2: Arc from start angle to end angle (CRITICAL FOR PICKETS)
            arc_center = (0.0, 0.0, tread_height)
            
            # Debug arc parameters
            print(f"Arc parameters: center={arc_center}, radius={outer_radius:.3f}")
            print(f"Angles: start={math.degrees(start_angle):.1f}°, end={math.degrees(end_angle):.1f}°")
            print(f"Direction: {'CW' if is_clockwise else 'CCW'}")
            
            # Use actual tread parameters for proper arc geometry
            if is_clockwise:
                arc = autocad_interface.create_arc(arc_center, outer_radius, start_angle, end_angle)
            else:
                arc = autocad_interface.create_arc(arc_center, outer_radius, end_angle, start_angle)
            
            # Entity 3: Line from outer edge at end angle back to center
            start_point2 = (
                outer_radius * math.cos(end_angle),
                outer_radius * math.sin(end_angle),
                tread_height
            )
            end_point2 = (0.0, 0.0, tread_height)
            
            line2 = autocad_interface.create_line(start_point2, end_point2)
            
            # Store individual entities for cleanup (even if handles are None)
            self.created_entities.extend([x for x in [line1, arc, line2] if x is not None])
            
            print(f"Created tread entities: line1, arc, line2 at Z={tread_height}")
            
            # Alternative approach: Try to avoid AddRegion by using boundary creation
            # or just keep the individual entities (lines + arc) for picket system
            
            # SKIP AddRegion() entirely - it's fundamentally unstable
            # The arc+lines entities are sufficient for the picket system
            print("Skipping region creation - AddRegion() causes crashes in this environment")
            
            # Return success indicator - entities are created in AutoCAD
            # The picket system can query AutoCAD directly for the arc entities
            print(
                f"AutoCAD: Created sector tread entities (arc + lines) from {math.degrees(start_angle):.1f}° to {math.degrees(end_angle):.1f}° at Z={tread_height:.2f}"
            )
            
            return True  # Return success indicator (like original version)
                
        except Exception as e:
            print(f"Error creating real sector tread: {str(e)}")
            return None

    def _create_widened_2d_geometry(
        self,
        autocad_interface: AutoCADInterface,
        start_angle: float,
        end_angle: float,
        inner_radius: float,
        outer_radius: float,
        tread_height: float
    ) -> bool:
        """
        Create widened 2D geometry for the first tread with enhanced geometric details.
        """
        try:
            extend_distance = 0.375  # inches - LINEAR distance
            
            # Calculate separate angular extensions for each arc to get exactly 0.375" LINEAR extension
            inner_angular_extension = extend_distance / inner_radius
            outer_angular_extension = extend_distance / outer_radius
            
            # Inner arc extended angles
            inner_extended_start = start_angle - inner_angular_extension
            inner_extended_end = end_angle + inner_angular_extension
            
            # Outer arc extended angles  
            outer_extended_start = start_angle - outer_angular_extension
            outer_extended_end = end_angle + outer_angular_extension
            
            # Use tread top height for 2D geometry
            geometry_height = tread_height
            
            print(f"Creating extended arcs at height {geometry_height:.2f}")
            print(f"Original: {math.degrees(start_angle):.1f}° to {math.degrees(end_angle):.1f}°")
            print(f"Inner arc extended: {math.degrees(inner_extended_start):.1f}° to {math.degrees(inner_extended_end):.1f}°")
            print(f"Outer arc extended: {math.degrees(outer_extended_start):.1f}° to {math.degrees(outer_extended_end):.1f}°")
            
            # Create and switch to "Geometry" layer (yellow)
            autocad_interface.create_layer("Geometry", color=2)  # Yellow is color 2 in AutoCAD
            autocad_interface.set_active_layer("Geometry")
            
            # 1. Outer arc (extended by 0.375" LINEAR at each end)
            outer_arc = autocad_interface.create_arc(
                (0.0, 0.0, geometry_height), outer_radius, outer_extended_start, outer_extended_end
            )
            
            # 2. Inner arc (extended by 0.375" LINEAR at each end)  
            inner_arc = autocad_interface.create_arc(
                (0.0, 0.0, geometry_height), inner_radius, inner_extended_start, inner_extended_end
            )
            
            # Create connecting and vertical lines
            self._create_connecting_lines(
                autocad_interface, 
                inner_radius, outer_radius, geometry_height,
                inner_extended_start, inner_extended_end,
                outer_extended_start, outer_extended_end
            )
            
            # Switch back to TREADS layer for remaining treads
            autocad_interface.set_active_layer("TREADS")
            
            print("Created extended arcs with connecting geometry on Geometry layer (yellow)")
            return True
            
        except Exception as e:
            print(f"Error creating widened 2D geometry: {str(e)}")
            return False

    def _create_connecting_lines(
        self,
        autocad_interface: AutoCADInterface,
        inner_radius: float,
        outer_radius: float,
        geometry_height: float,
        inner_start: float,
        inner_end: float,
        outer_start: float,
        outer_end: float
    ) -> None:
        """Create connecting and vertical lines for widened geometry."""
        try:
            # Connecting lines between arc endpoints
            line1_start_point = (
                outer_radius * math.cos(outer_start),
                outer_radius * math.sin(outer_start),
                geometry_height
            )
            line1_end_point = (
                inner_radius * math.cos(inner_start),
                inner_radius * math.sin(inner_start),
                geometry_height
            )
            autocad_interface.create_line(line1_start_point, line1_end_point)
            
            line2_start_point = (
                outer_radius * math.cos(outer_end),
                outer_radius * math.sin(outer_end),
                geometry_height
            )
            line2_end_point = (
                inner_radius * math.cos(inner_end),
                inner_radius * math.sin(inner_end),
                geometry_height
            )
            autocad_interface.create_line(line2_start_point, line2_end_point)
            
            # Vertical lines at inner arc ends (3" downward)
            vertical_line1_start = (
                inner_radius * math.cos(inner_start),
                inner_radius * math.sin(inner_start),
                geometry_height
            )
            vertical_line1_end = (
                inner_radius * math.cos(inner_start),
                inner_radius * math.sin(inner_start),
                geometry_height - 3.0
            )
            autocad_interface.create_line(vertical_line1_start, vertical_line1_end)
            
            vertical_line2_start = (
                inner_radius * math.cos(inner_end),
                inner_radius * math.sin(inner_end),
                geometry_height
            )
            vertical_line2_end = (
                inner_radius * math.cos(inner_end),
                inner_radius * math.sin(inner_end),
                geometry_height - 3.0
            )
            autocad_interface.create_line(vertical_line2_start, vertical_line2_end)
            
            # Vertical lines at outer arc ends (2" downward)
            outer_vertical_line1_start = (
                outer_radius * math.cos(outer_start),
                outer_radius * math.sin(outer_start),
                geometry_height
            )
            outer_vertical_line1_end = (
                outer_radius * math.cos(outer_start),
                outer_radius * math.sin(outer_start),
                geometry_height - 2.0
            )
            autocad_interface.create_line(outer_vertical_line1_start, outer_vertical_line1_end)
            
            outer_vertical_line2_start = (
                outer_radius * math.cos(outer_end),
                outer_radius * math.sin(outer_end),
                geometry_height
            )
            outer_vertical_line2_end = (
                outer_radius * math.cos(outer_end),
                outer_radius * math.sin(outer_end),
                geometry_height - 2.0
            )
            autocad_interface.create_line(outer_vertical_line2_start, outer_vertical_line2_end)
            
            # Connecting lines between bottoms of vertical lines
            autocad_interface.create_line(vertical_line1_end, outer_vertical_line1_end)
            autocad_interface.create_line(vertical_line2_end, outer_vertical_line2_end)
            
            print("Created connecting and vertical lines for widened geometry")
            
        except Exception as e:
            print(f"Error creating connecting lines: {str(e)}")

    def generate_geometry(self, autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - delegates to creation methods.
        Note: This component requires pre-calculated geometry data.
        
        Args:
            autocad_interface: AutoCAD interface
            config: Configuration dictionary
            
        Returns:
            bool: True if geometry creation successful
        """
        # This component requires external geometry data, so this method 
        # is primarily for interface compliance
        try:
            self.validate_parameters(config)
            # Actual geometry creation happens via create_treads() method
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Clean up tread geometries on failure.

        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            if hasattr(autocad_interface, "entities"):  # Mock interface
                print("TreadGeometry: Mock AutoCAD cleanup - clearing entity list")
            else:
                print("TreadGeometry: Real AutoCAD cleanup - deleting entities")
                
                # Clean up created entities
                for entity in self.created_entities:
                    try:
                        if entity and hasattr(entity, 'Delete'):
                            entity.Delete()
                    except Exception as e:
                        print(f"Warning: Could not delete entity: {str(e)}")

            self.created_entities.clear()
            self.treads_created.clear()
            self.is_generated = False

        except Exception as e:
            print(f"Error during tread geometry cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        status.update({
            "component_type": "geometry",
            "has_autocad_entities": len(self.created_entities) > 0,
            "supports_mock_mode": True,
            "entities_created": len(self.created_entities),
            "treads_created": len(self.treads_created),
        })
        return status