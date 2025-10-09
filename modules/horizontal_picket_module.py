"""
Horizontal Picket Module - Coordinated Component Architecture.

Refactored from 965-line monolithic module into coordinated component system
following the proven architectural pattern established by TreadModule.

This module now acts as a coordinator for 4 independent components:
- HorizontalPicketCalculationComponent: Rail level calculations and spacing validation
- HorizontalPicketComplianceComponent: IBC compliance validation for rail systems  
- HorizontalPicketGeometryComponent: AutoCAD rail geometry creation
- HorizontalPicketManagementComponent: Rail system lifecycle and operations

Each component maintains absolute independence with zero cross-dependencies,
communicating only through data transfer objects (DTOs).
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface

# Import components
from .components.horizontal_picket_calculation_component import (
    HorizontalPicketCalculationComponent, 
    RailSystemGeometryData
)
from .components.horizontal_picket_compliance_component import (
    HorizontalPicketComplianceComponent,
    HorizontalRailComplianceData
)
from .components.horizontal_picket_geometry_component import (
    HorizontalPicketGeometryComponent,
    RailGeometryData
)
from .components.horizontal_picket_management_component import (
    HorizontalPicketManagementComponent,
    RailSystemState
)


class HorizontalPicketModule(BaseStairComponent):
    """
    Coordinator for horizontal picket rail system components.
    
    Orchestrates 4 independent components to provide the complete functionality
    of the original monolithic module while maintaining zero cross-dependencies.
    
    Architecture: Coordinated Component Pattern with Data Transfer Objects
    """

    def __init__(self):
        """Initialize horizontal picket module coordinator."""
        super().__init__("Horizontal Pickets")
        
        # Initialize independent components
        self.calculation_component = HorizontalPicketCalculationComponent()
        self.compliance_component = HorizontalPicketComplianceComponent()
        self.geometry_component = HorizontalPicketGeometryComponent()
        self.management_component = HorizontalPicketManagementComponent()
        
        # Module state (for backward compatibility)
        self.horizontal_rails_created = []
        self.rail_count = 0
        self.mounting_brackets_created = []
        self.rail_levels = []
        self.rail_segments = []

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
        Validate parameters by coordinating component validations.

        Args:
            config: Configuration dictionary containing all parameters

        Returns:
            bool: True if all component validations pass
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        try:
            # Clear any previous error
            self.last_error = None
            
            # Get horizontal picket configuration
            horizontal_config = config.get("horizontal_picket_configuration", {})
        
            # Check if horizontal pickets are enabled
            if not horizontal_config.get("enabled", False):
                return True  # Skip validation if not enabled
            
            # Validate parameters across all components
            self.calculation_component.validate_parameters(config)
            self.compliance_component.validate_parameters(config)
            self.geometry_component.validate_parameters(config)
            self.management_component.validate_parameters(config)
            return True
            
        except Exception as e:
            self.last_error = f"Parameter validation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            raise

    def generate_geometry(
        self,
        autocad_interface: AutoCADInterface,
        config: Dict[str, Any]
    ) -> bool:
        """
        Generate horizontal picket rail system using coordinated components.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary

        Returns:
            bool: True if generation successful
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            # Get horizontal picket configuration
            horizontal_config = config.get("horizontal_picket_configuration", {})
            basic_params = config.get("basic_parameters", {})

            # Check if horizontal pickets are enabled
            if not horizontal_config.get("enabled", False):
                print("Horizontal pickets disabled in configuration - "
                      "skipping horizontal picket generation")
                self.is_generated = True
                return True

            # Extract configuration parameters
            rail_material = horizontal_config.get("rail_material", "aluminum")
            rail_profile = horizontal_config.get("rail_profile", "square_1x1")
            rail_levels = horizontal_config.get("rail_levels", 4)
            level_distribution = horizontal_config.get("level_distribution", "even")
            mounting_system = horizontal_config.get("mounting_system", "bracket_mount")
            is_clockwise = basic_params.get("is_clockwise", True)

            print(f"Creating horizontal rail system with {rail_levels} levels")
            print(f"Material: {rail_material}, Profile: {rail_profile}")
            print(f"Distribution: {level_distribution}, Mounting: {mounting_system}")

            # Phase 1: Calculate rail system geometry
            print("\n=== PHASE 1: RAIL SYSTEM CALCULATIONS ===")
            geometry_data = self.calculation_component.calculate_rail_system_geometry(config)
            
            print(f"Calculated geometry:")
            print(f"  - Rail levels: {len(geometry_data.rail_levels)}")
            print(f"  - Guard height: {geometry_data.guard_height:.1f}\"")
            print(f"  - Rail segments per level: {geometry_data.rail_segments_per_level}")
            print(f"  - Structural points: {len(geometry_data.structural_points)}")

            # Phase 2: Generate rail segments for each level
            print("\n=== PHASE 2: RAIL SEGMENT GENERATION ===")
            all_rail_entities = []
            all_bracket_entities = []
            
            for level_index, rail_height in enumerate(geometry_data.rail_levels):
                print(f"\nGenerating Level {level_index + 1} at {rail_height:.1f}\" height")
                
                # Calculate segments for this level
                level_segments = self.calculation_component.calculate_rail_segments_for_level(
                    geometry_data, rail_height, is_clockwise
                )
                
                # Create geometry for this level
                level_geometry = self.geometry_component.create_rail_level_geometry(
                    autocad_interface, level_segments, rail_profile, rail_material, 
                    mounting_system, level_index
                )
                
                all_rail_entities.extend(level_geometry.rail_entities)
                all_bracket_entities.extend(level_geometry.bracket_entities)

            # Phase 3: Initialize management state
            print("\n=== PHASE 3: MANAGEMENT INITIALIZATION ===")
            rail_system_state = self.management_component.initialize_rail_system_state(
                geometry_data.rail_levels, all_rail_entities, all_bracket_entities, config
            )

            # Phase 4: Validate IBC compliance
            print("\n=== PHASE 4: IBC COMPLIANCE VALIDATION ===")
            compliance_data = self.compliance_component.validate_ibc_compliance(
                geometry_data.rail_levels, rail_profile, geometry_data.guard_height, config
            )
            
            # Generate compliance report
            compliance_report = self.compliance_component.generate_compliance_report(compliance_data)
            print(compliance_report)

            # Update module state for backward compatibility
            self.horizontal_rails_created = all_rail_entities.copy()
            self.mounting_brackets_created = all_bracket_entities.copy()
            self.rail_levels = geometry_data.rail_levels.copy()
            self.rail_count = len(all_rail_entities)
            
            # Final status
            self.is_generated = True
            
            print(f"\n=== HORIZONTAL RAIL SYSTEM COMPLETE ===")
            print(f"Total rail entities: {len(all_rail_entities)}")
            print(f"Total bracket entities: {len(all_bracket_entities)}")
            print(f"Rail levels: {len(geometry_data.rail_levels)}")
            print(f"IBC Compliance: {'✅ COMPLIANT' if compliance_data.is_compliant else '⚠️ WARNINGS'}")
            
            return True

        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            self.cleanup(autocad_interface)
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Cleanup coordinated across all components.

        Args:
            autocad_interface: AutoCAD COM interface wrapper
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            # Cleanup each component
            self.calculation_component.cleanup(autocad_interface)
            self.compliance_component.cleanup(autocad_interface)
            self.geometry_component.cleanup(autocad_interface)
            self.management_component.cleanup(autocad_interface)
            
            # Clear module state
            self.horizontal_rails_created = []
            self.rail_count = 0
        except Exception as e:
            self.last_error = f"Cleanup failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
        self.mounting_brackets_created = []
        self.rail_levels = []
        self.rail_segments = []
        
        print("Horizontal picket module coordinator cleanup completed")

    def get_status(self) -> Dict[str, Any]:
        """
        Get comprehensive status from all components.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        
        # Add component statuses
        status.update({
            "rails_created": self.rail_count,
            "rail_levels": len(self.rail_levels),
            "mounting_brackets": len(self.mounting_brackets_created),
            "rail_segments": len(self.rail_segments),
            "calculation_component": self.calculation_component.get_status(),
            "compliance_component": self.compliance_component.get_status(),
            "geometry_component": self.geometry_component.get_status(),
            "management_component": self.management_component.get_status(),
        })
        
        return status

    # Additional methods for backward compatibility and extended functionality

    def get_rail_system_status(self) -> Dict[str, Any]:
        """Get detailed rail system status from management component."""
        return self.management_component.get_rail_system_status()

    def modify_rail_level(
        self, 
        autocad_interface: AutoCADInterface,
        level_index: int, 
        new_height: float
    ) -> bool:
        """
        Modify a specific rail level height.
        
        Args:
            autocad_interface: AutoCAD interface
            level_index: Index of level to modify
            new_height: New height for the level
            
        Returns:
            bool: True if modification successful
        """
        result = self.management_component.modify_rail_level(
            autocad_interface, level_index, new_height
        )
        
        if result.success:
            # Update module state for compatibility
            if 0 <= level_index < len(self.rail_levels):
                self.rail_levels[level_index] = new_height
        
        return result.success

    def generate_compliance_report(self, config: Dict[str, Any]) -> str:
        """
        Generate detailed IBC compliance report.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Formatted compliance report string
        """
        if not self.rail_levels:
            return "No rail levels available for compliance analysis"
        
        horizontal_config = config.get("horizontal_picket_configuration", {})
        rail_profile = horizontal_config.get("rail_profile", "square_1x1")
        guard_height = 42.0
        
        compliance_data = self.compliance_component.validate_ibc_compliance(
            self.rail_levels, rail_profile, guard_height, config
        )
        
        return self.compliance_component.generate_compliance_report(compliance_data)