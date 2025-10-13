"""
Center pole visualization module using CadQuery.

Generates cylindrical center pole for spiral stair preview with mounting plate.
"""
import cadquery as cq
import math
from typing import Dict, Any
from core.base_component import BaseStairComponent


class CenterPoleModuleCQ(BaseStairComponent):
    """CadQuery-based center pole generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("center_pole")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate center pole parameters."""
        required = ['pole_diameter', 'pole_height']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        # Validate ranges
        if config['pole_diameter'] <= 0:
            self.last_error = "Pole diameter must be positive"
            return False

        if config['pole_height'] <= 0:
            self.last_error = "Pole height must be positive"
            return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate center pole cylinder with mounting plate at base.

        Args:
            config: Must contain:
                - pole_diameter: Diameter in inches
                - pole_height: Height in inches
                - mounting_plate_diameter: Plate diameter in inches (default: 10.0)
                - mounting_plate_thickness: Plate thickness in inches (default: 0.5)
                - mounting_hole_diameter: Hole diameter in inches (default: 0.625)
                - mounting_hole_offset: Offset from plate edge in inches (default: 0.75)

        Returns:
            CadQuery Assembly with pole and mounting plate
        """
        # Reset assembly to prevent duplicate name errors
        self.assembly = cq.Assembly()

        # Pole parameters
        pole_diameter = config['pole_diameter']
        pole_height = config['pole_height']
        pole_radius = pole_diameter / 2.0

        # Mounting plate parameters
        plate_diameter = config.get('mounting_plate_diameter', 10.0)
        plate_thickness = config.get('mounting_plate_thickness', 0.5)
        plate_radius = plate_diameter / 2.0
        hole_diameter = config.get('mounting_hole_diameter', 0.625)
        hole_offset = config.get('mounting_hole_offset', 0.75)

        # Calculate hole pattern radius (offset from outside edge)
        hole_pattern_radius = plate_radius - hole_offset

        # Create center pole cylinder
        pole = (
            cq.Workplane("XY")
            .circle(pole_radius)
            .extrude(pole_height)
            .val()
        )

        # Create mounting plate base
        mounting_plate = (
            cq.Workplane("XY")
            .circle(plate_radius)
            .extrude(plate_thickness)
            .val()
        )

        # Create four holes in polar array pattern (0°, 90°, 180°, 270°)
        hole_radius = hole_diameter / 2.0
        for angle_deg in [0, 90, 180, 270]:
            angle_rad = math.radians(angle_deg)
            hole_x = hole_pattern_radius * math.cos(angle_rad)
            hole_y = hole_pattern_radius * math.sin(angle_rad)

            # Create hole cylinder
            hole = (
                cq.Workplane("XY")
                .center(hole_x, hole_y)
                .circle(hole_radius)
                .extrude(plate_thickness)
                .val()
            )

            # Subtract hole from mounting plate
            mounting_plate = mounting_plate.cut(hole)

        # Combine pole and mounting plate
        center_pole_assembly = pole.fuse(mounting_plate)

        # Add to assembly with name
        self.assembly.add(center_pole_assembly, name="center_pole_with_plate", color=cq.Color("lightgray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['pole_diameter', 'pole_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
