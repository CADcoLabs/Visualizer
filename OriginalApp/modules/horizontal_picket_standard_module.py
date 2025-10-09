"""
Horizontal Picket Standard Module - Multiple horizontal helixes for standard spiral stairs.

Generates 7-12 horizontal helixes (horizontal pickets) for stairs without mid-landing.
Enabled when horizontal picket checkbox is ON and mid-landing checkbox is OFF.

IMPLEMENTATION NOTE:
Based on proven handrail_standard_module.py pattern, adapted for horizontal pickets:
- Multiple helixes (7-12 levels) instead of single helix
- Radius OUTSIDE stair: (outside_diameter / 2.0) + offset
- Heights evenly distributed from tread nosing to below handrail (~36" vertical space)
- 4" sphere rule compliance for vertical spacing between levels
- Uses SendCommand("_HELIX") approach in real AutoCAD mode (same as handrail)
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent


class HorizontalPicketStandardModule(BaseStairComponent):
    """
    Horizontal picket component that creates multiple horizontal helixes.

    Per specification:
    - Multiple helixes (7-12 levels) from tread nosing to below handrail
    - Radius: (outside_diameter / 2.0) + offset (OUTSIDE stair)
    - Each starts one tread_angle clockwise from first tread (at 0°)
    - Heights: evenly distributed in vertical space (~36")
    - Turns: (total_rotation + tread_angle) / 360.0
    - Layer: PICKETS
    """

    def __init__(self):
        """Initialize horizontal picket standard module."""
        super().__init__("HorizontalPicketStandard")
        self.helix_entities = []  # List of helix entities (one per level)
        self.rail_heights = []    # Heights of each horizontal picket level

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate horizontal picket parameters.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        try:
            # Clear any previous error
            self.last_error = None

            # SECURITY: Validate configuration security before processing
            self._validate_configuration_security(config)

            basic_params = config.get("basic_parameters", {})
            horizontal_config = config.get("horizontal_picket_configuration", {})
            handrail_config = config.get("handrail_configuration", {})

            # Validate basic parameters
            outside_diameter = basic_params.get("outside_diameter")
            if outside_diameter is None:
                raise ValueError("outside_diameter is required")
            if not isinstance(outside_diameter, (int, float)):
                raise ValueError("outside_diameter must be a number")
            if outside_diameter <= 0:
                raise ValueError("outside_diameter must be greater than 0")

            overall_height = basic_params.get("overall_height")
            if overall_height is None:
                raise ValueError("overall_height is required")
            if not isinstance(overall_height, (int, float)):
                raise ValueError("overall_height must be a number")
            if overall_height <= 0:
                raise ValueError("overall_height must be greater than 0")

            total_rotation = basic_params.get("total_rotation")
            if total_rotation is None:
                raise ValueError("total_rotation is required")
            if not isinstance(total_rotation, (int, float)):
                raise ValueError("total_rotation must be a number")
            if total_rotation <= 0:
                raise ValueError("total_rotation must be greater than 0")

            # Validate horizontal picket configuration
            if not horizontal_config.get("enabled", False):
                raise ValueError("horizontal_picket_configuration.enabled must be True")

            # Validate that mid-landing is NOT enabled
            mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
            if mid_landing_enabled:
                raise ValueError("Standard horizontal picket should not be used with mid-landing enabled")

            # Validate handrail is enabled (horizontal pickets run below handrail)
            if not handrail_config.get("enabled", False):
                raise ValueError("Handrail must be enabled for horizontal pickets")

            # Validate tread_angle is available (should be set by orchestrator after tread module)
            tread_angle = config.get("tread_angle")
            if tread_angle is None:
                # If not set by orchestrator, we'll calculate it from basic parameters
                self.logger.debug("tread_angle not in config, will calculate from basic_parameters")

            return True

        except Exception as e:
            self.last_error = f"Parameter validation failed: {str(e)}"
            self.logger.error(f"{self.name}: {self.last_error}")
            raise

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        Generate horizontal picket geometry as multiple helixes.

        Args:
            autocad_interface: AutoCAD interface (real or mock)
            config: Validated configuration parameters

        Returns:
            bool: True if generation successful

        Raises:
            Exception: If AutoCAD operations fail
        """
        try:
            # Clear any previous error
            self.last_error = None

            self.logger.info("Generating horizontal pickets (multiple helixes)...")

            # Extract configuration
            basic_params = config.get("basic_parameters", {})
            horizontal_config = config.get("horizontal_picket_configuration", {})
            handrail_config = config.get("handrail_configuration", {})

            outside_diameter = basic_params["outside_diameter"]
            overall_height = basic_params["overall_height"]
            total_rotation = basic_params["total_rotation"]

            # Get handrail height to know vertical space for horizontal pickets
            handrail_height_above_tread = handrail_config.get("height_above_tread", 36.0)

            # Get horizontal picket configuration
            rail_profile = horizontal_config.get("rail_profile", "square_1x1")
            offset_from_outside = horizontal_config.get("offset_from_outside", 0.5)  # Default 0.5" outside

            # Get or calculate tread_angle
            tread_angle = config.get("tread_angle")
            if tread_angle is None:
                # Calculate from basic parameters if not provided by orchestrator
                num_treads = basic_params.get("number_of_treads")
                if num_treads:
                    tread_angle = total_rotation / num_treads
                    self.logger.debug(f"Calculated tread_angle: {tread_angle}° from {num_treads} treads")
                else:
                    raise ValueError("tread_angle not in config and cannot calculate without number_of_treads")

            # Calculate horizontal picket radius (OUTSIDE stair)
            horizontal_picket_radius = (outside_diameter / 2.0) + offset_from_outside
            self.logger.debug(f"Horizontal picket radius: {horizontal_picket_radius:.3f}\" (outside_diameter {outside_diameter}\" + {offset_from_outside}\")")

            # Calculate number of horizontal picket levels based on 4" sphere rule
            # Vertical space available: from tread nosing (0) to just below handrail
            vertical_space = handrail_height_above_tread

            # Get rail thickness from profile (estimate for now)
            rail_thickness = self._get_rail_thickness(rail_profile)

            # Calculate optimal number of levels for 4" sphere rule
            # We need (n+1) gaps for n rails, each gap ≤ 4.0"
            # So: vertical_space / (n+1) ≤ 4.0
            # Therefore: n ≥ (vertical_space / 4.0) - 1
            min_levels = math.ceil(vertical_space / 4.0) - 1
            max_levels = 12  # User-specified maximum

            # Use minimum required for 4" compliance, capped at max
            num_levels = min(max(min_levels, 7), max_levels)  # 7 minimum, 12 maximum

            self.logger.info(f"Generating {num_levels} horizontal picket levels for {vertical_space:.1f}\" vertical space")

            # Calculate heights for each level (evenly distributed)
            self.rail_heights = self._calculate_rail_heights(vertical_space, num_levels, rail_thickness)

            # Log the calculated heights
            for i, height in enumerate(self.rail_heights):
                self.logger.debug(f"  Level {i+1}: {height:.3f}\" above tread nosing")

            # Validate 4" sphere rule compliance
            max_gap = self._validate_sphere_rule(self.rail_heights, vertical_space, rail_thickness)
            if max_gap > 4.0:
                self.logger.warning(f"4\" sphere rule violation: max gap = {max_gap:.3f}\"")

            # PoB angle: one tread_angle clockwise from first tread (at 0°)
            pob_angle = 0.0 - tread_angle
            self.logger.debug(f"PoB angle: {pob_angle:.3f}° (0° - {tread_angle:.3f}°)")

            # Helix height: from floor to top
            helix_height = overall_height
            self.logger.debug(f"Helix height: {helix_height:.3f}\"")

            # Number of turns
            # CRITICAL: Helix must extend one tread_angle beyond total_rotation
            helix_total_rotation = total_rotation + tread_angle
            turns = helix_total_rotation / 360.0
            self.logger.debug(f"Number of turns: {turns:.4f} (({total_rotation}° + {tread_angle:.3f}°) / 360°)")

            # Set active layer
            autocad_interface.set_active_layer("PICKETS")

            # Calculate PoB point X and Y coordinates (Z varies per level)
            pob_angle_radians = math.radians(pob_angle)
            pob_x = horizontal_picket_radius * math.cos(pob_angle_radians)
            pob_y = horizontal_picket_radius * math.sin(pob_angle_radians)

            self.logger.debug(f"PoB point X,Y: ({pob_x:.4f}, {pob_y:.4f})")
            self.logger.debug(f"This point defines both radius ({horizontal_picket_radius:.4f}\") and starting angle ({pob_angle:.3f}°)")

            # Check if we're in mock or real mode
            is_mock = hasattr(autocad_interface, 'entities')

            # Generate a helix for each horizontal picket level
            for level_index, rail_height in enumerate(self.rail_heights):
                self.logger.info(f"Creating horizontal picket level {level_index + 1} at height {rail_height:.3f}\"...")

                # PoB Z coordinate for this level
                pob_z = rail_height

                if is_mock:
                    # Mock mode: create helix using existing create_helix method
                    center = (0.0, 0.0, rail_height)  # Z at this level's height
                    helix = autocad_interface.create_helix(
                        center=center,
                        base_radius=horizontal_picket_radius,
                        top_radius=horizontal_picket_radius,
                        height=helix_height,
                        turns=turns
                    )
                    if helix is None:
                        raise ValueError(f"Failed to create helix for level {level_index + 1} in mock mode")

                    # Apply rotation in mock mode
                    if hasattr(helix, '__setitem__'):
                        helix['rotation'] = pob_angle
                        helix['level_index'] = level_index
                        helix['rail_height'] = rail_height
                        self.logger.debug(f"Mock mode: Set helix rotation to {pob_angle:.3f}°")

                    self.helix_entities.append(helix)
                    self.logger.debug(f"Helix level {level_index + 1} created successfully in mock mode")

                else:
                    # Real AutoCAD mode: use SendCommand with HELIX interactive command
                    self.logger.info(f"Using SendCommand HELIX approach for level {level_index + 1}...")

                    try:
                        # Issue HELIX command with PoB point defining radius + angle
                        center_str = f"0,0,{rail_height:.6f}"  # Center at this level's height
                        pob_point_str = f"{pob_x:.6f},{pob_y:.6f},{pob_z:.6f}"
                        height_str = f"{helix_height:.6f}"

                        # Send HELIX command sequence
                        autocad_interface.send_command(f"_HELIX {center_str} {pob_point_str}  {height_str} ")

                        self.logger.debug(f"Sent HELIX command: center={center_str}, PoB point={pob_point_str}, height={height_str}")

                        # Get the most recently created object (the helix)
                        model_space = autocad_interface.model_space
                        if model_space is not None:
                            if model_space.Count > 0:
                                helix = model_space.Item(model_space.Count - 1)

                                # Set the Turns property to match user's rotation
                                helix.Turns = turns
                                self.logger.debug(f"Set helix Turns property to {turns:.3f}")

                                self.helix_entities.append(helix)
                                self.logger.info(f"Helix level {level_index + 1} created successfully using SendCommand approach")
                            else:
                                raise ValueError(f"No entities in model space after HELIX command for level {level_index + 1}")
                        else:
                            raise ValueError("Cannot access model space to retrieve helix entity")

                    except Exception as e:
                        self.logger.error(f"SendCommand HELIX approach failed for level {level_index + 1}: {str(e)}")
                        raise

            self.is_generated = True
            self.logger.info(f"[OK] {len(self.helix_entities)} horizontal picket levels generated successfully")
            self.logger.info(f"    Radius: {horizontal_picket_radius:.2f}\", Heights: {min(self.rail_heights):.2f}\" - {max(self.rail_heights):.2f}\"")
            self.logger.info(f"    Turns: {turns:.2f}, 4\" sphere rule: {'✓ COMPLIANT' if max_gap <= 4.0 else '✗ VIOLATION'}")

            return True

        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            self.logger.error(f"{self.name}: {self.last_error}")
            self.logger.exception("Detailed error:")
            raise

    def cleanup(self, autocad_interface) -> None:
        """
        Clean up created entities if generation fails.

        Args:
            autocad_interface: AutoCAD interface (real or mock)
        """
        try:
            if self.helix_entities:
                # Check if we're in mock or real mode
                is_mock = hasattr(autocad_interface, 'entities')

                for helix in self.helix_entities:
                    if is_mock:
                        # Mock mode: remove from entities list
                        if hasattr(autocad_interface, 'entities') and helix in autocad_interface.entities:
                            autocad_interface.entities.remove(helix)
                    else:
                        # Real AutoCAD mode: delete entity
                        if hasattr(helix, 'Delete'):
                            helix.Delete()

                self.logger.debug(f"Cleaned up {len(self.helix_entities)} helix entities")
                self.helix_entities = []
                self.rail_heights = []

        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")

    def _calculate_rail_heights(self, vertical_space: float, num_levels: int, rail_thickness: float) -> List[float]:
        """
        Calculate evenly distributed heights for horizontal picket levels.

        Args:
            vertical_space: Total vertical space available (tread nosing to handrail)
            num_levels: Number of horizontal picket levels
            rail_thickness: Thickness of each rail

        Returns:
            List of heights for each level
        """
        # Gap calculation: (vertical_space - total_rail_thickness) / (num_levels + 1)
        total_rail_thickness = num_levels * rail_thickness
        available_for_gaps = vertical_space - total_rail_thickness
        gap_height = available_for_gaps / (num_levels + 1)

        heights = []
        for i in range(num_levels):
            # Height = first_gap + (i * (gap + rail_thickness)) + (rail_thickness / 2)
            # This places the center of each rail
            height = gap_height + (i * (gap_height + rail_thickness)) + (rail_thickness / 2.0)
            heights.append(height)

        # Add one more picket at bottom with same spacing
        bottom_height = heights[0] - (gap_height + rail_thickness)
        heights.insert(0, bottom_height)
        
        # Add one more picket at bottom with same spacing
        bottom_height = heights[0] - (gap_height + rail_thickness)
        heights.insert(0, bottom_height)

        return heights

    def _get_rail_thickness(self, rail_profile: str) -> float:
        """
        Get rail thickness from profile specification.

        Args:
            rail_profile: Rail profile string (e.g., "square_1x1")

        Returns:
            Rail thickness in inches
        """
        # Parse profile string to extract thickness
        if "square_1x1" in rail_profile:
            return 1.0
        elif "square_0.75x0.75" in rail_profile:
            return 0.75
        elif "rectangular_1x2" in rail_profile:
            return 1.0  # Use smaller dimension for gap calculation
        elif "round_1" in rail_profile:
            return 1.0
        else:
            # Default assumption
            return 1.0

    def _validate_sphere_rule(self, rail_heights: List[float], vertical_space: float, rail_thickness: float) -> float:
        """
        Validate 4" sphere rule compliance for horizontal picket spacing.

        Args:
            rail_heights: Heights of each horizontal picket level
            vertical_space: Total vertical space
            rail_thickness: Thickness of each rail

        Returns:
            Maximum gap found in the system
        """
        gaps = []

        # Gap from tread surface to first rail
        first_gap = rail_heights[0] - (rail_thickness / 2.0)
        gaps.append(first_gap)

        # Gaps between adjacent rails
        for i in range(len(rail_heights) - 1):
            gap = rail_heights[i + 1] - rail_heights[i] - rail_thickness
            gaps.append(gap)

        # Gap from last rail to handrail (top of vertical space)
        last_gap = vertical_space - rail_heights[-1] - (rail_thickness / 2.0)
        gaps.append(last_gap)

        max_gap = max(gaps)

        self.logger.debug(f"4\" sphere rule check:")
        self.logger.debug(f"  First gap: {first_gap:.3f}\"")
        for i, gap in enumerate(gaps[1:-1]):
            self.logger.debug(f"  Gap {i+1}-{i+2}: {gap:.3f}\"")
        self.logger.debug(f"  Last gap: {last_gap:.3f}\"")
        self.logger.debug(f"  Maximum gap: {max_gap:.3f}\" (4\" sphere rule: {'✓ PASS' if max_gap <= 4.0 else '✗ FAIL'})")

        return max_gap

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List[str]: Required parameter names
        """
        return [
            "basic_parameters.outside_diameter",
            "basic_parameters.overall_height",
            "basic_parameters.total_rotation",
            "horizontal_picket_configuration.enabled",
            "handrail_configuration.enabled"
        ]
