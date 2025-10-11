"""
Handrail mid-landing visualization module using CadQuery.

Generates handrail sections for mid-landing platforms.
"""
import cadquery as cq
import math
from typing import Dict, Any
from core.base_component import BaseStairComponent


class HandrailMidlandingModuleCQ(BaseStairComponent):
    """CadQuery-based mid-landing handrail generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("handrail_midlanding")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate mid-landing handrail parameters."""
        required = ['handrail_diameter', 'landing_radius', 'landing_position_z', 'landing_angle_deg']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate handrail sections for mid-landing platform.

        Args:
            config: Must contain:
                - handrail_diameter: Diameter of handrail tube in inches
                - landing_radius: Radius of landing platform in inches
                - landing_position_z: Z position of landing in inches
                - landing_angle_deg: Angular position of landing in degrees
                - landing_width: Angular width of landing in degrees (default 90)

        Returns:
            CadQuery Assembly with mid-landing handrail sections
        """
        # Reset assembly at start to prevent "already in assembly" errors
        self.assembly = cq.Assembly()

        handrail_diameter = config['handrail_diameter']
        landing_radius = config['landing_radius']
        landing_z = config['landing_position_z']
        landing_angle = config['landing_angle_deg']
        landing_width = config.get('landing_width', 90)
        handrail_height = config.get('handrail_height', 36.0)
        
        # Create curved handrail section for landing
        # This will be a 90-degree arc at the landing radius
        arc_radius = landing_radius
        arc_angle = landing_width
        
        # Create the curved handrail
        # Start with a circle profile for the handrail tube
        profile_radius = handrail_diameter / 2.0
        
        # Create points for the arc path
        arc_points = []
        steps = 20
        start_angle = landing_angle - arc_angle / 2
        end_angle = landing_angle + arc_angle / 2
        
        for i in range(steps + 1):
            t = i / steps
            current_angle = start_angle + t * arc_angle
            angle_rad = math.radians(current_angle)
            x = arc_radius * math.cos(angle_rad)
            y = arc_radius * math.sin(angle_rad)
            arc_points.append((x, y, landing_z + handrail_height))
        
        # Create curved handrail as series of segments
        handrail_segments = []
        for i in range(len(arc_points) - 1):
            start = arc_points[i]
            end = arc_points[i + 1]
            
            # Calculate segment properties
            dx = end[0] - start[0]
            dy = end[1] - start[1]
            dz = end[2] - start[2]
            length = math.sqrt(dx**2 + dy**2 + dz**2)
            
            # Create cylinder segment
            segment = (
                cq.Workplane("XY")
                .circle(profile_radius)
                .extrude(length)
                .translate(start)
                .rotate((0, 0, 0), (dx, dy, dz), 0)  # Align with segment direction
            )
            handrail_segments.append(segment)
        
        # Union all segments
        if handrail_segments:
            curved_handrail = handrail_segments[0]
            for segment in handrail_segments[1:]:
                curved_handrail = curved_handrail.union(segment)
            
            # Add to assembly
            self.assembly.add(curved_handrail, name="mid_landing_handrail", color=cq.Color("gray"))
        
        # Add connection posts at start and end of curved section
        for i, point in enumerate([arc_points[0], arc_points[-1]]):
            post = (
                cq.Workplane("XY")
                .circle(profile_radius * 1.2)  # Slightly larger for posts
                .extrude(handrail_height)
                .translate((point[0], point[1], point[2] - handrail_height))
            )
            post_name = f"mid_landing_post_{i}"
            self.assembly.add(post, name=post_name, color=cq.Color("gray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['handrail_diameter', 'landing_radius', 'landing_position_z', 'landing_angle_deg']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
