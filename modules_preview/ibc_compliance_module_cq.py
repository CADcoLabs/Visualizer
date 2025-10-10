"""
IBC compliance visualization module using CadQuery.

Generates visual indicators for code compliance checking.
"""
import cadquery as cq
import math
from typing import Dict, Any, List, Tuple
from core.base_component import BaseStairComponent
from shared.geometry_calculator import SpiralStairGeometry, IBCCompliance


class IBCComplianceModuleCQ(BaseStairComponent):
    """CadQuery-based IBC compliance visualization generator."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__("ibc_compliance")
        self.config = config
        self.assembly = cq.Assembly()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate IBC compliance parameters."""
        required = ['outside_diameter', 'tread_count', 'total_rotation', 'overall_height']

        for param in required:
            if param not in config:
                self.last_error = f"Missing required parameter: {param}"
                return False

        return True

    def generate_geometry(self, config: Dict[str, Any]) -> cq.Assembly:
        """
        Generate IBC compliance visualization indicators.

        Args:
            config: Must contain:
                - outside_diameter: Stair outside diameter in inches
                - tread_count: Number of treads
                - total_rotation: Total rotation in degrees
                - overall_height: Total height in inches

        Returns:
            CadQuery Assembly with compliance indicators
        """
        # Reset assembly to prevent duplicate name errors
        self.assembly = cq.Assembly()

        # Normalize config for geometry calculator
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

        # Get tread data for compliance checking
        tread_data = SpiralStairGeometry.calculate_tread_positions(calc_config)
        stair_radius = config.get('outside_diameter', 72.0) / 2.0

        # Create 4-inch sphere visualization for picket gap compliance
        self._create_sphere_test(tread_data, stair_radius)
        
        # Create tread depth indicators
        self._create_tread_depth_indicators(tread_data, stair_radius)
        
        # Create headroom clearance indicator
        self._create_headroom_indicator(config, stair_radius)

        return self.assembly

    def _create_sphere_test(self, tread_data: List[Dict], stair_radius: float) -> None:
        """Create 4-inch sphere test visualization for picket gaps."""
        sphere_radius = IBCCompliance.MAX_PICKET_GAP / 2.0  # 2-inch radius for 4-inch sphere
        
        # Place spheres at critical points to test picket spacing
        for i, tread in enumerate(tread_data[::2]):  # Test every other tread
            angle_rad = math.radians(tread['start_angle_deg'])
            x = stair_radius * math.cos(angle_rad)
            y = stair_radius * math.sin(angle_rad)
            z = tread['z_position'] + 10.0  # Position above tread
            
            # Create sphere
            sphere = (
                cq.Workplane("XY")
                .sphere(sphere_radius)
                .translate((x, y, z))
            )
            
            # Add to assembly with transparent appearance
            sphere_name = f"compliance_sphere_{i:02d}"
            self.assembly.add(sphere, name=sphere_name, color=cq.Color(1.0, 0.0, 0.0, 0.3))  # Semi-transparent red

    def _create_tread_depth_indicators(self, tread_data: List[Dict], stair_radius: float) -> None:
        """Create visual indicators for tread depth compliance."""
        min_depth = IBCCompliance.MIN_TREAD_DEPTH
        
        for i, tread in enumerate(tread_data[:3]):  # Show first 3 treads as examples
            angle_rad = math.radians(tread['start_angle_deg'])
            x = stair_radius * math.cos(angle_rad)
            y = stair_radius * math.sin(angle_rad)
            z = tread['z_position']
            
            # Create tread depth indicator (a line showing minimum required depth)
            depth_indicator = (
                cq.Workplane("XY")
                .circle(0.125)  # Small cylinder for line
                .extrude(min_depth)
                .translate((x, y, z))
                .rotate((0, 0, 0), (0, 0, 1), tread['start_angle_deg'])
            )
            
            indicator_name = f"tread_depth_indicator_{i:02d}"
            self.assembly.add(depth_indicator, name=indicator_name, color=cq.Color(0.0, 1.0, 0.0))  # Green

    def _create_headroom_indicator(self, config: Dict[str, Any], stair_radius: float) -> None:
        """Create headroom clearance indicator (6' 8" minimum)."""
        min_headroom = 80.0  # 6' 8" in inches
        overall_height = config.get('overall_height', 120.0)
        
        # Create a horizontal plane at minimum headroom height
        headroom_plane = (
            cq.Workplane("XY")
            .box(stair_radius * 2, stair_radius * 2, 0.5, centered=True)
            .translate((0, 0, overall_height + min_headroom))
        )
        
        self.assembly.add(headroom_plane, name="headroom_indicator", color=cq.Color(1.0, 1.0, 0.0, 0.2))  # Semi-transparent yellow

    def get_required_parameters(self) -> list:
        """Return required parameter keys."""
        return ['outside_diameter', 'tread_count', 'total_rotation', 'overall_height']

    def cleanup(self) -> None:
        """Reset assembly."""
        self.assembly = cq.Assembly()
