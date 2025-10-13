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
        required = ['outside_diameter', 'landing_position_z', 'landing_angle_deg']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        # Validate ranges
        if config['outside_diameter'] <= 0:
            self.last_error = "Outside diameter must be positive"
            return False

        # Optional parameters validation (if provided)
        if 'inside_diameter' in config and config['inside_diameter'] >= config['outside_diameter']:
            self.last_error = "Outside diameter must be greater than inside diameter"
            return False

        if 'landing_thickness' in config and config['landing_thickness'] <= 0:
            self.last_error = "Landing thickness must be positive"
            return False

        if 'landing_width' in config and config['landing_width'] <= 0:
            self.last_error = "Landing width must be positive"
            return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate rectangular landing platform with leading radial edge.

        Creates a rectangular "paddle" shape with one radial edge aligned with
        the trailing edge of the tread below it, matching OriginalApp's VBA
        CreateRectangularLanding function.

        Args:
            config: Must contain:
                - outside_diameter: Outer diameter in inches
                - inside_diameter: Inner diameter in inches (center pole opening)
                - landing_position_z: Z position in inches
                - landing_angle_deg: Landing angular position in degrees (total rotation)
                - landing_thickness: Thickness in inches (default 0.25)
                - landing_width: Width perpendicular to radial (default 50.0)

        Returns:
            CadQuery Assembly with landing platform
        """
        # Reset assembly to prevent duplicate name errors
        self.assembly = cq.Assembly()

        # Extract parameters
        landing_length = config['outside_diameter'] / 2.0  # Radius from center to outer edge
        landing_z = config['landing_position_z']
        landing_angle_deg = config['landing_angle_deg']
        landing_angle_rad = math.radians(landing_angle_deg)
        thickness = config.get('landing_thickness', 0.25)  # Match OriginalApp's 0.25"
        landing_width = config.get('landing_width', 50.0)  # Match OriginalApp's fixed 50"
        is_clockwise = config.get('is_clockwise', True)

        # Determine direction (clockwise = 1, counterclockwise = -1)
        direction = 1 if is_clockwise else -1

        # Calculate the four corners of the rectangular landing
        # Following OriginalApp's _create_rectangular_landing logic:

        # Corner 1: Origin (center of stair)
        corner1 = (0.0, 0.0)

        # Corner 2: Outer edge along radial line (LEADING RADIAL EDGE)
        corner2 = (
            landing_length * math.cos(landing_angle_rad),
            landing_length * math.sin(landing_angle_rad)
        )

        # Corner 3: Offset perpendicular from corner 2
        # Perpendicular angle: current_angle + (π/2 * direction)
        perp_angle = landing_angle_rad + (math.pi / 2.0) * direction
        corner3 = (
            corner2[0] + landing_width * math.cos(perp_angle),
            corner2[1] + landing_width * math.sin(perp_angle)
        )

        # Corner 4: Offset perpendicular from origin
        corner4 = (
            landing_width * math.cos(perp_angle),
            landing_width * math.sin(perp_angle)
        )

        # Create the rectangular profile using CadQuery polyline
        landing_profile = (
            cq.Workplane("XY")
            .workplane(offset=landing_z)
            .moveTo(corner1[0], corner1[1])
            .lineTo(corner2[0], corner2[1])  # Leading radial edge
            .lineTo(corner3[0], corner3[1])  # Outer perpendicular edge
            .lineTo(corner4[0], corner4[1])  # Trailing radial edge
            .close()  # Inner perpendicular edge back to origin
            .extrude(thickness)  # Extrude upward by thickness
            .val()
        )

        # Add to assembly with name
        self.assembly.add(landing_profile, name="landing_platform", color=cq.Color("gray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['outside_diameter', 'landing_position_z', 'landing_angle_deg']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
