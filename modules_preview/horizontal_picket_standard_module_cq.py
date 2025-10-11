"""
Horizontal picket visualization module using CadQuery.

Generates horizontal pickets/cables between handrail and treads.
"""
import cadquery as cq
import math
from typing import Dict, Any, List, Tuple
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry


class HorizontalPicketStandardModuleCQ(BaseStairComponent):
    """CadQuery-based horizontal picket generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("horizontal_picket_standard")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate horizontal picket parameters."""
        required = ['picket_diameter', 'picket_spacing', 'total_rotation', 'overall_height', 'stair_radius']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate horizontal pickets between handrail and treads.

        Args:
            config: Must contain:
                - picket_diameter: Diameter of picket tubes in inches
                - picket_spacing: Vertical spacing between horizontal lines in inches
                - total_rotation: Total rotation in degrees
                - overall_height: Total stair height in inches
                - stair_radius: Radius of stair centerline in inches
                - handrail_height: Height of handrail above treads in inches

        Returns:
            CadQuery Assembly with horizontal pickets
        """
        # Reset assembly at start to prevent "already in assembly" errors
        self.assembly = cq.Assembly()

        picket_diameter = config['picket_diameter']
        picket_spacing = config['picket_spacing']
        total_rotation = config['total_rotation']
        overall_height = config['overall_height']
        stair_radius = config['stair_radius']
        handrail_height = config.get('handrail_height', 36.0)
        
        # Calculate number of horizontal picket lines
        num_horizontal_lines = int(handrail_height / picket_spacing)
        
        # Generate horizontal picket lines at different heights
        for line_idx in range(num_horizontal_lines):
            # Calculate height of this horizontal line
            line_height = (line_idx + 1) * picket_spacing
            
            # Calculate number of picket segments along this horizontal line
            num_segments = int(total_rotation / 15)  # One segment every 15 degrees
            
            for seg_idx in range(num_segments):
                # Calculate start and end angles for this segment
                start_angle_deg = seg_idx * 15
                end_angle_deg = min(start_angle_deg + 15, total_rotation)
                
                # Convert to radians
                start_angle_rad = math.radians(start_angle_deg)
                end_angle_rad = math.radians(end_angle_deg)
                
                # Calculate Z position along the spiral at this height
                t = line_height / handrail_height if handrail_height > 0 else 0
                z_position = overall_height * t + line_height
                
                # Calculate start and end positions
                start_x = stair_radius * math.cos(start_angle_rad)
                start_y = stair_radius * math.sin(start_angle_rad)
                end_x = stair_radius * math.cos(end_angle_rad)
                end_y = stair_radius * math.sin(end_angle_rad)
                
                # Calculate segment length
                segment_length = math.sqrt((end_x - start_x)**2 + (end_y - start_y)**2)
                
                # Create horizontal picket segment
                segment = (
                    cq.Workplane("XY")
                    .circle(picket_diameter / 2.0)
                    .extrude(segment_length)
                    .translate((start_x, start_y, z_position))
                    .rotate((0, 0, 0), (0, 0, 1), start_angle_deg + 90)  # Perpendicular to radius
                )
                
                # Add to assembly with unique name
                picket_name = f"horizontal_picket_{line_idx:02d}_{seg_idx:02d}"
                self.assembly.add(segment, name=picket_name, color=cq.Color("gray"))

        return self.assembly

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['picket_diameter', 'picket_spacing', 'total_rotation', 'overall_height', 'stair_radius']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
