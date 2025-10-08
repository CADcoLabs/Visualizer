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
        # Use shared geometry calculator
        tread_data = SpiralStairGeometry.calculate_tread_positions(config)

        # Create a single template tread solid before the loop
        tread_solid = cq.Workplane("XY").box(
            config['tread_width'],
            config['tread_depth'],
            config['tread_thickness'],
            centered=(True, False, False)
        ).val()

        for tread in tread_data:
            # Create a unique location for each tread
            loc = cq.Location(
                cq.Vector(tread['center_point']),
                cq.Vector(0, 0, 1), 
                tread['rotation_angle']
            )

            # Add the template solid to the assembly at the new location
            self.assembly.add(
                tread_solid,
                name=f"tread_{tread['tread_number']}",
                loc=loc,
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
