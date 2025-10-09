"""
Handrail visualization module using CadQuery.

Generates helical handrail for spiral stair preview.
"""
import cadquery as cq
import math
from typing import Dict, Any, List, Tuple
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class HandrailStandardModuleCQ(BaseStairComponent):
    """CadQuery-based handrail generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("handrail_standard")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate handrail parameters."""
        required = ['handrail_radius', 'handrail_height', 'total_rotation', 'overall_height']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        # Validate ranges
        if config['handrail_radius'] <= 0:
            self.last_error = "Handrail radius must be positive"
            return False

        if config['handrail_height'] <= 0:
            self.last_error = "Handrail height must be positive"
            return False

        if config['overall_height'] <= 0:
            self.last_error = "Overall height must be positive"
            return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate helical handrail.

        Args:
            config: Must contain:
                - handrail_radius: Radius of handrail centerline in inches
                - handrail_height: Height above treads in inches  
                - handrail_diameter: Diameter of handrail tube in inches
                - total_rotation: Total rotation in degrees
                - overall_height: Total stair height in inches

        Returns:
            CadQuery Assembly with handrail
        """
        handrail_radius = config['handrail_radius']
        handrail_height = config['handrail_height']
        handrail_diameter = config.get('handrail_diameter', 1.5)
        total_rotation = config['total_rotation']
        overall_height = config['overall_height']
        
        # Calculate actual handrail centerline height (above floor)
        centerline_height = overall_height + handrail_height

        # Generate helix path using geometry calculator
        helix_points = SpiralStairGeometry.calculate_helix_points(
            radius=handrail_radius,
            height=centerline_height,
            total_rotation_degrees=total_rotation,
            steps=100  # More steps for smoother helix
        )

        # Create handrail using sweep operation
        # First create the profile (circle for handrail tube)
        profile_radius = handrail_diameter / 2.0
        profile = (
            cq.Workplane("XZ")
            .moveTo(handrail_radius, 0)
            .circle(profile_radius)
            .val()
        )

        # Create the path (wire from helix points)
        path = cq.Workplane("XY")
        for i, point in enumerate(helix_points):
            if i == 0:
                path = path.moveTo(point[0], point[1]).workplane(offset=point[2])
            else:
                path = path.lineTo(point[0], point[1]).workplane(offset=point[2])

        # Create wire from path points
        wire = path.wire()

        # Sweep the profile along the wire to create the handrail
        try:
            handrail = profile.sweep(wire)
        except:
            # Fallback: create handrail as series of cylinders along the helix
            handrail = self._create_handrail_from_segments(helix_points, profile_radius)

        # Add to assembly with name
        self.assembly.add(handrail, name="handrail_standard", color=cq.Color("darkgray"))

        return self.assembly

    def _create_handrail_from_segments(self, helix_points: List[Tuple[float, float, float]], 
                                      radius: float) -> cq.Workplane:
        """Create handrail as series of cylinder segments (fallback method)."""
        segments = []
        
        for i in range(len(helix_points) - 1):
            start_point = helix_points[i]
            end_point = helix_points[i + 1]
            
            # Calculate segment length and direction
            dx = end_point[0] - start_point[0]
            dy = end_point[1] - start_point[1] 
            dz = end_point[2] - start_point[2]
            
            # Create cylinder for this segment
            segment = (
                cq.Workplane("XY")
                .circle(radius)
                .extrude(math.sqrt(dx**2 + dy**2 + dz**2))
                .translate(start_point)
            )
            segments.append(segment)

        # Union all segments
        if segments:
            handrail = segments[0]
            for segment in segments[1:]:
                handrail = handrail.union(segment)
            return handrail
        else:
            # Return a simple cylinder as last resort
            return (
                cq.Workplane("XY")
                .circle(radius)
                .extrude(10)  # Default height
            )

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['handrail_radius', 'handrail_height', 'total_rotation', 'overall_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
