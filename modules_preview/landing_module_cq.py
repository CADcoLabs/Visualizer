"""
Landing visualization module using CadQuery.

Generates landing platform for spiral stair preview.
"""
import cadquery as cq
import math
from typing import Dict, Any, List, Tuple
from core.base_component import BaseStairComponent


class LandingModuleCQ(BaseStairComponent):
    """CadQuery-based landing platform generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("landing")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate landing parameters."""
        required = ['outside_diameter', 'inside_diameter', 'landing_position_z', 'landing_angle_deg']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        # Validate ranges
        if config['outside_diameter'] <= config['inside_diameter']:
            self.last_error = "Outside diameter must be greater than inside diameter"
            return False

        if config['outside_diameter'] <= 0 or config['inside_diameter'] <= 0:
            self.last_error = "Diameters must be positive"
            return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate landing platform ring.

        Args:
            config: Must contain:
                - outside_diameter: Outer diameter in inches
                - inside_diameter: Inner diameter in inches (center pole opening)
                - landing_position_z: Z position in inches
                - landing_angle_deg: Landing angular position in degrees
                - landing_thickness: Thickness in inches (default 1.5)

        Returns:
            CadQuery Assembly with landing platform
        """
        # Reset assembly to prevent duplicate name errors
        self.assembly = cq.Assembly()

        outside_radius = config['outside_diameter'] / 2.0
        inside_radius = config['inside_diameter'] / 2.0
        landing_z = config['landing_position_z']
        landing_angle = config['landing_angle_deg']
        thickness = config.get('landing_thickness', 1.5)

        # Create ring-shaped landing platform
        # Create outer cylinder and subtract inner cylinder (center pole opening)
        outer_cylinder = (
            cq.Workplane("XY")
            .circle(outside_radius)
            .extrude(thickness)
            .val()
        )

        inner_cylinder = (
            cq.Workplane("XY")
            .circle(inside_radius)
            .extrude(thickness)
            .val()
        )

        # Create landing ring by subtraction
        landing_ring = outer_cylinder.cut(inner_cylinder)

        # Position at correct Z height and rotate to correct angle
        landing_ring = landing_ring.translate((0, 0, landing_z))
        
        # Apply rotation if specified (around Z-axis)
        if landing_angle != 0:
            landing_ring = landing_ring.rotate((0, 0, 0), (0, 0, 1), landing_angle)

        # Add to assembly with name
        self.assembly.add(landing_ring, name="landing_platform", color=cq.Color("gray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['outside_diameter', 'inside_diameter', 'landing_position_z', 'landing_angle_deg']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
