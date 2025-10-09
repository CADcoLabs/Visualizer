"""
Horizontal Picket Mid-Landing Module - Multiple horizontal helixes for mid-landing stairs.

Generates 7-12 horizontal helixes at each vertical level for stairs with mid-landing.
Each level has lower helix (floor to mid-landing) and upper helix (mid-landing to top).
Enabled when BOTH horizontal picket checkbox and mid-landing checkbox are ON.

Based on proven handrail_midlanding.py pattern, adapted for horizontal pickets:
- Multiple levels (7-12) instead of single handrail
- Each level has lower helix + arc + upper helix
- Radius OUTSIDE stair: (outside_diameter / 2.0) + offset
- Heights evenly distributed from tread nosing to below handrail
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent


class HorizontalPicketMidLandingModule(BaseStairComponent):
    """
    Horizontal picket mid-landing component with multiple levels of two-helix systems.

    Per specification:
    - Multiple levels (7-12) each with:
      1. Lower helix: floor to mid-landing
      2. Connecting arc: at mid-landing
      3. Upper helix: mid-landing to top
    - Radius: (outside_diameter / 2.0) + offset (OUTSIDE stair)
    - Heights: evenly distributed in vertical space (~36")
    - Layer: PICKETS
    """

    def __init__(self):
        """Initialize horizontal picket mid-landing module."""
        super().__init__("HorizontalPicketMidLanding")
        self.lower_helix_entities = []  # List of lower helixes (one per level)
        self.upper_helix_entities = []  # List of upper helixes (one per level)
        self.connecting_arc_entities = []  # List of arcs (one per level)
        self.rail_heights = []  # Heights of each horizontal picket level

    def _normalize_angle_degrees(self, angle_degrees: float) -> float:
        """Normalizes an angle to be within 0 and 360 degrees."""
        normalized = angle_degrees % 360.0
        if normalized < 0:
            normalized += 360.0
        return normalized

    def _degrees_to_radians(self, angle_degrees: float) -> float:
        """Converts degrees to radians."""
        return math.radians(angle_degrees)

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate horizontal picket mid-landing parameters.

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

            # Validate mid-landing parameters
            mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
            if not mid_landing_enabled:
                raise ValueError("Horizontal picket mid-landing requires mid_landing_enabled to be True")

            mid_landing_position = basic_params.get("mid_landing_position")
            if mid_landing_position is None:
                raise ValueError("mid_landing_position is required")
            if not isinstance(mid_landing_position, int):
                raise ValueError("mid_landing_position must be an integer")
            if mid_landing_position < 2:
                raise ValueError("mid_landing_position must be at least 2")

            # Validate horizontal picket configuration
            if not horizontal_config.get("enabled", False):
                raise ValueError("horizontal_picket_configuration.enabled must be True")

            # Validate handrail is enabled
            if not handrail_config.get("enabled", False):
                raise ValueError("Handrail must be enabled for horizontal pickets")

            # Note: tread_angle and riser_height are captured by orchestrator after tread module runs
            tread_angle = config.get("tread_angle")
            if tread_angle is None:
                self.logger.debug("tread_angle not in config yet - will be captured from tread module")

            riser_height = config.get("riser_height")
            if riser_height is None:
                self.logger.debug("riser_height not in config yet - will be captured from tread module")

            return True

        except Exception as e:
            self.last_error = f"Parameter validation failed: {str(e)}"
            self.logger.error(f"{self.name}: {self.last_error}")
            raise

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        Generate horizontal picket mid-landing geometry (multiple levels, each with two helixes).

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

            self.logger.info("Generating horizontal pickets for mid-landing stairs (multiple levels)...")

            # Get data that's ALREADY calculated (from UI/orchestrator/tread module)
            basic_params = config["basic_parameters"]
            horizontal_config = config.get("horizontal_picket_configuration", {})
            handrail_config = config.get("handrail_configuration", {})

            outside_diameter = basic_params["outside_diameter"]
            overall_height = basic_params["overall_height"]
            total_rotation = basic_params["total_rotation"]
            mid_landing_position = basic_params["mid_landing_position"]

            # Get handrail height to know vertical space for horizontal pickets
            handrail_height_above_tread = handrail_config.get("height_above_tread", 36.0)

            # Get horizontal picket configuration
            rail_profile = horizontal_config.get("rail_profile", "square_1x1")
            offset_from_outside = horizontal_config.get("offset_from_outside", 0.5)  # Default 0.5" outside

            # From orchestrator (captured from tread module)
            tread_angle = config.get("tread_angle")
            if tread_angle is None:
                raise ValueError("tread_angle required but not found in config - ensure tread module runs before horizontal pickets")

            riser_height = config.get("riser_height")
            if riser_height is None:
                raise ValueError("riser_height required but not found in config - ensure tread module runs before horizontal pickets")

            # Calculate horizontal picket radius (OUTSIDE stair)
            horizontal_picket_radius = (outside_diameter / 2.0) + offset_from_outside

            # Calculate mid-landing elevation
            mid_landing_elevation = mid_landing_position * riser_height

            self.logger.debug(f"Horizontal picket radius: {horizontal_picket_radius:.3f}\" (outside_diameter {outside_diameter}\" + {offset_from_outside}\")")
            self.logger.debug(f"Mid-landing elevation: {mid_landing_elevation:.3f}\" (position {mid_landing_position} × riser {riser_height:.3f}\")")
            self.logger.debug(f"Tread angle: {tread_angle:.3f}° (from tread module)")

            # Calculate number of horizontal picket levels based on 4" sphere rule
            vertical_space = handrail_height_above_tread
            rail_thickness = self._get_rail_thickness(rail_profile)
            min_levels = math.ceil(vertical_space / 4.0) - 1
            num_levels = min(max(min_levels, 7), 12)  # 7 minimum, 12 maximum

            self.logger.info(f"Generating {num_levels} horizontal picket levels for {vertical_space:.1f}\" vertical space")

            # Calculate heights for each level
            self.rail_heights = self._calculate_rail_heights(vertical_space, num_levels, rail_thickness)

            # Log the calculated heights
            for i, height in enumerate(self.rail_heights):
                self.logger.debug(f"  Level {i+1}: {height:.3f}\" above tread nosing")

            # Set active layer
            autocad_interface.set_active_layer("PICKETS")

            # Generate helixes for each level
            for level_index, rail_height in enumerate(self.rail_heights):
                self.logger.info(f"Creating horizontal picket level {level_index + 1} at height {rail_height:.3f}\"...")

                # Create lower helix for this level
                self._create_lower_helix(
                    autocad_interface,
                    horizontal_picket_radius,
                    mid_landing_elevation,
                    mid_landing_position,
                    tread_angle,
                    overall_height,
                    rail_height,
                    level_index
                )

                # Create upper helix for this level
                self._create_upper_helix(
                    autocad_interface,
                    horizontal_picket_radius,
                    mid_landing_elevation,
                    overall_height,
                    mid_landing_position,
                    tread_angle,
                    total_rotation,
                    rail_height,
                    level_index
                )

                # Create connecting arc for this level
                self._create_connecting_arc(
                    autocad_interface,
                    horizontal_picket_radius,
                    mid_landing_elevation,
                    mid_landing_position,
                    tread_angle,
                    total_rotation,
                    rail_height,
                    level_index
                )

            self.is_generated = True
            self.logger.info(f"[OK] {len(self.rail_heights)} horizontal picket levels generated successfully")
            self.logger.info(f"    ({len(self.lower_helix_entities)} lower helixes, {len(self.upper_helix_entities)} upper helixes, {len(self.connecting_arc_entities)} arcs)")

            return True

        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            self.logger.error(f"{self.name}: {self.last_error}")
            self.logger.exception("Detailed error:")
            raise

    def _create_lower_helix(
        self,
        autocad_interface,
        horizontal_picket_radius: float,
        mid_landing_elevation: float,
        mid_landing_position: int,
        tread_angle: float,
        overall_height: float,
        rail_height: float,
        level_index: int
    ) -> None:
        """Create lower helix segment for one horizontal picket level."""
        self.logger.debug(f"Creating lower helix for level {level_index + 1}...")

        # Lower helix PoB: Same as handrail - one tread BEFORE first tread (at 0°)
        pob_angle = 0.0 - tread_angle

        # Calculate PoB point coordinates
        pob_angle_radians = math.radians(pob_angle)
        pob_x = horizontal_picket_radius * math.cos(pob_angle_radians)
        pob_y = horizontal_picket_radius * math.sin(pob_angle_radians)
        pob_z = rail_height  # This level's height

        # Lower helix height
        helix_height = mid_landing_elevation

        # Lower helix rotation
        rotation_to_midlanding = (mid_landing_position - 1) * tread_angle
        helix_total_rotation = rotation_to_midlanding + tread_angle
        turns = helix_total_rotation / 360.0

        # Check if mock or real mode
        is_mock = hasattr(autocad_interface, 'entities')

        if is_mock:
            # Mock mode
            center = (0.0, 0.0, rail_height)
            helix = autocad_interface.create_helix(
                center=center,
                base_radius=horizontal_picket_radius,
                top_radius=horizontal_picket_radius,
                height=helix_height,
                turns=turns
            )
            if helix is None:
                raise ValueError(f"Failed to create lower helix for level {level_index + 1} in mock mode")

            if hasattr(helix, '__setitem__'):
                helix['rotation'] = pob_angle
                helix['level_index'] = level_index
                helix['rail_height'] = rail_height

            self.lower_helix_entities.append(helix)

        else:
            # Real mode: SendCommand HELIX
            center_str = f"0,0,{rail_height:.6f}"
            pob_point_str = f"{pob_x:.6f},{pob_y:.6f},{pob_z:.6f}"
            height_str = f"{helix_height:.6f}"

            autocad_interface.send_command(f"_HELIX {center_str} {pob_point_str}  {height_str} ")

            model_space = autocad_interface.model_space
            if model_space is not None:
                helix = model_space.Item(model_space.Count - 1)
                helix.Turns = turns
                self.lower_helix_entities.append(helix)
            else:
                raise ValueError("Cannot access model space to retrieve lower helix entity")

    def _create_upper_helix(
        self,
        autocad_interface,
        horizontal_picket_radius: float,
        mid_landing_elevation: float,
        overall_height: float,
        mid_landing_position: int,
        tread_angle: float,
        total_rotation: float,
        rail_height: float,
        level_index: int
    ) -> None:
        """Create upper helix segment for one horizontal picket level."""
        self.logger.debug(f"Creating upper helix for level {level_index + 1}...")

        # Calculate rotation before mid-landing
        rotation_before_landing = (mid_landing_position - 1) * tread_angle
        landing_span = 90.0

        # First tread above landing angle
        first_tread_above_angle = rotation_before_landing + landing_span

        # Upper helix PoB
        upper_pob_angle = first_tread_above_angle - tread_angle

        # Calculate PoB point coordinates
        pob_angle_radians = math.radians(upper_pob_angle)
        pob_x = horizontal_picket_radius * math.cos(pob_angle_radians)
        pob_y = horizontal_picket_radius * math.sin(pob_angle_radians)
        pob_z = mid_landing_elevation + rail_height

        # Upper helix height
        helix_height = overall_height - mid_landing_elevation

        # Upper helix rotation
        rotation_after_landing = total_rotation - (rotation_before_landing + landing_span)
        helix_total_rotation = rotation_after_landing + tread_angle
        turns = helix_total_rotation / 360.0

        # Check if mock or real mode
        is_mock = hasattr(autocad_interface, 'entities')

        if is_mock:
            # Mock mode
            center = (0.0, 0.0, mid_landing_elevation + rail_height)
            helix = autocad_interface.create_helix(
                center=center,
                base_radius=horizontal_picket_radius,
                top_radius=horizontal_picket_radius,
                height=helix_height,
                turns=turns
            )
            if helix is None:
                raise ValueError(f"Failed to create upper helix for level {level_index + 1} in mock mode")

            if hasattr(helix, '__setitem__'):
                helix['rotation'] = upper_pob_angle
                helix['level_index'] = level_index
                helix['rail_height'] = rail_height

            self.upper_helix_entities.append(helix)

        else:
            # Real mode: SendCommand HELIX
            center_str = f"0,0,{mid_landing_elevation + rail_height:.6f}"
            pob_point_str = f"{pob_x:.6f},{pob_y:.6f},{pob_z:.6f}"
            height_str = f"{helix_height:.6f}"

            autocad_interface.send_command(f"_HELIX {center_str} {pob_point_str}  {height_str} ")

            model_space = autocad_interface.model_space
            if model_space is not None:
                helix = model_space.Item(model_space.Count - 1)
                helix.Turns = turns
                self.upper_helix_entities.append(helix)
            else:
                raise ValueError("Cannot access model space to retrieve upper helix entity")

    def _create_connecting_arc(
        self,
        autocad_interface,
        horizontal_picket_radius: float,
        mid_landing_elevation: float,
        mid_landing_position: int,
        tread_angle: float,
        total_rotation: float,
        rail_height: float,
        level_index: int
    ) -> None:
        """Create connecting arc at mid-landing for one horizontal picket level."""
        self.logger.debug(f"Creating connecting arc for level {level_index + 1}...")

        # Arc center
        arc_center = (0.0, 0.0, mid_landing_elevation + rail_height)

        # Calculate lower helix end angle
        lower_helix_pob_angle = 0.0 - tread_angle
        rotation_to_midlanding = (mid_landing_position - 1) * tread_angle
        lower_helix_total_rotation = rotation_to_midlanding + tread_angle
        arc_start_angle_degrees = lower_helix_pob_angle + lower_helix_total_rotation

        # Calculate upper helix start angle
        rotation_before_landing = (mid_landing_position - 1) * tread_angle
        landing_span = 90.0
        first_tread_above_angle = rotation_before_landing + landing_span
        arc_end_angle_degrees = first_tread_above_angle - tread_angle

        # Normalize angles
        arc_start_angle_degrees_norm = self._normalize_angle_degrees(arc_start_angle_degrees)
        arc_end_angle_degrees_norm = self._normalize_angle_degrees(arc_end_angle_degrees)

        # Convert to radians
        arc_start_angle_radians = self._degrees_to_radians(arc_start_angle_degrees_norm)
        arc_end_angle_radians = self._degrees_to_radians(arc_end_angle_degrees_norm)

        # Adjust for wrap-around
        if arc_end_angle_radians < arc_start_angle_radians:
            arc_end_angle_radians += 2 * math.pi

        try:
            arc = autocad_interface.create_arc(
                center=arc_center,
                radius=horizontal_picket_radius,
                start_angle=arc_start_angle_radians,
                end_angle=arc_end_angle_radians
            )
            if arc is None:
                raise ValueError(f"Failed to create connecting arc for level {level_index + 1}")

            self.connecting_arc_entities.append(arc)

        except Exception as e:
            self.logger.error(f"Failed to create connecting arc for level {level_index + 1}: {str(e)}")
            raise

    def _calculate_rail_heights(self, vertical_space: float, num_levels: int, rail_thickness: float) -> List[float]:
        """Calculate evenly distributed heights for horizontal picket levels."""
        total_rail_thickness = num_levels * rail_thickness
        available_for_gaps = vertical_space - total_rail_thickness
        gap_height = available_for_gaps / (num_levels + 1)

        heights = []
        for i in range(num_levels):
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
        """Get rail thickness from profile specification."""
        if "square_1x1" in rail_profile:
            return 1.0
        elif "square_0.75x0.75" in rail_profile:
            return 0.75
        elif "rectangular_1x2" in rail_profile:
            return 1.0
        elif "round_1" in rail_profile:
            return 1.0
        else:
            return 1.0

    def cleanup(self, autocad_interface) -> None:
        """Clean up created entities if generation fails."""
        try:
            is_mock = hasattr(autocad_interface, 'entities')

            all_entities = (
                self.lower_helix_entities +
                self.upper_helix_entities +
                self.connecting_arc_entities
            )

            for entity in all_entities:
                if is_mock:
                    if hasattr(autocad_interface, 'entities') and entity in autocad_interface.entities:
                        autocad_interface.entities.remove(entity)
                else:
                    if hasattr(entity, 'Delete'):
                        entity.Delete()

            self.logger.debug(f"Cleaned up {len(all_entities)} entities")
            self.lower_helix_entities = []
            self.upper_helix_entities = []
            self.connecting_arc_entities = []
            self.rail_heights = []

        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")

    def get_required_parameters(self) -> List[str]:
        """Get list of required configuration parameters."""
        return [
            "basic_parameters.outside_diameter",
            "basic_parameters.overall_height",
            "basic_parameters.total_rotation",
            "basic_parameters.mid_landing_enabled",
            "basic_parameters.mid_landing_position",
            "horizontal_picket_configuration.enabled",
            "handrail_configuration.enabled",
            "tread_angle",  # From orchestrator
            "riser_height"  # From orchestrator
        ]
