"""
Standard Handrail Module - Single continuous helix for standard spiral stairs.

Generates a single helical handrail for stairs without mid-landing.
Enabled when handrail checkbox is ON and mid-landing checkbox is OFF.

IMPLEMENTATION NOTE (Sept 30, 2025):
Uses SendCommand("_HELIX") approach in real AutoCAD mode because:
- AddHelix COM method only accepts numeric radius (no starting angle parameter)
- Interactive HELIX command accepts POINT which defines BOTH radius AND starting angle
- This replicates the 100% reliable manual method for correct PoB positioning
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent


class StandardHandrailModule(BaseStairComponent):
    """
    Standard handrail component that creates a single continuous helix.

    Per specification:
    - Single helix from floor to top
    - Radius: (outside_diameter / 2.0) - 0.75 inches
    - Starts one tread_angle clockwise from first tread (at 0°)
    - Height: overall_height
    - Turns: total_rotation / 360.0
    """

    def __init__(self):
        """Initialize standard handrail module."""
        super().__init__("StandardHandrail")
        self.helix_entity = None

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate standard handrail parameters.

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

            # Validate handrail configuration
            if not handrail_config.get("enabled", False):
                raise ValueError("handrail_configuration.enabled must be True")

            # Validate that mid-landing is NOT enabled
            mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
            if mid_landing_enabled:
                raise ValueError("Standard handrail should not be used with mid-landing enabled")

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
        Generate standard handrail geometry as a single helix.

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

            self.logger.info("Generating standard handrail (single helix)...")

            # Extract configuration
            basic_params = config.get("basic_parameters", {})
            handrail_config = config.get("handrail_configuration", {})

            outside_diameter = basic_params["outside_diameter"]
            overall_height = basic_params["overall_height"]
            total_rotation = basic_params["total_rotation"]
            
            # Get handrail height above tread for Z-lift (from UI)
            handrail_height_above_tread = handrail_config.get("height_above_tread", 36.0)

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

            # Calculate handrail parameters per specification
            handrail_radius = (outside_diameter / 2.0) - 0.75
            self.logger.debug(f"Handrail radius: {handrail_radius:.3f}\" (outside_diameter {outside_diameter}\" - 0.75\")")

            # PoB angle: one tread_angle clockwise from first tread (at 0°)
            pob_angle = 0.0 - tread_angle
            self.logger.debug(f"PoB angle: {pob_angle:.3f}° (0° - {tread_angle:.3f}°)")

            # Helix height: from floor to top
            helix_height = overall_height
            self.logger.debug(f"Helix height: {helix_height:.3f}\"")

            # Number of turns
            # CRITICAL: Helix must extend one tread_angle beyond total_rotation
            # This allows the helix to properly complete and meet the last tread
            helix_total_rotation = total_rotation + tread_angle
            turns = helix_total_rotation / 360.0
            self.logger.debug(f"Number of turns: {turns:.4f} (({total_rotation}° + {tread_angle:.3f}°) / 360°)")
            self.logger.debug(f"Helix total rotation: {helix_total_rotation:.3f}° (stair rotation + one tread)")

            # Set active layer
            autocad_interface.set_active_layer("HANDRAILS")

            # Calculate PoB point coordinates with Z-lift
            # PoB angle is negative (clockwise), calculate the point at this angle
            pob_angle_radians = math.radians(pob_angle)
            pob_x = handrail_radius * math.cos(pob_angle_radians)
            pob_y = handrail_radius * math.sin(pob_angle_radians)
            pob_z = handrail_height_above_tread  # Apply Z-lift from user input

            self.logger.debug(f"PoB point: ({pob_x:.4f}, {pob_y:.4f}, {pob_z:.4f})")
            self.logger.debug(f"This point defines both radius ({handrail_radius:.4f}\") and starting angle ({pob_angle:.3f}°)")
            self.logger.debug(f"Applied Z-lift: {handrail_height_above_tread:.3f}\" from user input")

            # Check if we're in mock or real mode
            is_mock = hasattr(autocad_interface, 'entities')

            if is_mock:
                # Mock mode: create helix using existing create_helix method with rotation
                center = (0.0, 0.0, handrail_height_above_tread)  # Apply Z-lift to center
                helix = autocad_interface.create_helix(
                    center=center,
                    base_radius=handrail_radius,
                    top_radius=handrail_radius,
                    height=helix_height,
                    turns=turns
                )
                if helix is None:
                    raise ValueError("Failed to create helix in mock mode")

                # Apply rotation in mock mode
                if hasattr(helix, '__setitem__'):
                    helix['rotation'] = pob_angle
                    self.logger.debug(f"Mock mode: Set helix rotation to {pob_angle:.3f}°")

                self.helix_entity = helix
                self.logger.debug("Helix created successfully in mock mode")
            else:
                # Real AutoCAD mode: use SendCommand with HELIX interactive command
                # This approach replicates the 100% reliable manual method:
                # - Clicking a POINT for base radius defines BOTH radius AND starting angle
                self.logger.info("Using SendCommand HELIX approach for correct PoB positioning...")

                try:
                    # Issue HELIX command with PoB point defining radius + angle
                    center_str = f"0,0,{handrail_height_above_tread:.6f}"  # Apply Z-lift to center
                    pob_point_str = f"{pob_x:.6f},{pob_y:.6f},{pob_z:.6f}"
                    height_str = f"{helix_height:.6f}"

                    # Send HELIX command sequence
                    autocad_interface.send_command(f"_HELIX {center_str} {pob_point_str}  {height_str} ")

                    self.logger.debug(f"Sent HELIX command: center={center_str}, PoB point={pob_point_str}, height={height_str}")

                    # Get the most recently created object (the helix)
                    # Access through interface's model_space property
                    model_space = autocad_interface.model_space
                    if model_space is not None:
                        # Get last entity added (the helix we just created)
                        if model_space.Count > 0:
                            helix = model_space.Item(model_space.Count - 1)

                            # Set the Turns property to match user's rotation
                            helix.Turns = turns
                            self.logger.debug(f"Set helix Turns property to {turns:.3f}")

                            self.helix_entity = helix
                            self.logger.info("Helix created successfully using SendCommand approach")
                        else:
                            raise ValueError("No entities in model space after HELIX command")
                    else:
                        raise ValueError("Cannot access model space to retrieve helix entity")

                except Exception as e:
                    self.logger.error(f"SendCommand HELIX approach failed: {str(e)}")
                    raise

            # Apply Z-lift by moving the helix up if needed
            if handrail_height_above_tread > 0:
                self._apply_z_lift(autocad_interface, handrail_height_above_tread)

            self.is_generated = True
            self.logger.info(f"[OK] Standard handrail generated successfully (radius: {handrail_radius:.2f}\", height: {helix_height:.2f}\", turns: {turns:.2f}, Z-lift: {handrail_height_above_tread:.2f}\")")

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
            if self.helix_entity is not None:
                # Check if we're in mock or real mode
                is_mock = hasattr(autocad_interface, 'entities')

                if is_mock:
                    # Mock mode: remove from entities list
                    if hasattr(autocad_interface, 'entities') and self.helix_entity in autocad_interface.entities:
                        autocad_interface.entities.remove(self.helix_entity)
                        self.logger.debug("Cleaned up helix entity (mock mode)")
                else:
                    # Real AutoCAD mode: delete entity
                    if hasattr(self.helix_entity, 'Delete'):
                        self.helix_entity.Delete()
                        self.logger.debug("Cleaned up helix entity (real mode)")

                self.helix_entity = None

        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")

    def _apply_z_lift(self, autocad_interface, z_lift: float) -> None:
        """Apply Z-lift by moving the helix entity up by the specified amount."""
        if self.helix_entity is None:
            return
            
        try:
            # Check if we're in mock or real mode
            is_mock = hasattr(autocad_interface, 'entities')
            
            if is_mock:
                # Mock mode: update Z coordinate directly
                if hasattr(self.helix_entity, '__setitem__'):
                    self.helix_entity['center_z'] = z_lift
                    self.logger.debug(f"Mock mode: Applied Z-lift of {z_lift:.3f}\"")
            else:
                # Real AutoCAD mode: use Move method
                # Move from (0,0,0) to (0,0,z_lift)
                from_point = (0.0, 0.0, 0.0)
                to_point = (0.0, 0.0, z_lift)
                
                if hasattr(self.helix_entity, 'Move'):
                    self.helix_entity.Move(from_point, to_point)
                    self.logger.debug(f"Real mode: Applied Z-lift of {z_lift:.3f}\" using Move method")
                else:
                    self.logger.warning("Helix entity does not have Move method")
                    
        except Exception as e:
            self.logger.error(f"Failed to apply Z-lift: {str(e)}")
            # Don't raise - Z-lift failure shouldn't break the whole generation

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
            "handrail_configuration.enabled"
        ]
