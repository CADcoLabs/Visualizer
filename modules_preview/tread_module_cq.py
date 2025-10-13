"""
Tread visualization module using CadQuery.

Generates wedge-shaped treads positioned around spiral.
"""
import cadquery as cq
import math
from typing import Dict, Any
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class TreadModuleCQ(BaseStairComponent):
    """CadQuery-based tread generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("tread")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate tread parameters."""
        required = [
            'outside_diameter',
            'tread_count',
            'total_rotation',
            'overall_height',
            'tread_width',
            'tread_depth',
            'tread_thickness'
        ]

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate all treads positioned around spiral.

        Returns:
            CadQuery Assembly with all treads
        """
        # Reset assembly to prevent duplicate name errors
        self.assembly = cq.Assembly()

        # Normalize config structure for geometry calculator
        if 'basic_parameters' not in config:
            calc_config = {
                'basic_parameters': {
                    'outside_diameter': config.get('outside_diameter', 72.0),
                    'overall_height': config.get('overall_height', 120.0),
                    'total_rotation': config.get('total_rotation', 360.0),
                    'is_clockwise': config.get('is_clockwise', True)
                }
            }
        else:
            calc_config = config

        # Use shared geometry calculator
        tread_data = SpiralStairGeometry.calculate_tread_positions(calc_config)

        # Get tread dimensions
        tread_width = config.get('tread_width', 30.0)
        tread_depth = config.get('tread_depth', 10.0)
        tread_thickness = config.get('tread_thickness', 0.25)
        outside_diameter = config.get('outside_diameter', 72.0)

        # Calculate tread positioning
        outer_radius = outside_diameter / 2.0
        inner_radius = config.get('center_pole_diameter', 6.0) / 2.0

        for i, tread in enumerate(tread_data):
            z = tread['z_position']
            start_angle = tread['start_angle_deg']
            # Use the angle span calculated by geometry_calculator for this specific tread
            # This ensures proper alignment and respects total rotation
            angle_per_tread_deg = tread['tread_angle_deg']

            # Create pie-shaped wedge tread using simple approach
            # Build the wedge profile, then extrude and rotate

            # Convert angle to radians for math functions
            angle_rad = math.radians(angle_per_tread_deg)

            # Create wedge profile at origin, then rotate to position
            # Start at inner radius on X-axis, sweep to angle_per_tread
            wedge = (
                cq.Workplane("XY")
                .workplane(offset=z)
                # Create the wedge profile using line segments and arcs
                .moveTo(inner_radius, 0)  # Start at inner edge
                .lineTo(outer_radius, 0)  # Line to outer edge
                # Arc along outer radius (counter-clockwise is positive)
                .threePointArc(
                    (outer_radius * math.cos(angle_rad / 2), outer_radius * math.sin(angle_rad / 2)),  # Midpoint
                    (outer_radius * math.cos(angle_rad), outer_radius * math.sin(angle_rad))  # Endpoint
                )
                .lineTo(inner_radius * math.cos(angle_rad), inner_radius * math.sin(angle_rad))  # Back to inner
                # Arc along inner radius (clockwise is negative, but we go backwards)
                .threePointArc(
                    (inner_radius * math.cos(angle_rad / 2), inner_radius * math.sin(angle_rad / 2)),  # Midpoint
                    (inner_radius, 0)  # Back to start
                )
                .close()
                .extrude(tread_thickness)  # Extrude to create 3D wedge
                .rotate((0, 0, 0), (0, 0, 1), start_angle)  # Rotate to position
                .val()
            )

            # Add to assembly with unique name
            self.assembly.add(
                wedge,
                name=f"tread_{i+1}",
                color=cq.Color("lightgray")
            )

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return [
            'outside_diameter',
            'tread_count',
            'total_rotation',
            'overall_height',
            'tread_width',
            'tread_depth',
            'tread_thickness'
        ]

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
