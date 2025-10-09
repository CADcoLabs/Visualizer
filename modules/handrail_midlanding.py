"""
Mid-Landing Handrail Module - Two helix system for stairs with mid-landing.

Generates handrail with lower helix (floor to mid-landing) and upper helix (mid-landing to top).
Enabled when BOTH handrail checkbox and mid-landing checkbox are ON.

Uses proven SendCommand HELIX pattern from standard handrail module.
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent


class MidLandingHandrailModule(BaseStairComponent):
    """
    Mid-landing handrail component with two helixes.

    Per specification:
    1. Lower helix: floor to mid-landing
    2. Upper helix: mid-landing to top
    (Horizontal arc to be added later)

    All segments share the same radius: (outside_diameter / 2.0) - 0.75 inches
    Uses proven SendCommand HELIX with PoB point positioning.
    """

    def __init__(self):
        """Initialize mid-landing handrail module."""
        super().__init__("MidLandingHandrail")
        self.lower_helix_entity = None
        self.upper_helix_entity = None
        self.connecting_arc_entity = None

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
        Validate mid-landing handrail parameters.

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
                raise ValueError("Mid-landing handrail requires mid_landing_enabled to be True")

            mid_landing_position = basic_params.get("mid_landing_position")
            if mid_landing_position is None:
                raise ValueError("mid_landing_position is required")
            if not isinstance(mid_landing_position, int):
                raise ValueError("mid_landing_position must be an integer")
            if mid_landing_position < 2:
                raise ValueError("mid_landing_position must be at least 2")

            # Validate handrail configuration
            if not handrail_config.get("enabled", False):
                raise ValueError("handrail_configuration.enabled must be True")

            # Note: tread_angle and riser_height are captured by orchestrator after tread module runs
            # They won't be available during validation, only during generation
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
        Generate mid-landing handrail geometry (two helixes).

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

            self.logger.info("Generating mid-landing handrail (two helixes)...")

            # Get data that's ALREADY calculated (from UI/orchestrator/tread module)
            basic_params = config["basic_parameters"]
            handrail_config = config.get("handrail_configuration", {})
            outside_diameter = basic_params["outside_diameter"]
            overall_height = basic_params["overall_height"]
            total_rotation = basic_params["total_rotation"]
            mid_landing_position = basic_params["mid_landing_position"]
            
            # Get handrail height above tread for Z-lift (from UI)
            handrail_height_above_tread = handrail_config.get("height_above_tread", 36.0)

            # From orchestrator (captured from tread module)
            tread_angle = config.get("tread_angle")
            if tread_angle is None:
                raise ValueError("tread_angle required but not found in config - ensure tread module runs before handrail")

            riser_height = config.get("riser_height")
            if riser_height is None:
                raise ValueError("riser_height required but not found in config - ensure tread module runs before handrail")

            # Calculate handrail radius (same for both helixes)
            handrail_radius = (outside_diameter / 2.0) - 0.75

            # Calculate mid-landing elevation - SIMPLE multiplication!
            mid_landing_elevation = mid_landing_position * riser_height

            self.logger.debug(f"Handrail radius: {handrail_radius:.3f}\" (outside_diameter {outside_diameter}\" - 0.75\")")
            self.logger.debug(f"Mid-landing elevation: {mid_landing_elevation:.3f}\" (position {mid_landing_position} × riser {riser_height:.3f}\")")
            self.logger.debug(f"Tread angle: {tread_angle:.3f}° (from tread module)")
            self.logger.debug(f"Applied Z-lift: {handrail_height_above_tread:.3f}\" from user input")

            # Set active layer
            autocad_interface.set_active_layer("HANDRAILS")

            # Generate the two helixes with Z-lift applied during creation
            self._create_lower_helix(
                autocad_interface,
                handrail_radius,
                mid_landing_elevation,
                mid_landing_position,
                tread_angle,
                handrail_height_above_tread  # Add Z-lift
            )

            self._create_upper_helix(
                autocad_interface,
                handrail_radius,
                mid_landing_elevation,
                overall_height,
                mid_landing_position,
                tread_angle,
                total_rotation,
                handrail_height_above_tread  # Add Z-lift
            )

            self._create_connecting_arc(
                autocad_interface,
                handrail_radius,
                mid_landing_elevation,
                mid_landing_position,
                tread_angle,
                total_rotation,
                handrail_height_above_tread  # Add Z-lift
            )

            self.is_generated = True
            self.logger.info(f"[OK] Mid-landing handrail generated successfully (2 helixes, 1 arc, radius: {handrail_radius:.2f}\", Z-lift: {handrail_height_above_tread:.2f}\")")

            return True

        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            self.logger.error(f"{self.name}: {self.last_error}")
            self.logger.exception("Detailed error:")
            raise

    def _create_connecting_arc(
        self,
        autocad_interface,
        handrail_radius: float,
        mid_landing_elevation: float,
        mid_landing_position: int,
        tread_angle: float,
        total_rotation: float,
        handrail_height_above_tread: float
    ) -> None:
        """Create the connecting arc between the lower and upper helixes."""
        self.logger.info("Creating connecting arc...")

        # Arc Center with Z-lift
        arc_center = (0.0, 0.0, mid_landing_elevation + handrail_height_above_tread)

        # Calculate lower helix end angle (absolute)
        lower_helix_pob_angle = 0.0 - tread_angle
        rotation_to_midlanding = (mid_landing_position - 1) * tread_angle
        lower_helix_total_rotation = rotation_to_midlanding + tread_angle
        arc_start_angle_degrees = lower_helix_pob_angle + lower_helix_total_rotation

        # Calculate upper helix start angle (absolute)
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

        # For counter-clockwise stair, angles increase.
        # If end angle is less than start angle, it means it wrapped around 0/360.
        # Add 2*pi to end angle to make it greater.
        if arc_end_angle_radians < arc_start_angle_radians:
            arc_end_angle_radians += 2 * math.pi
        self.logger.debug("Adjusted arc angles for counter-clockwise stair.")

        self.logger.debug(f"Connecting arc - center: {arc_center}, radius: {handrail_radius:.3f}\", "
                          f"start_angle: {math.degrees(arc_start_angle_radians):.3f}°, "
                          f"end_angle: {math.degrees(arc_end_angle_radians):.3f}°")

        try:
            self.connecting_arc_entity = autocad_interface.create_arc(
                center=arc_center,
                radius=handrail_radius,
                start_angle=arc_start_angle_radians,
                end_angle=arc_end_angle_radians
            )
            if self.connecting_arc_entity is None:
                raise ValueError("Failed to create connecting arc")
            self.logger.info("Connecting arc created successfully.")
        except Exception as e:
            self.logger.error(f"Failed to create connecting arc: {str(e)}")
            raise

    def _create_lower_helix(
        self,
        autocad_interface,
        handrail_radius: float,
        mid_landing_elevation: float,
        mid_landing_position: int,
        tread_angle: float,
        handrail_height_above_tread: float
    ) -> None:
        """Create lower helix segment from floor to mid-landing using proven SendCommand pattern."""
        self.logger.info("Creating lower helix segment...")

        # Lower helix PoB: Same as standard handrail - one tread BEFORE first tread (at 0°)
        pob_angle = 0.0 - tread_angle

        # Calculate PoB point coordinates (polar to Cartesian)
        pob_angle_radians = math.radians(pob_angle)
        pob_x = handrail_radius * math.cos(pob_angle_radians)
        pob_y = handrail_radius * math.sin(pob_angle_radians)
        pob_z = handrail_height_above_tread  # Apply Z-lift

        # Lower helix height: From floor to mid-landing
        helix_height = mid_landing_elevation

        # Lower helix rotation: From first tread (0°) to mid-landing
        # Mid-landing is at position N, which means N-1 treads before it
        rotation_to_midlanding = (mid_landing_position - 1) * tread_angle

        # CRITICAL: Add one tread angle (proven formula from standard handrail)
        helix_total_rotation = rotation_to_midlanding + tread_angle
        turns = helix_total_rotation / 360.0

        self.logger.debug(f"Lower helix - height: {helix_height:.3f}\", turns: {turns:.4f}, PoB: {pob_angle:.3f}°")
        self.logger.debug(f"Lower helix - rotation: {rotation_to_midlanding:.3f}° + {tread_angle:.3f}° = {helix_total_rotation:.3f}°")

        # Check if mock or real mode
        is_mock = hasattr(autocad_interface, 'entities')

        if is_mock:
            # Mock mode: Use create_helix with rotation and Z-lift
            center = (0.0, 0.0, handrail_height_above_tread)  # Apply Z-lift to center
            helix = autocad_interface.create_helix(
                center=center,
                base_radius=handrail_radius,
                top_radius=handrail_radius,
                height=helix_height,
                turns=turns
            )
            if helix is None:
                raise ValueError("Failed to create lower helix in mock mode")

            # Apply rotation in mock mode
            if hasattr(helix, '__setitem__'):
                helix['rotation'] = pob_angle
                self.logger.debug(f"Mock mode: Set helix rotation to {pob_angle:.3f}°")

            self.lower_helix_entity = helix
            self.logger.debug("Lower helix created successfully in mock mode")

        else:
            # Real mode: Use proven SendCommand HELIX pattern with Z-lift
            self.logger.info("Using SendCommand HELIX approach for lower helix...")

            try:
                # Send HELIX command with PoB point and Z-lift
                center_str = f"0,0,{handrail_height_above_tread:.6f}"  # Apply Z-lift to center
                pob_point_str = f"{pob_x:.6f},{pob_y:.6f},{pob_z:.6f}"
                height_str = f"{helix_height:.6f}"

                autocad_interface.send_command(
                    f"_HELIX {center_str} {pob_point_str}  {height_str} "
                )

                self.logger.debug(f"Sent HELIX command: center={center_str}, PoB point={pob_point_str}, height={height_str}")

                # Retrieve helix using proven property access pattern
                model_space = autocad_interface.model_space
                if model_space is not None:
                    helix = model_space.Item(model_space.Count - 1)
                    helix.Turns = turns  # Set turns property
                    self.logger.debug(f"Set helix Turns property to {turns:.4f}")

                    self.lower_helix_entity = helix
                    self.logger.info("Lower helix created successfully using SendCommand approach")
                else:
                    raise ValueError("Cannot access model space to retrieve lower helix entity")

            except Exception as e:
                self.logger.error(f"SendCommand HELIX approach failed for lower helix: {str(e)}")
                raise

    def _create_upper_helix(
        self,
        autocad_interface,
        handrail_radius: float,
        mid_landing_elevation: float,
        overall_height: float,
        mid_landing_position: int,
        tread_angle: float,
        total_rotation: float,
        handrail_height_above_tread: float
    ) -> None:
        """Create upper helix segment from mid-landing to top using proven SendCommand pattern."""
        self.logger.info("Creating upper helix segment...")

        # Calculate rotation before mid-landing (including landing span)
        rotation_before_landing = (mid_landing_position - 1) * tread_angle
        landing_span = 90.0  # Fixed 90° for landing transition

        # First tread above landing angle
        first_tread_above_angle = rotation_before_landing + landing_span

        # Upper helix PoB: One tread BEFORE first tread above landing
        upper_pob_angle = first_tread_above_angle - tread_angle

        # Calculate PoB point coordinates (polar to Cartesian)
        pob_angle_radians = math.radians(upper_pob_angle)
        pob_x = handrail_radius * math.cos(pob_angle_radians)
        pob_y = handrail_radius * math.sin(pob_angle_radians)
        pob_z = mid_landing_elevation + handrail_height_above_tread  # Apply Z-lift

        # Upper helix height: From mid-landing to top - SIMPLE subtraction!
        helix_height = overall_height - mid_landing_elevation

        # Upper helix rotation: From first tread above landing to top
        rotation_after_landing = total_rotation - (rotation_before_landing + landing_span)

        # CRITICAL: Add one tread angle (proven formula from standard handrail)
        helix_total_rotation = rotation_after_landing + tread_angle
        turns = helix_total_rotation / 360.0

        self.logger.debug(f"Upper helix - height: {helix_height:.3f}\", turns: {turns:.4f}, PoB: {upper_pob_angle:.3f}°")
        self.logger.debug(f"Upper helix - rotation: {rotation_after_landing:.3f}° + {tread_angle:.3f}° = {helix_total_rotation:.3f}°")
        self.logger.debug(f"Upper helix - center Z: {mid_landing_elevation + handrail_height_above_tread:.3f}\" (at mid-landing elevation + Z-lift)")

        # Check if mock or real mode
        is_mock = hasattr(autocad_interface, 'entities')

        if is_mock:
            # Mock mode: Use create_helix with rotation and Z-lift
            center = (0.0, 0.0, mid_landing_elevation + handrail_height_above_tread)  # Apply Z-lift to center
            helix = autocad_interface.create_helix(
                center=center,
                base_radius=handrail_radius,
                top_radius=handrail_radius,
                height=helix_height,
                turns=turns
            )
            if helix is None:
                raise ValueError("Failed to create upper helix in mock mode")

            # Apply rotation in mock mode
            if hasattr(helix, '__setitem__'):
                helix['rotation'] = upper_pob_angle
                self.logger.debug(f"Mock mode: Set helix rotation to {upper_pob_angle:.3f}°")

            self.upper_helix_entity = helix
            self.logger.debug("Upper helix created successfully in mock mode")

        else:
            # Real mode: Use proven SendCommand HELIX pattern with Z-lift
            self.logger.info("Using SendCommand HELIX approach for upper helix...")

            try:
                # Send HELIX command with PoB point and ELEVATED CENTER with Z-lift
                center_str = f"0,0,{mid_landing_elevation + handrail_height_above_tread:.6f}"  # Apply Z-lift to center
                pob_point_str = f"{pob_x:.6f},{pob_y:.6f},{pob_z:.6f}"
                height_str = f"{helix_height:.6f}"

                autocad_interface.send_command(
                    f"_HELIX {center_str} {pob_point_str}  {height_str} "
                )

                self.logger.debug(f"Sent HELIX command: center={center_str}, PoB point={pob_point_str}, height={height_str}")

                # Retrieve helix using proven property access pattern
                model_space = autocad_interface.model_space
                if model_space is not None:
                    helix = model_space.Item(model_space.Count - 1)
                    helix.Turns = turns  # Set turns property
                    self.logger.debug(f"Set helix Turns property to {turns:.4f}")

                    self.upper_helix_entity = helix
                    self.logger.info("Upper helix created successfully using SendCommand approach")
                else:
                    raise ValueError("Cannot access model space to retrieve upper helix entity")

            except Exception as e:
                self.logger.error(f"SendCommand HELIX approach failed for upper helix: {str(e)}")
                raise

    def cleanup(self, autocad_interface) -> None:
        """
        Clean up created entities if generation fails.

        Args:
            autocad_interface: AutoCAD interface (real or mock)
        """
        try:
            entities_to_cleanup = [
                ("lower helix", self.lower_helix_entity),
                ("upper helix", self.upper_helix_entity),
                ("connecting arc", self.connecting_arc_entity)
            ]

            # Check if we're in mock or real mode
            is_mock = hasattr(autocad_interface, 'entities')

            for name, entity in entities_to_cleanup:
                if entity is not None:
                    if is_mock:
                        # Mock mode: remove from entities list
                        if hasattr(autocad_interface, 'entities') and entity in autocad_interface.entities:
                            autocad_interface.entities.remove(entity)
                            self.logger.debug(f"Cleaned up {name} (mock mode)")
                    else:
                        # Real AutoCAD mode: delete entity
                        if hasattr(entity, 'Delete'):
                            entity.Delete()
                            self.logger.debug(f"Cleaned up {name} (real mode)")

            # Clear references
            self.lower_helix_entity = None
            self.upper_helix_entity = None

        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")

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
            "basic_parameters.mid_landing_enabled",
            "basic_parameters.mid_landing_position",
            "handrail_configuration.enabled",
            "tread_angle",  # From orchestrator
            "riser_height"  # From orchestrator
        ]