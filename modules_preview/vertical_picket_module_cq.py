"""
Vertical picket visualization module using CadQuery.

Generates vertical pickets for spiral stair preview.
"""
import cadquery as cq
import math
from typing import Dict, Any, List, Tuple
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class VerticalPicketModuleCQ(BaseStairComponent):
    """CadQuery-based vertical picket generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("vertical_picket")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate picket parameters."""
        required = ['picket_diameter', 'picket_spacing', 'total_rotation', 'overall_height', 'handrail_height']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        # Validate ranges
        if config['picket_diameter'] <= 0:
            self.last_error = "Picket diameter must be positive"
            return False

        if config['picket_spacing'] <= 0:
            self.last_error = "Picket spacing must be positive"
            return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate vertical pickets along the handrail.

        Args:
            config: Must contain:
                - picket_diameter: Diameter of picket tubes in inches
                - picket_spacing: Angular spacing between pickets in degrees
                - total_rotation: Total rotation in degrees
                - overall_height: Total stair height in inches
                - handrail_height: Height of handrail above treads in inches
                - stair_radius: Radius of stair centerline in inches

        Returns:
            CadQuery Assembly with vertical pickets
        """
        # Reset assembly at start to prevent "already in assembly" errors
        self.assembly = cq.Assembly()

        picket_diameter = config['picket_diameter']
        picket_spacing = config['picket_spacing']
        total_rotation = config['total_rotation']
        overall_height = config['overall_height']
        handrail_height = config['handrail_height']
        stair_radius = config.get('stair_radius', 36.0)
        
        # Calculate picket radius (slightly larger than stair radius for handrail attachment)
        picket_radius = stair_radius + 2.0  # 2 inches outside stair edge
        picket_radius_mm = picket_radius

        # Calculate number of pickets
        num_pickets = int(total_rotation / picket_spacing)
        
        # Generate pickets
        for i in range(num_pickets):
            # Calculate angular position
            angle_degrees = i * picket_spacing
            angle_radians = math.radians(angle_degrees)
            
            # Calculate 3D position along helix
            t = angle_degrees / total_rotation if total_rotation > 0 else 0
            z_position = overall_height * t + handrail_height
            
            # Calculate X, Y position
            x_position = picket_radius * math.cos(angle_radians)
            y_position = picket_radius * math.sin(angle_radians)
            
            # Create vertical picket cylinder
            picket_height = handrail_height + 6.0  # Extend below tread level
            picket = (
                cq.Workplane("XY")
                .circle(picket_diameter / 2.0)
                .extrude(picket_height)
                .translate((x_position, y_position, z_position - picket_height))
            )
            
            # Add to assembly with unique name
            picket_name = f"vertical_picket_{i:02d}"
            self.assembly.add(picket, name=picket_name, color=cq.Color("gray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['picket_diameter', 'picket_spacing', 'total_rotation', 'overall_height', 'handrail_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
