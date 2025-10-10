"""
Center pole visualization module using CadQuery.

Generates cylindrical center pole for spiral stair preview.
"""
import cadquery as cq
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
        Generate center pole cylinder.

        Args:
            config: Must contain:
                - pole_diameter: Diameter in inches
                - pole_height: Height in inches

        Returns:
            CadQuery Assembly with pole
        """
        # Reset assembly to prevent duplicate name errors
        self.assembly = cq.Assembly()

        diameter = config['pole_diameter']
        height = config['pole_height']
        radius = diameter / 2.0

        # Create cylinder centered at origin
        pole = (
            cq.Workplane("XY")
            .circle(radius)
            .extrude(height)
            .val()
        )

        # Add to assembly with name
        self.assembly.add(pole, name="center_pole", color=cq.Color("lightgray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['pole_diameter', 'pole_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
