"""
2D Geometry Compliance Component - Ensures 2D geometries meet safety and building code requirements.
Extracted from 2D Geometry Module to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from core.base_component import BaseStairComponent


@dataclass
class ComplianceCheckResult:
    """Result of a compliance check."""
    check_name: str
    is_compliant: bool
    measured_value: float
    required_value: float
    unit: str
    details: str = ""


class GeometryComplianceComponent(BaseStairComponent):
    """
    Handles compliance checking for 2D geometries.
    
    Responsibilities:
    - Validate 2D geometries against building codes and safety standards
    - Perform IBC 4" sphere rule checks for spacing
    - Validate minimum dimensions for safety
    - Check for proper clearances
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize 2D geometry compliance component."""
        super().__init__("2DGeometryCompliance")
        self.compliance_checks_performed = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "compliance_standards",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for compliance checking.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        compliance_standards = config.get("compliance_standards", [])
        if not isinstance(compliance_standards, list):
            raise ValueError("Compliance standards must be a list")
            
        valid_standards = ["IBC", "OSHA", "ADA", "Custom"]
        for standard in compliance_standards:
            if standard not in valid_standards:
                raise ValueError(f"Invalid compliance standard: {standard}")

        return True

    def check_ibc_compliance(
        self, 
        spacing: float, 
        max_allowed_spacing: float = 4.0
    ) -> ComplianceCheckResult:
        """
        Check compliance with IBC 4" sphere rule.

        Args:
            spacing: Measured spacing between elements
            max_allowed_spacing: Maximum allowed spacing (default 4.0 inches)

        Returns:
            ComplianceCheckResult with compliance status
        """
        try:
            is_compliant = spacing <= max_allowed_spacing
            
            result = ComplianceCheckResult(
                check_name="IBC 4\" Sphere Rule",
                is_compliant=is_compliant,
                measured_value=spacing,
                required_value=max_allowed_spacing,
                unit="inches",
                details=f"Spacing {'complies' if is_compliant else 'does not comply'} with IBC 4\" sphere rule"
            )
            
            self.compliance_checks_performed.append(result)
            return result
            
        except Exception as e:
            raise ValueError(f"Error checking IBC compliance: {str(e)}")

    def check_minimum_dimensions(
        self, 
        dimensions: List[float], 
        min_required: float
    ) -> ComplianceCheckResult:
        """
        Check that all dimensions meet minimum requirements.

        Args:
            dimensions: List of dimensions to check
            min_required: Minimum required dimension

        Returns:
            ComplianceCheckResult with compliance status
        """
        try:
            # Find the smallest dimension
            min_dimension = min(dimensions) if dimensions else 0
            is_compliant = min_dimension >= min_required
            
            result = ComplianceCheckResult(
                check_name="Minimum Dimensions",
                is_compliant=is_compliant,
                measured_value=min_dimension,
                required_value=min_required,
                unit="inches",
                details=f"Minimum dimension {'complies' if is_compliant else 'does not comply'} with requirements"
            )
            
            self.compliance_checks_performed.append(result)
            return result
            
        except Exception as e:
            raise ValueError(f"Error checking minimum dimensions: {str(e)}")

    def check_clearance_requirements(
        self, 
        required_clearance: float, 
        available_clearance: float
    ) -> ComplianceCheckResult:
        """
        Check that adequate clearance is provided.

        Args:
            required_clearance: Required clearance
            available_clearance: Available clearance

        Returns:
            ComplianceCheckResult with compliance status
        """
        try:
            is_compliant = available_clearance >= required_clearance
            
            result = ComplianceCheckResult(
                check_name="Clearance Requirements",
                is_compliant=is_compliant,
                measured_value=available_clearance,
                required_value=required_clearance,
                unit="inches",
                details=f"Clearance {'complies' if is_compliant else 'does not comply'} with requirements"
            )
            
            self.compliance_checks_performed.append(result)
            return result
            
        except Exception as e:
            raise ValueError(f"Error checking clearance requirements: {str(e)}")

    def check_angle_compliance(
        self, 
        angle: float, 
        min_angle: float = 0, 
        max_angle: float = 360
    ) -> ComplianceCheckResult:
        """
        Check that angles are within acceptable ranges.

        Args:
            angle: Angle to check (in degrees)
            min_angle: Minimum allowed angle (default 0)
            max_angle: Maximum allowed angle (default 360)

        Returns:
            ComplianceCheckResult with compliance status
        """
        try:
            is_compliant = min_angle <= angle <= max_angle
            
            result = ComplianceCheckResult(
                check_name="Angle Compliance",
                is_compliant=is_compliant,
                measured_value=angle,
                required_value=f"{min_angle}-{max_angle}",
                unit="degrees",
                details=f"Angle {'complies' if is_compliant else 'does not comply'} with requirements"
            )
            
            self.compliance_checks_performed.append(result)
            return result
            
        except Exception as e:
            raise ValueError(f"Error checking angle compliance: {str(e)}")

    def perform_comprehensive_compliance_check(
        self, 
        config: Dict[str, Any], 
        geometry_data: Dict[str, Any]
    ) -> List[ComplianceCheckResult]:
        """
        Perform a comprehensive compliance check based on configuration.

        Args:
            config: Configuration dictionary with compliance requirements
            geometry_data: Geometry data to check

        Returns:
            List of ComplianceCheckResult with all compliance checks
        """
        try:
            results = []
            compliance_standards = config.get("compliance_standards", ["IBC"])
            
            # Perform IBC checks if requested
            if "IBC" in compliance_standards:
                # Check spacing compliance
                spacing = geometry_data.get("spacing", 0)
                if spacing > 0:
                    ibc_result = self.check_ibc_compliance(spacing)
                    results.append(ibc_result)
                
                # Check minimum dimensions
                dimensions = geometry_data.get("dimensions", [])
                if dimensions:
                    min_dim_result = self.check_minimum_dimensions(dimensions, 0.5)  # Minimum 0.5" for safety
                    results.append(min_dim_result)
            
            # Perform custom checks if specified
            custom_checks = config.get("custom_compliance_checks", [])
            for check in custom_checks:
                check_type = check.get("type")
                if check_type == "spacing":
                    result = self.check_ibc_compliance(
                        check.get("measured", 0),
                        check.get("required", 4.0)
                    )
                    results.append(result)
                elif check_type == "dimensions":
                    result = self.check_minimum_dimensions(
                        check.get("measured", []),
                        check.get("required", 0.5)
                    )
                    results.append(result)
                elif check_type == "clearance":
                    result = self.check_clearance_requirements(
                        check.get("required", 0),
                        check.get("available", 0)
                    )
                    results.append(result)
                elif check_type == "angle":
                    result = self.check_angle_compliance(
                        check.get("measured", 0),
                        check.get("min", 0),
                        check.get("max", 360)
                    )
                    results.append(result)
            
            self.compliance_checks_performed.extend(results)
            return results
            
        except Exception as e:
            raise ValueError(f"Error performing comprehensive compliance check: {str(e)}")

    def generate_geometry(self, autocad_interface: Any, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - performs compliance checking.
        
        Args:
            autocad_interface: AutoCAD interface (not used in this component)
            config: Configuration dictionary
            
        Returns:
            bool: True if compliance checking successful
        """
        # This component focuses on compliance checking
        try:
            self.validate_parameters(config)
            # Actual compliance checking happens via specific methods
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface: Any) -> None:
        """
        Clean up compliance data on failure.

        Args:
            autocad_interface: AutoCAD interface (not used in this component)
        """
        try:
            print("2DGeometryCompliance: Cleaning up compliance data")
            self.compliance_checks_performed.clear()
            self.is_generated = False
        except Exception as e:
            print(f"Error during 2D geometry compliance cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        status.update({
            "component_type": "compliance",
            "compliance_checks_performed": len(self.compliance_checks_performed),
            "supports_mock_mode": True,
        })
        return status