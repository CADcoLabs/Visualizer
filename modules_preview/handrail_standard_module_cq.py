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
        # Reset assembly at start to prevent "already in assembly" errors
        self.assembly = cq.Assembly()

        handrail_radius = config['handrail_radius']
        handrail_height = config['handrail_height']
        handrail_diameter = config.get('handrail_diameter', 1.5)
        total_rotation = config['total_rotation']
        overall_height = config['overall_height']

        # Calculate actual handrail centerline height (above floor)
        # Handrail should start at handrail_height and end at overall_height + handrail_height
        start_height = handrail_height
        end_height = overall_height + handrail_height
        total_height = end_height - start_height

        # Generate helix path using geometry calculator
        helix_points = SpiralStairGeometry.calculate_helix_points(
            radius=handrail_radius,
            height=total_height,
            total_rotation_degrees=total_rotation,
            steps=100  # More steps for smoother helix
        )

        # Offset all points by start_height
        helix_points = [(x, y, z + start_height) for x, y, z in helix_points]

        # Create handrail as series of cylinder segments
        # This is more reliable than sweep for helical paths in CadQuery
        profile_radius = handrail_diameter / 2.0
        handrail = self._create_handrail_from_segments(helix_points, profile_radius)

        # Add to assembly with name
        self.assembly.add(handrail, name="handrail_standard", color=cq.Color("gray"))

        return self.assembly

    def _create_handrail_from_segments(self, helix_points: List[Tuple[float, float, float]],
                                      radius: float) -> cq.Workplane:
        """Create handrail as series of cylinder segments along helix path."""
        if not helix_points or len(helix_points) < 2:
            # Return a simple cylinder as fallback
            return (
                cq.Workplane("XY")
                .circle(radius)
                .extrude(10)
            )

        segments = []

        for i in range(len(helix_points) - 1):
            start_point = helix_points[i]
            end_point = helix_points[i + 1]

            # Calculate segment vector and length
            dx = end_point[0] - start_point[0]
            dy = end_point[1] - start_point[1]
            dz = end_point[2] - start_point[2]
            segment_length = math.sqrt(dx**2 + dy**2 + dz**2)

            if segment_length < 0.001:  # Skip zero-length segments
                continue

            # Calculate rotation angles to align cylinder with segment direction
            # Default cylinder is along Z-axis, we need to rotate it to align with (dx, dy, dz)
            horizontal_distance = math.sqrt(dx**2 + dy**2)

            # Angle from Z-axis (elevation angle)
            if horizontal_distance > 0.001:
                elevation_angle = math.degrees(math.atan2(horizontal_distance, dz))
            else:
                elevation_angle = 0 if dz > 0 else 180

            # Angle around Z-axis (azimuth angle)
            azimuth_angle = math.degrees(math.atan2(dy, dx))

            # Create cylinder segment aligned with Z-axis
            segment = (
                cq.Workplane("XY")
                .circle(radius)
                .extrude(segment_length)
            )

            # Rotate to align with segment direction
            # First rotate around Y-axis for elevation
            if abs(elevation_angle) > 0.001:
                segment = segment.rotate((0, 0, 0), (0, 1, 0), elevation_angle)

            # Then rotate around Z-axis for azimuth
            if abs(azimuth_angle) > 0.001:
                segment = segment.rotate((0, 0, 0), (0, 0, 1), azimuth_angle)

            # Translate to start position
            segment = segment.translate(start_point)

            segments.append(segment)

        # Union all segments
        if segments:
            handrail = segments[0]
            for segment in segments[1:]:
                try:
                    handrail = handrail.union(segment)
                except:
                    # If union fails, skip this segment
                    pass
            return handrail
        else:
            # Return a simple cylinder as fallback
            return (
                cq.Workplane("XY")
                .circle(radius)
                .extrude(10)
            )

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['handrail_radius', 'handrail_height', 'total_rotation', 'overall_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
