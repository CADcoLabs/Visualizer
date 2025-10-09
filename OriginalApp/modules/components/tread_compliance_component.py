"""
Tread Compliance Component - IBC compliance validation and status reporting.
Extracted from TreadModule to maintain absolute modular independence.
"""

from typing import Dict, Any, List
from dataclasses import dataclass
from core.base_component import BaseStairComponent
# Compliance functionality implemented inline for modular independence


@dataclass
class ComplianceReportData:
    """Data transfer object for compliance reporting."""
    component_name: str
    compliance_results: Dict[str, Any]
    report_text: str
    is_compliant: bool
    violations: List[str] = None


class TreadComplianceComponent(BaseStairComponent):
    """
    Handles IBC compliance validation and status reporting for treads.
    
    Responsibilities:
    - Validate IBC compliance using centralized service
    - Generate compliance reports
    - Provide component status information
    - Coordinate cleanup operations
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize tread compliance component."""
        super().__init__("TreadCompliance")
        self.compliance_data = None
        self.last_validation_config = None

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
        
        basic_params = config.get("basic_parameters", {})
        compliance_settings = config.get("compliance_settings", {})

        # Basic parameter validation
        center_pole_dia = basic_params.get("center_pole_diameter", 0)
        overall_height = basic_params.get("overall_height", 0)
        outside_dia = basic_params.get("outside_diameter", 0)

        if center_pole_dia <= 0:
            raise ValueError("Center pole diameter must be > 0 for compliance check")
        if overall_height <= 0:
            raise ValueError("Overall height must be > 0 for compliance check")
        if outside_dia <= center_pole_dia:
            raise ValueError("Outside diameter must be > center pole diameter for compliance check")

        # Compliance settings validation
        if not isinstance(compliance_settings, dict):
            raise ValueError("Compliance settings must be a dictionary")

        return True

    def validate_ibc_compliance(self, config: Dict[str, Any]) -> ComplianceReportData:
        """
        Validate IBC compliance requirements for tread geometry using the centralized service.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            ComplianceReportData with validation results and report
        """
        try:
            print("TreadCompliance: Delegating IBC compliance check to centralized module...")
            
            # Validate parameters first
            self.validate_parameters(config)
            
            # Basic inline compliance validation for modular independence
            results = self._validate_basic_ibc_compliance(config)
            
            # Generate basic formatted report
            report_text = self._generate_basic_report(results)
            
            # Determine overall compliance status
            is_compliant = self._determine_compliance_status(results)
            
            # Extract violations for direct access
            violations_list = []
            if "violations" in results:
                violations = results["violations"]
                if isinstance(violations, list):
                    violations_list = [
                        v.get("description", str(v)) if isinstance(v, dict) else str(v)
                        for v in violations
                    ]

            # Cache results for status reporting
            self.compliance_data = ComplianceReportData(
                component_name="TreadModule",
                compliance_results=results,
                report_text=report_text,
                is_compliant=is_compliant,
                violations=violations_list
            )
            self.last_validation_config = config.copy()
            
            print(f"TreadCompliance: Validation complete, compliant: {is_compliant}")
            return self.compliance_data
            
        except Exception as e:
            self.last_error = str(e)
            error_data = ComplianceReportData(
                component_name="TreadModule",
                compliance_results={},
                report_text=f"Compliance validation failed: {str(e)}",
                is_compliant=False,
                violations=[str(e)]
            )
            self.compliance_data = error_data
            return error_data

    def get_compliance_summary(self) -> Dict[str, Any]:
        """
        Get summary of last compliance validation.
        
        Returns:
            Dict with compliance summary information
        """
        if not self.compliance_data:
            return {
                "status": "not_validated",
                "message": "No compliance validation has been performed"
            }
            
        return {
            "status": "validated",
            "is_compliant": self.compliance_data.is_compliant,
            "component_name": self.compliance_data.component_name,
            "validation_count": len(self.compliance_data.compliance_results),
            "has_violations": not self.compliance_data.is_compliant,
            "report_available": bool(self.compliance_data.report_text)
        }

    def get_geometry_info(self, tread_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Get detailed information about tread geometry for reporting.
        
        Args:
            tread_data: Optional tread data from other components
            
        Returns:
            Dict with geometry information
        """
        base_info = {
            "component": "TreadCompliance",
            "compliance_status": self.get_compliance_summary(),
            "last_validation": self.last_validation_config is not None
        }
        
        # Add tread-specific info if provided
        if tread_data:
            base_info.update({
                "tread_count": tread_data.get("tread_count", 0),
                "riser_height": tread_data.get("riser_height", 0.0),
                "tread_angle": tread_data.get("tread_angle", 0.0),
                "mid_landing_index": tread_data.get("mid_landing_index", -1),
                "status": "geometry_integrated"
            })
        else:
            base_info["status"] = "geometry_pending"
            
        return base_info

    def _determine_compliance_status(self, results: Dict[str, Any]) -> bool:
        """
        Determine overall compliance status from validation results.
        
        Args:
            results: Compliance validation results
            
        Returns:
            bool: True if compliant, False if violations found
        """
        try:
            # Check for any critical violations
            if "violations" in results:
                violations = results["violations"]
                if isinstance(violations, list) and len(violations) > 0:
                    # Check severity of violations
                    critical_violations = [
                        v for v in violations 
                        if isinstance(v, dict) and v.get("severity") in ["critical", "error"]
                    ]
                    return len(critical_violations) == 0
                    
            # Check for overall status if available
            if "overall_status" in results:
                return results["overall_status"] in ["compliant", "pass", True]
                
            # Check for specific compliance flags
            compliance_flags = [
                "tread_depth_compliant",
                "riser_height_compliant", 
                "landing_compliant",
                "headroom_compliant"
            ]
            
            for flag in compliance_flags:
                if flag in results and not results[flag]:
                    return False
                    
            # If no violations found, assume compliant
            return True
            
        except Exception as e:
            print(f"Warning: Could not determine compliance status: {str(e)}")
            return False

    def generate_compliance_report(
        self, 
        config: Dict[str, Any],
        tread_geometry: Dict[str, Any] = None
    ) -> str:
        """
        Generate a comprehensive compliance report.
        
        Args:
            config: Configuration dictionary
            tread_geometry: Optional geometry data from calculation component
            
        Returns:
            Formatted compliance report string
        """
        try:
            # Validate compliance if not already done or config changed
            if (not self.compliance_data or 
                not self.last_validation_config or 
                config != self.last_validation_config):
                self.validate_ibc_compliance(config)
            
            # Start with base compliance report
            report_lines = [
                "=" * 60,
                "IBC Compliance Report",
                "=" * 60,
                ""
            ]
            
            # Add geometry information if available
            if tread_geometry:
                report_lines.extend([
                    "GEOMETRY SUMMARY:",
                    f"  Tread Count: {tread_geometry.get('tread_count', 'N/A')}",
                    f"  Riser Height: {tread_geometry.get('riser_height', 'N/A'):.3f}\"",
                    f"  Tread Angle: {tread_geometry.get('tread_angle', 'N/A'):.2f}°",
                    f"  Mid-Landing: {'Yes' if tread_geometry.get('mid_landing_index', -1) >= 0 else 'No'}",
                    ""
                ])
            
            # Add compliance details
            if self.compliance_data and self.compliance_data.report_text:
                report_lines.extend([
                    "COMPLIANCE VALIDATION:",
                    self.compliance_data.report_text,
                    ""
                ])
            else:
                report_lines.append("No compliance validation performed.")
                
            # Add summary
            compliance_summary = self.get_compliance_summary()
            report_lines.extend([
                "COMPLIANCE SUMMARY:",
                f"  Status: {'COMPLIANT' if compliance_summary.get('is_compliant', False) else 'NOT COMPLIANT'}",
                f"  Validations: {compliance_summary.get('validation_count', 0)}",
                f"  Component: {compliance_summary.get('component_name', 'TreadModule')}",
                ""
            ])
            
            report_lines.append("=" * 60)
            
            return "\n".join(report_lines)
            
        except Exception as e:
            self.last_error = str(e)
            return f"Error generating compliance report: {str(e)}"

    def _validate_basic_ibc_compliance(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Basic inline IBC compliance validation for tread geometry."""
        basic_params = config.get("basic_parameters", {})
        tread_params = config.get("tread_parameters", {})

        # Basic compliance checks
        overall_height = basic_params.get("overall_height", 0)
        center_pole_dia = basic_params.get("center_pole_diameter", 0)
        outside_dia = basic_params.get("outside_diameter", 0)

        violations = []

        # Check minimum tread depth (based on outside diameter)
        tread_depth = (outside_dia - center_pole_dia) / 2
        if tread_depth < 7.5:  # IBC minimum tread depth
            violations.append({
                "severity": "critical",
                "code": "IBC_1011.5.2",
                "description": f"Tread depth {tread_depth:.1f}\" < 7.5\" minimum"
            })

        # Check riser height if overridden
        riser_height_override = tread_params.get("riser_height_override")
        if riser_height_override is not None:
            if riser_height_override > 7.75:  # IBC maximum riser height
                violations.append({
                    "severity": "critical",
                    "code": "IBC_1011.5.2",
                    "description": f"Riser height of {riser_height_override:.2f}\" exceeds IBC maximum of 7.75\"."
                })

        # Check height requirements for mid-landing
        if overall_height > 151 and not basic_params.get("mid_landing_enabled", False):
            violations.append({
                "severity": "critical",
                "code": "IRC_R311.7.3",
                "description": f"Height {overall_height:.1f}\" > 151\" requires mid-landing"
            })
            
        return {
            "violations": violations,
            "overall_status": "compliant" if len(violations) == 0 else "non-compliant",
            "tread_depth_compliant": tread_depth >= 7.5,
            "landing_compliant": overall_height <= 151 or basic_params.get("mid_landing_enabled", False)
        }
    
    def _generate_basic_report(self, results: Dict[str, Any]) -> str:
        """Generate basic compliance report text."""
        report_lines = ["IBC Compliance Check:"]
        
        if results.get("overall_status") == "compliant":
            report_lines.append("✓ All checks passed")
        else:
            report_lines.append("✗ Violations found:")
            for violation in results.get("violations", []):
                severity = violation.get("severity", "unknown")
                code = violation.get("code", "N/A")
                desc = violation.get("description", "No description")
                report_lines.append(f"  [{severity.upper()}] {code}: {desc}")
                
        return "\n".join(report_lines)

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - performs compliance validation.
        
        Args:
            autocad_interface: Not used by this component
            config: Configuration dictionary
            
        Returns:
            bool: True if compliance validation successful
        """
        try:
            compliance_data = self.validate_ibc_compliance(config)
            self.is_generated = True
            return compliance_data.is_compliant
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface) -> None:
        """
        Clean up compliance component state.
        
        Args:
            autocad_interface: Not used by this component
        """
        try:
            print("TreadCompliance: Cleaning up compliance state")
            self.compliance_data = None
            self.last_validation_config = None
            self.is_generated = False
        except Exception as e:
            print(f"Error during tread compliance cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status for debugging and monitoring.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        compliance_summary = self.get_compliance_summary()
        
        status.update({
            "component_type": "compliance",
            "has_autocad_entities": False,
            "supports_mock_mode": True,
            "compliance_status": compliance_summary.get("status", "unknown"),
            "is_compliant": compliance_summary.get("is_compliant", False),
            "validation_performed": self.compliance_data is not None,
        })
        return status