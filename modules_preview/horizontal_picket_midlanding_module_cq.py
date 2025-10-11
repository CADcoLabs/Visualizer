"""
Horizontal picket mid-landing visualization module using CadQuery.

Generates horizontal pickets/cables for mid-landing platforms.
"""
import cadquery as cq
import math
from typing import Dict, Any
from core.base_component import BaseStairComponent


class HorizontalPicketMidlandingModuleCQ(BaseStairComponent):
    """CadQuery-based mid-landing horizontal picket generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("horizontal_picket_midlanding")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate mid-landing horizontal picket parameters."""
        required = ['picket_diameter', 'landing_radius', 'landing_position_z', 'landing_angle_deg']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate horizontal pickets for mid-landing platform.

        Args:
            config: Must contain:
                - picket_diameter: Diameter of picket tubes in inches
                - landing_radius: Radius of landing platform in inches
                - landing_position_z: Z position of landing in inches
                - landing_angle_deg: Angular position of landing in degrees
                - landing_width: Angular width of landing in degrees (default 90)
                - picket_spacing: Number of horizontal lines (default 3)

        Returns:
            CadQuery Assembly with mid-landing horizontal pickets
        """
        # Reset assembly at start to prevent "already in assembly" errors
        self.assembly = cq.Assembly()

        picket_diameter = config['picket_diameter']
        landing_radius = config['landing_radius']
        landing_z = config['landing_position_z']
        landing_angle = config['landing_angle_deg']
        landing_width = config.get('landing_width', 90)
        num_horizontal_lines = config.get('picket_spacing', 3)
        
        # Create radial horizontal pickets for the landing
        # These go from the center pole opening to the outer edge
        
        start_angle = landing_angle - landing_width / 2
        end_angle = landing_angle + landing_width / 2
        
        # Generate horizontal pickets at different radial positions
        for line_idx in range(num_horizontal_lines):
            # Calculate radial position (from center to outer edge)
            t = (line_idx + 1) / (num_horizontal_lines + 1)
            radial_position = landing_radius * t
            
            # Calculate height for this horizontal line
            line_height = landing_z + 36.0  # Standard handrail height
            
            # Calculate start and end points of the radial line
            start_angle_rad = math.radians(start_angle)
            end_angle_rad = math.radians(end_angle)
            
            # Create arc-shaped horizontal picket
            arc_points = []
            steps = 10
            for i in range(steps + 1):
                t_arc = i / steps
                current_angle = start_angle + t_arc * landing_width
                angle_rad = math.radians(current_angle)
                x = radial_position * math.cos(angle_rad)
                y = radial_position * math.sin(angle_rad)
                arc_points.append((x, y, line_height))
            
            # Create horizontal picket as series of segments
            handrail_segments = []
            for i in range(len(arc_points) - 1):
                start = arc_points[i]
                end = arc_points[i + 1]
                
                # Calculate segment properties
                dx = end[0] - start[0]
                dy = end[1] - start[1]
                length = math.sqrt(dx**2 + dy**2)
                
                # Create cylinder segment
                segment = (
                    cq.Workplane("XY")
                    .circle(picket_diameter / 2.0)
                    .extrude(length)
                    .translate(start)
                    .rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(dy, dx)) + 90)
                )
                handrail_segments.append(segment)
            
            # Union all segments for this horizontal line
            if handrail_segments:
                horizontal_line = handrail_segments[0]
                for segment in handrail_segments[1:]:
                    horizontal_line = horizontal_line.union(segment)
                
                # Add to assembly
                line_name = f"mid_landing_horizontal_{line_idx:02d}"
                self.assembly.add(horizontal_line, name=line_name, color=cq.Color("gray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['picket_diameter', 'landing_radius', 'landing_position_z', 'landing_angle_deg']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
