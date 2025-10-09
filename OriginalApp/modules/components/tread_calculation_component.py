"""
Tread Calculation Component - Pure geometry calculations and parameter validation.
Extracted from TreadModule to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from core.base_component import BaseStairComponent


@dataclass
class TreadGeometryData:
    """Data transfer object for tread geometry calculations."""
    num_treads: int
    riser_height: float
    tread_angle: float
    mid_landing_index: int
    inner_radius: float
    outer_radius: float
    total_rotation: float
    is_clockwise: bool
    overall_height: float


class TreadCalculationComponent(BaseStairComponent):
    """
    Handles pure geometry calculations for spiral stair treads.
    
    Responsibilities:
    - Calculate number of treads based on height
    - Validate configuration parameters
    - Calculate angles and positioning
    - Handle mid-landing calculations
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize tread calculation component."""
        super().__init__("TreadCalculation")

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "center_pole_diameter",
            "overall_height",
            "outside_diameter",
            "total_rotation",
            "is_clockwise",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for tread calculations.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        basic_params = config.get("basic_parameters", {})

        # Required parameters
        center_pole_dia = basic_params.get("center_pole_diameter", 0)
        overall_height = basic_params.get("overall_height", 0)
        outside_dia = basic_params.get("outside_diameter", 0)
        total_rotation = basic_params.get("total_rotation", 0)

        if center_pole_dia <= 0:
            raise ValueError("Center pole diameter must be > 0")
        if overall_height <= 0:
            raise ValueError("Overall height must be > 0")
        if outside_dia <= center_pole_dia:
            raise ValueError("Outside diameter must be > center pole diameter")
        if total_rotation <= 0:
            raise ValueError("Total rotation must be > 0")

        # Calculate derived parameters for validation
        num_treads = self._calculate_num_treads(overall_height)
        if num_treads < 1:
            raise ValueError("Invalid number of treads calculated")

        return True

    def calculate_geometry(self, config: Dict[str, Any]) -> TreadGeometryData:
        """
        Calculate complete tread geometry parameters.

        Args:
            config: Configuration dictionary

        Returns:
            TreadGeometryData with all calculated parameters

        Raises:
            ValueError: If calculation fails
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            basic_params = config.get("basic_parameters", {})

            # Extract basic parameters
            center_pole_dia = basic_params.get("center_pole_diameter")
            overall_height = basic_params.get("overall_height")
            outside_dia = basic_params.get("outside_diameter")
            total_rotation = basic_params.get("total_rotation")
            is_clockwise = basic_params.get("is_clockwise", True)

            # Calculate derived parameters
            num_treads = self._calculate_num_treads(overall_height)
            riser_height = overall_height / num_treads

            # Mid-landing calculation
            mid_landing_index = self._calculate_mid_landing_index(
                basic_params, num_treads, overall_height
            )

            # Calculate tread angle based on mid-landing presence
            if mid_landing_index >= 0:
                # With mid-landing: subtract 90° for landing, distribute remaining rotation
                tread_angle = (total_rotation - 90) / (num_treads - 2)
            else:
                # No mid-landing: distribute full rotation among treads
                tread_angle = total_rotation / (num_treads - 1)

            # Calculate radii
            inner_radius = center_pole_dia / 2
            outer_radius = outside_dia / 2

            # Mark as generated after successful calculation
            self.is_generated = True

            return TreadGeometryData(
                num_treads=num_treads,
                riser_height=riser_height,
                tread_angle=tread_angle,
                mid_landing_index=mid_landing_index,
                inner_radius=inner_radius,
                outer_radius=outer_radius,
                total_rotation=total_rotation,
                is_clockwise=is_clockwise,
                overall_height=overall_height
            )

        except Exception as e:
            self.last_error = f"Tread geometry calculation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            raise ValueError(f"Failed to calculate tread geometry: {str(e)}")

    def calculate_tread_angles(
        self, 
        geometry_data: TreadGeometryData, 
        start_index: int = 0
    ) -> List[Tuple[float, float, float]]:
        """
        Calculate start angle, end angle, and height for each tread.

        Args:
            geometry_data: Pre-calculated geometry data
            start_index: Starting tread index (for recalculation scenarios)

        Returns:
            List of tuples (start_angle_rad, end_angle_rad, tread_height)
        """
        try:
            tread_angles = []
            direction = 1 if geometry_data.is_clockwise else -1
            signed_tread_angle = direction * geometry_data.tread_angle

            current_angle = 0.0 if start_index == 0 else self._calculate_cumulative_angle(
                geometry_data, start_index
            )

            for i in range(start_index, geometry_data.num_treads):
                # Skip the last tread - it becomes the top landing
                if i == geometry_data.num_treads - 1:
                    break

                # Calculate tread height (subtract 0.25" for tread thickness, then add 0.25" to raise treads)
                tread_height = geometry_data.riser_height * (i + 1) - 0.25 + 0.25
                if tread_height + 0.25 > geometry_data.overall_height:
                    tread_height = geometry_data.overall_height - 0.25

                # Calculate end angle for this tread
                if i == geometry_data.mid_landing_index:
                    # Mid-landing tread: 90-degree sector
                    end_angle = current_angle + direction * math.radians(90)
                else:
                    # Normal tread: calculated angle
                    end_angle = current_angle + math.radians(signed_tread_angle)

                tread_angles.append((current_angle, end_angle, tread_height))
                current_angle = end_angle

            return tread_angles

        except Exception as e:
            self.last_error = f"Tread angles calculation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            raise ValueError(f"Failed to calculate tread angles: {str(e)}")

    def _calculate_num_treads(self, overall_height: float) -> int:
        """
        Calculate number of treads based on overall height.
        Uses VBA logic: Ceiling(height / 9.5)

        Args:
            overall_height: Total stair height in inches

        Returns:
            Number of treads required
        """
        return math.ceil(overall_height / 9.5)

    def _calculate_mid_landing_index(
        self, 
        basic_params: Dict[str, Any], 
        num_treads: int, 
        overall_height: float
    ) -> int:
        """
        Calculate mid-landing index based on configuration and IBC requirements.

        Args:
            basic_params: Basic configuration parameters
            num_treads: Total number of treads
            overall_height: Total stair height

        Returns:
            Mid-landing index or -1 if no mid-landing
        """
        mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
        mid_landing_tread_index = basic_params.get("mid_landing_tread_index", -1)

        if mid_landing_enabled and mid_landing_tread_index >= 0:
            # Validate mid-landing index is within bounds
            if 0 <= mid_landing_tread_index < num_treads:
                print(f"Mid-landing enabled at tread #{mid_landing_tread_index + 1} (user-specified)")
                return mid_landing_tread_index
            else:
                print(f"WARNING: Mid-landing index {mid_landing_tread_index} out of range (0-{num_treads-1})")
                print("Proceeding without mid-landing")
                return -1
        elif overall_height > 151 and not mid_landing_enabled:
            # Height > 151" but user hasn't enabled mid-landing - warn about code compliance
            print(f"NOTICE: Overall height ({overall_height:.1f}) exceeds 151 inches.")
            print("A mid-landing is required per IRC R311.7.3 for code compliance.")
            print("Enable mid-landing in basic parameters for compliant design.")

        return -1

    def _calculate_cumulative_angle(self, geometry_data: TreadGeometryData, index: int) -> float:
        """
        Calculate cumulative angle up to the specified index.

        Args:
            geometry_data: Pre-calculated geometry data
            index: Tread index

        Returns:
            Cumulative angle in radians
        """
        direction = 1 if geometry_data.is_clockwise else -1
        signed_tread_angle = direction * geometry_data.tread_angle
        cumulative_angle = 0.0

        for i in range(index):
            if i == geometry_data.mid_landing_index:
                cumulative_angle += direction * math.radians(90)
            else:
                cumulative_angle += math.radians(signed_tread_angle)

        return cumulative_angle

    def recalculate_angles_after_modification(
        self, 
        geometry_data: TreadGeometryData, 
        modified_index: int, 
        new_num_treads: int
    ) -> TreadGeometryData:
        """
        Recalculate geometry data after tread modification (add/remove).

        Args:
            geometry_data: Original geometry data
            modified_index: Index where modification occurred
            new_num_treads: New total number of treads

        Returns:
            Updated TreadGeometryData
        """
        try:
            # Update mid-landing index if affected by modification
            new_mid_landing_index = geometry_data.mid_landing_index
            if modified_index <= geometry_data.mid_landing_index:
                if new_num_treads < geometry_data.num_treads:
                    # Tread removed
                    if modified_index == geometry_data.mid_landing_index:
                        new_mid_landing_index = -1  # Mid-landing removed
                    elif modified_index < geometry_data.mid_landing_index:
                        new_mid_landing_index -= 1  # Shift index down
                else:
                    # Tread added
                    new_mid_landing_index += 1  # Shift index up

            # Recalculate tread angle distribution
            if new_mid_landing_index >= 0:
                new_tread_angle = (geometry_data.total_rotation - 90) / (new_num_treads - 2)
            else:
                new_tread_angle = geometry_data.total_rotation / (new_num_treads - 1)

            return TreadGeometryData(
                num_treads=new_num_treads,
                riser_height=geometry_data.riser_height,  # Keep same riser height
                tread_angle=new_tread_angle,
                mid_landing_index=new_mid_landing_index,
                inner_radius=geometry_data.inner_radius,
                outer_radius=geometry_data.outer_radius,
                total_rotation=geometry_data.total_rotation,
                is_clockwise=geometry_data.is_clockwise,
                overall_height=geometry_data.overall_height
            )

        except Exception as e:
            self.last_error = f"Angle recalculation after modification failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            raise ValueError(f"Failed to recalculate angles after modification: {str(e)}")

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - delegates to calculation methods.
        
        Args:
            autocad_interface: Not used by this component
            config: Configuration dictionary
            
        Returns:
            bool: True if calculations successful
        """
        try:
            self.validate_parameters(config)
            geometry_data = self.calculate_geometry(config)
            self.is_generated = True
            return True
        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False

    def cleanup(self, autocad_interface) -> None:
        """
        Clean up component state.
        
        Args:
            autocad_interface: Not used by this component
        """
        try:
            print("TreadCalculation: Cleaning up calculation state")
            # No AutoCAD entities to clean up - pure calculations only
            self.is_generated = False
        except Exception as e:
            self.last_error = f"Cleanup failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        status.update({
            "component_type": "calculation",
            "has_autocad_entities": False,
            "supports_mock_mode": True,
        })
        return status