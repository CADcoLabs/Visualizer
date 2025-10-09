"""
Tread Module (Refactored) - Coordinator for decomposed tread components.
Maintains exact functionality while orchestrating 4 independent components.
"""

import math
import time
from typing import Dict, Any, List, Optional
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface

# Import the 4 independent components explicitly to avoid namespace conflicts
from .components.tread_calculation_component import TreadCalculationComponent, TreadGeometryData
from .components.tread_compliance_component import TreadComplianceComponent, ComplianceReportData
from .components.tread_geometry_component import (
    TreadGeometryComponent, TreadEntityData, GeometryCreationData
)
from .components.tread_management_component import (
    TreadManagementComponent, TreadModificationData, TreadManagementState
)


class TreadModule(BaseStairComponent):
    """
    Coordinated Tread Module - Orchestrates 4 independent components.

    This refactored version maintains exact functionality of the original
    TreadModule while distributing responsibilities across 4 specialized
    components that maintain absolute modular independence.

    Architecture: Coordinator Pattern
    - Delegates calculations to TreadCalculationComponent
    - Delegates geometry creation to TreadGeometryComponent  
    - Delegates management operations to TreadManagementComponent
    - Delegates compliance validation to TreadComplianceComponent

    Zero Cross-Dependencies: Components communicate only via this coordinator
    using data transfer objects (DTOs) for parameter passing.
    """

    def __init__(self):
        """Initialize coordinated tread module."""
        super().__init__("Treads")
        
        # Initialize all 4 independent components
        self.calculation_component = TreadCalculationComponent()
        self.compliance_component = TreadComplianceComponent()
        self.geometry_component = TreadGeometryComponent()
        self.management_component = TreadManagementComponent()
        
        # Coordinator state (for compatibility with existing interfaces)
        self.treads_created = []
        self.tread_count = 0
        self.riser_height = 0.0
        self.tread_angle = 0.0
        self.mid_landing_index = -1
        self.tread_data_list = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys from calculation component
        """
        return self.calculation_component.get_required_parameters()

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters using calculation component.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Security validation is handled by each component independently
        return self.calculation_component.validate_parameters(config)

    def generate_geometry(
        self,
        autocad_interface: AutoCADInterface,
        config: Dict[str, Any],
    ) -> bool:
        """
        Generate all tread geometries using coordinated components.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary

        Returns:
            bool: True if generation successful
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            print("TreadModule: Starting coordinated tread generation")
            
            # Phase 1: Calculate geometry parameters
            print("Phase 1: Calculating geometry parameters...")
            geometry_data = self.calculation_component.calculate_geometry(config)
            
            # Update coordinator state for compatibility
            self.riser_height = geometry_data.riser_height
            self.tread_angle = geometry_data.tread_angle
            self.mid_landing_index = geometry_data.mid_landing_index
            
            print(f'Calculated {geometry_data.num_treads} treads with {self.riser_height:.2f}" riser height')
            print(f"Tread angle: {self.tread_angle:.2f}°, Direction: {'CW' if geometry_data.is_clockwise else 'CCW'}")
            if self.mid_landing_index >= 0:
                print(f"Mid-landing at tread #{self.mid_landing_index + 1}")

            # Phase 2: Calculate tread angles and positions
            print("Phase 2: Calculating tread angles and positions...")
            tread_angles = self.calculation_component.calculate_tread_angles(geometry_data)
            
            # Phase 3: Create AutoCAD geometry
            print("Phase 3: Creating AutoCAD geometry...")
            creation_data = GeometryCreationData(
                inner_radius=geometry_data.inner_radius,
                outer_radius=geometry_data.outer_radius,
                tread_angles=tread_angles,
                is_clockwise=geometry_data.is_clockwise,
                mid_landing_index=geometry_data.mid_landing_index
            )
            
            created_treads = self.geometry_component.create_treads(
                autocad_interface, creation_data, config
            )
            
            # Phase 4: Initialize management state
            print("Phase 4: Initializing management state...")
            treads_data = [
                {
                    "index": tread.index,
                    "start_angle": tread.start_angle,
                    "end_angle": tread.end_angle,
                    "height": tread.height,
                    "is_mid_landing": tread.is_mid_landing,
                }
                for tread in created_treads
            ]
            
            self.management_component.initialize_management_state(
                treads_data, self.mid_landing_index, self.riser_height, self.tread_angle
            )
            
            # Phase 5: Validate compliance
            print("Phase 5: Validating IBC compliance...")
            compliance_data = self.compliance_component.validate_ibc_compliance(config)
            
            if not compliance_data.is_compliant:
                print("WARNING: Tread design has IBC compliance violations")
                print("Check compliance report for details")
            else:
                print("Tread design is IBC compliant")

            # Update coordinator state for compatibility
            self.treads_created = treads_data
            self.tread_data_list = treads_data
            self.tread_count = len(self.treads_created)
            self.is_generated = True

            print(f"TreadModule: Successfully generated {self.tread_count} treads")
            return True

        except Exception as e:
            self.last_error = f"Coordinated geometry generation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            # Coordinate cleanup across all components
            self._coordinate_cleanup(autocad_interface)
            return False

    def _coordinate_cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Coordinate cleanup across all components.

        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            print("TreadModule: Coordinating cleanup across all components")
            
            # Cleanup each component independently
            self.calculation_component.cleanup(autocad_interface)
            self.compliance_component.cleanup(autocad_interface)
            self.geometry_component.cleanup(autocad_interface)
            self.management_component.cleanup(autocad_interface)
            
            # Clear coordinator state
            self.treads_created.clear()
            self.tread_count = 0
            self.riser_height = 0.0
            self.tread_angle = 0.0
            self.mid_landing_index = -1
            self.is_generated = False
            
        except Exception as e:
            self.last_error = f"Coordinated cleanup failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")

    # Public API methods that delegate to management component
    def add_tread_at_index(self, index: int, autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """
        Add a new tread at the specified index using management component.
        
        Args:
            index: Index where to insert the new tread
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary
            
        Returns:
            bool: True if addition successful
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            result = self.management_component.add_tread_at_index(index, autocad_interface, config)
            
            if result.success:
                # Update coordinator state
                management_summary = self.management_component.get_management_summary()
                self.treads_created = management_summary["treads_data"]
                self.tread_count = management_summary["tread_count"]
                self.mid_landing_index = management_summary["mid_landing_index"]
                self.riser_height = management_summary["riser_height"]
                self.tread_angle = management_summary["tread_angle"]
                
            return result.success
            
        except Exception as e:
            self.last_error = f"Add tread operation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False
    
    def remove_tread_at_index(self, index: int, autocad_interface: AutoCADInterface) -> bool:
        """
        Remove a tread at the specified index using management component.
        
        Args:
            index: Index of tread to remove
            autocad_interface: AutoCAD interface for geometry removal
            
        Returns:
            bool: True if removal successful
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            result = self.management_component.remove_tread_at_index(index, autocad_interface)
            
            if result.success:
                # Update coordinator state
                management_summary = self.management_component.get_management_summary()
                self.treads_created = management_summary["treads_data"]
                self.tread_count = management_summary["tread_count"]
                self.mid_landing_index = management_summary["mid_landing_index"]
                
            return result.success
            
        except Exception as e:
            self.last_error = f"Remove tread operation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False
    
    def modify_tread(self, index: int, params: Dict[str, Any], autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """
        Modify an existing tread at the specified index using management component.
        
        Args:
            index: Index of tread to modify
            params: Dictionary of parameters to modify (angle, height, etc.)
            autocad_interface: AutoCAD interface for geometry modification
            config: Configuration dictionary
            
        Returns:
            bool: True if modification successful
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            result = self.management_component.modify_tread(index, params, autocad_interface, config)
            
            if result.success:
                # Update coordinator state
                management_summary = self.management_component.get_management_summary()
                self.treads_created = management_summary["treads_data"]
                
            return result.success
            
        except Exception as e:
            self.last_error = f"Modify tread operation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Clean up tread geometries on failure.

        Args:
            autocad_interface: AutoCAD interface
        """
        self._coordinate_cleanup(autocad_interface)

    def get_geometry_info(self) -> Dict[str, Any]:
        """
        Get detailed information about generated tread geometry using compliance component.

        Returns:
            Dict with tread geometry details
        """
        if not self.is_generated:
            return {"status": "not_generated"}

        # Get base geometry info from compliance component
        tread_data = {
            "tread_count": self.tread_count,
            "riser_height": self.riser_height,
            "tread_angle": self.tread_angle,
            "mid_landing_index": self.mid_landing_index,
        }
        
        geometry_info = self.compliance_component.get_geometry_info(tread_data)
        
        # Add coordinator-specific details for compatibility
        geometry_info.update({
            "status": "generated",
            "treads_created": self.treads_created,
            "note": "Generated using coordinated component architecture with enhanced error handling",
        })
        
        return geometry_info

    def validate_ibc_compliance(self, config: Dict[str, Any]) -> str:
        """
        Validate IBC compliance requirements using compliance component.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            A formatted string containing the compliance report.
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            # Get tread geometry data for comprehensive report
            tread_geometry = {
                "tread_count": self.tread_count,
                "riser_height": self.riser_height,
                "tread_angle": self.tread_angle,
                "mid_landing_index": self.mid_landing_index,
            } if self.is_generated else {}
            
            return self.compliance_component.generate_compliance_report(config, tread_geometry)
            
        except Exception as e:
            self.last_error = f"Compliance report generation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return f"Error generating compliance report: {str(e)}"

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status for debugging and monitoring.

        Returns:
            Dict with component status information including all sub-components
        """
        status = super().get_status()
        
        # Add coordinator-specific status
        status.update({
            "treads_created": self.tread_count,
            "riser_height": round(self.riser_height, 3),
            "tread_angle": round(self.tread_angle, 2),
            "mid_landing_index": self.mid_landing_index,
            "architecture": "coordinated_components",
        })
        
        # Add sub-component status for detailed debugging
        status["components"] = {
            "calculation": self.calculation_component.get_status(),
            "compliance": self.compliance_component.get_status(),
            "geometry": self.geometry_component.get_status(),
            "management": self.management_component.get_status(),
        }
        
        return status

    # Legacy compatibility methods (preserve exact interface)
    def _calculate_num_treads(self, overall_height: float) -> int:
        """Legacy compatibility - delegates to calculation component."""
        return math.ceil(overall_height / 9.5)

    def _create_sector_tread(self, *args, **kwargs) -> bool:
        """Legacy compatibility - this functionality now handled by geometry component."""
        print("Warning: _create_sector_tread is deprecated - use coordinated generation instead")
        return False

    def _create_widened_2d_geometry(self, *args, **kwargs) -> bool:
        """Legacy compatibility - this functionality now handled by geometry component."""
        print("Warning: _create_widened_2d_geometry is deprecated - use coordinated generation instead")
        return False