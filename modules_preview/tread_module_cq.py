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
        radius = outside_diameter / 2.0

        for i, tread in enumerate(tread_data):
            # Calculate center point from geometry data
            angle_rad = math.radians(tread['start_angle_deg'])
            x = radius * math.cos(angle_rad)
            y = radius * math.sin(angle_rad)
            z = tread['z_position']

            # Create tread solid for this position
            tread_solid = (
                cq.Workplane("XY")
                .box(tread_width, tread_depth, tread_thickness, centered=(True, False, False))
                .translate((x, y, z))
                .rotate((0, 0, 0), (0, 0, 1), tread['start_angle_deg'])
                .val()
            )

            # Add to assembly with unique name
            self.assembly.add(
                tread_solid,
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
