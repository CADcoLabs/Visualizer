"""
2D Geometry Geometry Component - Creates 2D geometric entities in AutoCAD.
Extracted from 2D Geometry Module to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface


@dataclass
class GeometryEntityData:
    """Data for created geometry entities."""
    entity_type: str
    entity_id: Optional[Any] = None
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GeometryCreationData:
    """Data transfer object for geometry creation."""
    entities: List[GeometryEntityData]
    layer_name: str = "GEOMETRY"


class GeometryGeometryComponent(BaseStairComponent):
    """
    Handles AutoCAD geometry creation for 2D shapes.
    
    Responsibilities:
    - Create 2D geometric entities in AutoCAD
    - Handle both mock and real AutoCAD modes
    - Manage AutoCAD entities for cleanup
    - Apply proper layers and properties
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize 2D geometry geometry component."""
        super().__init__("2DGeometryGeometry")
        self.created_entities = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "entity_type",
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
        
        entity_type = config.get("entity_type", "").lower()
        valid_entities = ["rectangle", "circle", "polygon", "arc", "line", "polyline"]
        
        if entity_type not in valid_entities:
            raise ValueError(f"Invalid entity type: {entity_type}. Must be one of {valid_entities}")

        return True

    def create_2d_geometry(
        self, 
        autocad_interface: AutoCADInterface, 
        entity_type: str, 
        parameters: Dict[str, Any],
        layer_name: str = "GEOMETRY"
    ) -> GeometryEntityData:
        """
        Create a 2D geometric entity in AutoCAD.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            entity_type: Type of entity to create
            parameters: Entity-specific parameters
            layer_name: Layer to create entity on

        Returns:
            GeometryEntityData with created entity information
        """
        try:
            # Set active layer before creating entity
            autocad_interface.set_active_layer(layer_name)
            
            entity_type = entity_type.lower()
            
            if entity_type == "rectangle":
                entity_id = self._create_rectangle(autocad_interface, parameters)
            elif entity_type == "circle":
                entity_id = self._create_circle(autocad_interface, parameters)
            elif entity_type == "polygon":
                entity_id = self._create_polygon(autocad_interface, parameters)
            elif entity_type == "arc":
                entity_id = self._create_arc(autocad_interface, parameters)
            elif entity_type == "line":
                entity_id = self._create_line(autocad_interface, parameters)
            elif entity_type == "polyline":
                entity_id = self._create_polyline_improved(autocad_interface, parameters)
            else:
                raise ValueError(f"Unsupported entity type: {entity_type}")
            
            entity_data = GeometryEntityData(
                entity_type=entity_type,
                entity_id=entity_id,
                parameters=parameters
            )
            
            self.created_entities.append(entity_data)
            return entity_data
            
        except Exception as e:
            self.last_error = str(e)
            raise ValueError(f"Failed to create 2D geometry: {str(e)}")

    def _create_rectangle(
        self, 
        autocad_interface: AutoCADInterface, 
        parameters: Dict[str, Any]
    ) -> Any:
        """Create a rectangle using AutoCAD interface."""
        try:
            # Extract parameters
            center = parameters.get("center", [0, 0, 0])
            width = float(parameters.get("width", 1))
            height = float(parameters.get("height", 1))
            
            # Calculate corner points
            x, y, z = center
            half_width = width / 2
            half_height = height / 2
            
            # Create four points for rectangle
            points = [
                [x - half_width, y - half_height, z],
                [x + half_width, y - half_height, z],
                [x + half_width, y + half_height, z],
                [x - half_width, y + half_height, z],
                [x - half_width, y - half_height, z]  # Close the polyline
            ]
            
            # Create polyline for rectangle using improved method
            entity_id = self._create_polyline_improved(autocad_interface, {"points": points})
            return entity_id
            
        except Exception as e:
            raise ValueError(f"Error creating rectangle: {str(e)}")

    def _create_circle(
        self, 
        autocad_interface: AutoCADInterface, 
        parameters: Dict[str, Any]
    ) -> Any:
        """Create a circle using AutoCAD interface."""
        try:
            # Extract parameters
            center = parameters.get("center", [0, 0, 0])
            radius = float(parameters.get("radius", 1))
            
            # Create circle
            entity_id = autocad_interface.create_circle(center, radius)
            return entity_id
            
        except Exception as e:
            raise ValueError(f"Error creating circle: {str(e)}")

    def _create_polygon(
        self, 
        autocad_interface: AutoCADInterface, 
        parameters: Dict[str, Any]
    ) -> Any:
        """Create a polygon using AutoCAD interface."""
        try:
            # Extract parameters
            vertices = parameters.get("vertices", [])
            z_coord = parameters.get("z_coord", 0)
            
            if len(vertices) < 3:
                raise ValueError("Polygon must have at least 3 vertices")
            
            # Add z-coordinate to all vertices
            points = [[vertex[0], vertex[1], z_coord] for vertex in vertices]
            
            # Close the polygon by repeating the first point
            points.append(points[0])
            
            # Create polyline for polygon using improved method
            entity_id = self._create_polyline_improved(autocad_interface, {"points": points})
            return entity_id
            
        except Exception as e:
            raise ValueError(f"Error creating polygon: {str(e)}")

    def _create_arc(
        self, 
        autocad_interface: AutoCADInterface, 
        parameters: Dict[str, Any]
    ) -> Any:
        """Create an arc using AutoCAD interface."""
        try:
            # Extract parameters
            center = parameters.get("center", [0, 0, 0])
            radius = float(parameters.get("radius", 1))
            start_angle = float(parameters.get("start_angle", 0))
            end_angle = float(parameters.get("end_angle", math.pi / 2))  # 90 degrees
            
            # Create arc
            entity_id = autocad_interface.create_arc(center, radius, start_angle, end_angle)
            return entity_id
            
        except Exception as e:
            raise ValueError(f"Error creating arc: {str(e)}")

    def _create_line(
        self, 
        autocad_interface: AutoCADInterface, 
        parameters: Dict[str, Any]
    ) -> Any:
        """Create a line using AutoCAD interface."""
        try:
            # Extract parameters
            start_point = parameters.get("start_point", [0, 0, 0])
            end_point = parameters.get("end_point", [1, 1, 0])
            
            # Create line
            entity_id = autocad_interface.create_line(start_point, end_point)
            return entity_id
            
        except Exception as e:
            raise ValueError(f"Error creating line: {str(e)}")

    def _create_polyline_improved(
        self, 
        autocad_interface: AutoCADInterface, 
        parameters: Dict[str, Any]
    ) -> Any:
        """
        Create a polyline using AutoCAD interface with improved dual-method approach.
        Based on the innovations documentation for AutoCAD COM polyline creation.
        """
        try:
            # Extract parameters
            points = parameters.get("points", [])
            z_coord = parameters.get("z_coord", 0)
            
            if len(points) < 2:
                raise ValueError("Polyline must have at least 2 points")
            
            # Add z-coordinate to all points if not already present
            formatted_points = []
            for point in points:
                if len(point) >= 3:
                    formatted_points.append([float(point[0]), float(point[1]), float(point[2])])
                else:
                    formatted_points.append([float(point[0]), float(point[1]), float(z_coord)])
            
            # Use the autocad_interface's create_polyline method which should implement
            # the dual-method approach (AddLightWeightPolyline + AddPolyline fallback)
            entity_id = autocad_interface.create_polyline(formatted_points)
            return entity_id
            
        except Exception as e:
            raise ValueError(f"Error creating polyline: {str(e)}")


    def create_complex_geometry(
        self, 
        autocad_interface: AutoCADInterface, 
        geometry_data: GeometryCreationData
    ) -> List[GeometryEntityData]:
        """
        Create multiple geometric entities in AutoCAD.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            geometry_data: Data containing entities to create

        Returns:
            List of GeometryEntityData with created entities
        """
        try:
            created_entities = []
            
            # Set active layer
            autocad_interface.set_active_layer(geometry_data.layer_name)
            
            # Create each entity
            for entity in geometry_data.entities:
                entity_id = self.create_2d_geometry(
                    autocad_interface,
                    entity.entity_type,
                    entity.parameters,
                    geometry_data.layer_name
                )
                created_entities.append(entity_id)
            
            return created_entities
            
        except Exception as e:
            self.last_error = str(e)
            raise ValueError(f"Failed to create complex geometry: {str(e)}")

    def generate_geometry(self, autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - creates 2D geometry.
        
        Args:
            autocad_interface: AutoCAD interface
            config: Configuration dictionary
            
        Returns:
            bool: True if geometry creation successful
        """
        try:
            self.validate_parameters(config)
            # Actual geometry creation happens via create_2d_geometry() method
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Clean up geometry entities on failure.

        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            print("2DGeometryGeometry: Cleaning up geometry entities")
            
            # Clean up created entities
            for entity in self.created_entities:
                try:
                    if entity.entity_id and hasattr(entity.entity_id, 'Delete'):
                        entity.entity_id.Delete()
                except Exception as e:
                    print(f"Warning: Could not delete entity: {str(e)}")

            self.created_entities.clear()
            self.is_generated = False

        except Exception as e:
            print(f"Error during 2D geometry cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        status.update({
            "component_type": "geometry",
            "entities_created": len(self.created_entities),
            "supports_mock_mode": True,
        })
        return status