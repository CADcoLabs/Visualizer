"""
2D Geometry Calculation Component - Calculates 2D geometric properties and parameters.
Extracted from 2D Geometry Module to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from core.base_component import BaseStairComponent


@dataclass
class GeometryCalculationData:
    """Data transfer object for geometry calculations."""
    shape_type: str
    parameters: Dict[str, Any]
    area: float = 0.0
    perimeter: float = 0.0


class GeometryCalculationComponent(BaseStairComponent):
    """
    Handles calculation of 2D geometric properties and parameters.
    
    Responsibilities:
    - Calculate properties of 2D shapes (area, perimeter, etc.)
    - Validate geometric parameters
    - Convert between different coordinate systems
    - Handle angle normalization and conversions
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize 2D geometry calculation component."""
        super().__init__("2DGeometryCalculation")
        self.calculations_performed = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "shape_type",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for geometry calculations.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        shape_type = config.get("shape_type", "").lower()
        valid_shapes = ["rectangle", "circle", "polygon", "arc", "line"]
        
        if shape_type not in valid_shapes:
            raise ValueError(f"Invalid shape type: {shape_type}. Must be one of {valid_shapes}")

        return True

    def calculate_geometry_properties(
        self, 
        shape_type: str, 
        parameters: Dict[str, Any]
    ) -> GeometryCalculationData:
        """
        Calculate geometric properties for a 2D shape.

        Args:
            shape_type: Type of shape to calculate properties for
            parameters: Shape-specific parameters

        Returns:
            GeometryCalculationData with calculated properties
        """
        try:
            shape_type = shape_type.lower()
            
            if shape_type == "rectangle":
                return self._calculate_rectangle_properties(parameters)
            elif shape_type == "circle":
                return self._calculate_circle_properties(parameters)
            elif shape_type == "polygon":
                return self._calculate_polygon_properties(parameters)
            elif shape_type == "arc":
                return self._calculate_arc_properties(parameters)
            elif shape_type == "line":
                return self._calculate_line_properties(parameters)
            else:
                raise ValueError(f"Unsupported shape type: {shape_type}")
                
        except Exception as e:
            self.last_error = str(e)
            raise ValueError(f"Failed to calculate geometry properties: {str(e)}")

    def _calculate_rectangle_properties(self, parameters: Dict[str, Any]) -> GeometryCalculationData:
        """Calculate properties for a rectangle."""
        try:
            width = float(parameters.get("width", 0))
            height = float(parameters.get("height", 0))
            
            if width <= 0 or height <= 0:
                raise ValueError("Rectangle width and height must be positive")
            
            area = width * height
            perimeter = 2 * (width + height)
            
            calculation_data = GeometryCalculationData(
                shape_type="rectangle",
                parameters=parameters,
                area=area,
                perimeter=perimeter
            )
            
            self.calculations_performed.append(calculation_data)
            return calculation_data
            
        except Exception as e:
            raise ValueError(f"Error calculating rectangle properties: {str(e)}")

    def _calculate_circle_properties(self, parameters: Dict[str, Any]) -> GeometryCalculationData:
        """Calculate properties for a circle."""
        try:
            radius = float(parameters.get("radius", 0))
            
            if radius <= 0:
                raise ValueError("Circle radius must be positive")
            
            area = math.pi * radius * radius
            perimeter = 2 * math.pi * radius
            
            calculation_data = GeometryCalculationData(
                shape_type="circle",
                parameters=parameters,
                area=area,
                perimeter=perimeter
            )
            
            self.calculations_performed.append(calculation_data)
            return calculation_data
            
        except Exception as e:
            raise ValueError(f"Error calculating circle properties: {str(e)}")

    def _calculate_polygon_properties(self, parameters: Dict[str, Any]) -> GeometryCalculationData:
        """Calculate properties for a polygon."""
        try:
            vertices = parameters.get("vertices", [])
            
            if len(vertices) < 3:
                raise ValueError("Polygon must have at least 3 vertices")
            
            # Calculate area using shoelace formula
            area = 0
            perimeter = 0
            n = len(vertices)
            
            for i in range(n):
                j = (i + 1) % n
                area += vertices[i][0] * vertices[j][1]
                area -= vertices[j][0] * vertices[i][1]
                
                # Calculate side length for perimeter
                dx = vertices[j][0] - vertices[i][0]
                dy = vertices[j][1] - vertices[i][1]
                perimeter += math.sqrt(dx * dx + dy * dy)
            
            area = abs(area) / 2
            
            calculation_data = GeometryCalculationData(
                shape_type="polygon",
                parameters=parameters,
                area=area,
                perimeter=perimeter
            )
            
            self.calculations_performed.append(calculation_data)
            return calculation_data
            
        except Exception as e:
            raise ValueError(f"Error calculating polygon properties: {str(e)}")

    def _calculate_arc_properties(self, parameters: Dict[str, Any]) -> GeometryCalculationData:
        """Calculate properties for an arc."""
        try:
            radius = float(parameters.get("radius", 0))
            start_angle = float(parameters.get("start_angle", 0))
            end_angle = float(parameters.get("end_angle", 0))
            
            if radius <= 0:
                raise ValueError("Arc radius must be positive")
            
            # Normalize angles
            start_angle = self._normalize_angle(start_angle)
            end_angle = self._normalize_angle(end_angle)
            
            # Calculate arc length
            if end_angle > start_angle:
                arc_length = (end_angle - start_angle) * radius
            else:
                arc_length = (2 * math.pi - (start_angle - end_angle)) * radius
                
            # For an arc, area isn't well-defined, so we'll set it to 0
            calculation_data = GeometryCalculationData(
                shape_type="arc",
                parameters=parameters,
                area=0,
                perimeter=arc_length
            )
            
            self.calculations_performed.append(calculation_data)
            return calculation_data
            
        except Exception as e:
            raise ValueError(f"Error calculating arc properties: {str(e)}")

    def _calculate_line_properties(self, parameters: Dict[str, Any]) -> GeometryCalculationData:
        """Calculate properties for a line."""
        try:
            start_point = parameters.get("start_point", [0, 0])
            end_point = parameters.get("end_point", [0, 0])
            
            dx = end_point[0] - start_point[0]
            dy = end_point[1] - start_point[1]
            length = math.sqrt(dx * dx + dy * dy)
            
            calculation_data = GeometryCalculationData(
                shape_type="line",
                parameters=parameters,
                area=0,
                perimeter=length
            )
            
            self.calculations_performed.append(calculation_data)
            return calculation_data
            
        except Exception as e:
            raise ValueError(f"Error calculating line properties: {str(e)}")

    def _normalize_angle(self, angle: float) -> float:
        """Normalize angle to be between 0 and 2π radians."""
        return angle % (2 * math.pi)

    def generate_geometry(self, autocad_interface: Any, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - calculates geometry properties.
        
        Args:
            autocad_interface: AutoCAD interface (not used in this component)
            config: Configuration dictionary
            
        Returns:
            bool: True if geometry calculation successful
        """
        # This component focuses on calculations, not AutoCAD geometry creation
        try:
            self.validate_parameters(config)
            # Actual geometry calculation happens via calculate_geometry_properties() method
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface: Any) -> None:
        """
        Clean up calculation data on failure.

        Args:
            autocad_interface: AutoCAD interface (not used in this component)
        """
        try:
            print("2DGeometryCalculation: Cleaning up calculation data")
            self.calculations_performed.clear()
            self.is_generated = False
        except Exception as e:
            print(f"Error during 2D geometry calculation cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        status.update({
            "component_type": "calculation",
            "calculations_performed": len(self.calculations_performed),
            "supports_mock_mode": True,
        })
        return status