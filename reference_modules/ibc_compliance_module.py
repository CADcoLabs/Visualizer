"""
IBC Compliance Module for spiral stair validation against International Building Code.
Extracted from core/UI/basic_parameters_tab.py and adapted to modular structure.
"""

import math
import os
import configparser
from typing import Dict, Any, List

from core.base_component import BaseStairComponent


class IBCComplianceModule(BaseStairComponent):
    """
    Dedicated module for IBC building code compliance validation.
    Validates spiral staircase parameters against International Building Code.
    """

    def __init__(self):
        super().__init__("IBC Compliance")

    def _load_center_pole_sizes(self):
        """Load center pole sizes from UI ini file, matching UI behavior exactly."""
        sizes = {}
        config_path = os.path.join(
            os.path.dirname(__file__), '..', 'core', 'UI', 'center_pole_sizes.ini'
        )

        if os.path.exists(config_path):
            config = configparser.ConfigParser()
            # Preserve case sensitivity
            config.optionxform = lambda optionstr: optionstr
            config.read(config_path)

            if 'CENTER_POLE_SIZES' in config:
                for display_name, value in config['CENTER_POLE_SIZES'].items():
                    if display_name.startswith('#'):
                        continue
                    try:
                        sizes[display_name] = float(value)
                    except ValueError:
                        continue

        # Default sizes if file doesn't exist or is empty (matching UI fallback)
        if not sizes:
            sizes = {
                "5.563\" (Default)": 5.563,
                "4.0\" Standard": 4.0,
                "6.0\" Standard": 6.0,
                "8.0\" Heavy Duty": 8.0
            }

        return sizes

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate component-specific parameters by running IBC compliance check.
        """
        try:
            result = self.validate_compliance(config)
            return result['compliant']
        except Exception as e:
            self.last_error = e
            self.logger.error(f"IBC compliance validation failed: {e}")
            return False

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        No geometry generation for compliance module - raises NotImplemented.
        """
        raise NotImplementedError("IBCComplianceModule does not generate geometry")

    def get_required_parameters(self) -> List[str]:
        """
        Required basic parameters for IBC compliance.
        """
        return [
            "basic_parameters.overall_height",
            "basic_parameters.outside_diameter",
            "basic_parameters.center_pole_diameter",
            "basic_parameters.total_rotation"
        ]

    def validate_compliance(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main validation entry point for IBC compliance.
        Returns report and compliance status.
        """
        try:
            # Security validation (from base)
            self._validate_configuration_security(config)

            basic_params = config.get('basic_parameters', {})
            current_height = float(basic_params.get('overall_height', 0))
            current_diameter = float(basic_params.get('outside_diameter', 0))
            current_rotation = float(basic_params.get('total_rotation', 0))
            center_pole_dia = float(basic_params.get('center_pole_diameter', 0))

            # Skip if invalid values
            if current_height <= 0 or current_diameter <= 0 or center_pole_dia <= 0:
                report = "⚠️ Enter valid parameters for IBC compliance check"
                return {'report': report, 'compliant': False}

            # Calculate tread angle (adapted from UI logic)
            num_treads = math.ceil(current_height / 9.5) if current_height > 0 else 16
            mid_landing_enabled = config.get('component_settings', {}).get('mid_landing_enabled', False)

            if mid_landing_enabled:
                tread_angle = (current_rotation - 90) / (num_treads - 2) if num_treads > 2 else 30.0
            else:
                tread_angle = current_rotation / (num_treads - 1) if num_treads > 1 else 30.0

            # Walk space calculation
            handrail_diameter = 1.5
            walk_space = (current_diameter - center_pole_dia) / 2 - handrail_diameter

            # Walkline calculation
            walkline_radius = (center_pole_dia / 2.0) + 12.0
            walkline_width = walkline_radius * abs(math.radians(tread_angle)) if tread_angle > 0 else 7.739

            # Check compliance with components
            compliance_results = self._check_compliance_with_components(
                config, walk_space, walkline_width, current_height
            )

            # Generate report
            report = self._create_enhanced_compliance_report(
                compliance_results, walk_space, walkline_width, current_height, current_diameter, config
            )

            # Overall compliance
            is_compliant = (
                compliance_results['walk_space_compliant'] and
                compliance_results['walkline_compliant'] and
                compliance_results['height_compliant'] and
                len(compliance_results['tread_issues']) == 0
            )

            return {'report': report, 'compliant': is_compliant}

        except Exception as e:
            self.logger.error(f"Compliance validation error: {e}")
            report = "⚠️ Compliance checking temporarily unavailable"
            return {'report': report, 'compliant': False}

    def _check_compliance_with_components(self, config, walk_space, walkline_width, current_height):
        """
        Check compliance using component logic.
        """
        mid_landing_enabled = config.get('component_settings', {}).get('mid_landing_enabled', False)
        height_compliant = current_height <= 151 or mid_landing_enabled

        results = {
            'walk_space': walk_space,
            'walk_space_compliant': walk_space >= 26,
            'walkline_width': walkline_width,
            'walkline_compliant': walkline_width >= 6.74,
            'height': current_height,
            'height_compliant': height_compliant,
            'mid_landing_required': current_height > 151 and not mid_landing_enabled,
            'mid_landing_enabled': mid_landing_enabled,
            'tread_issues': []
        }

        # MODULAR INDEPENDENCE: All tread validation logic moved to UI layer
        # IBC compliance module validates only overall stair parameters
        # Individual component compliance handled by their respective modules

        return results

    def _create_enhanced_compliance_report(self, results, walk_space, walkline_width, current_height, current_diameter, config):
        """
        Create formatted compliance report.
        """
        lines = []

        # Status line
        status_parts = []
        if results['walk_space_compliant']:
            status_parts.append(f"✅ Walk Space: {walk_space:.1f}\"")
        else:
            status_parts.append(f"❌ Walk Space: {walk_space:.1f}\"")
        if results['walkline_compliant']:
            status_parts.append(f"✅ Walkline: {walkline_width:.3f}\"")
        else:
            status_parts.append(f"❌ Walkline: {walkline_width:.3f}\"")
        if results['height_compliant']:
            if current_height > 151 and results['mid_landing_enabled']:
                status_parts.append(f"✅ Height: {current_height:.0f}\" (Mid-Landing)")
            else:
                status_parts.append(f"✅ Height: {current_height:.0f}\" ≤ 151\"")
        else:
            status_parts.append(f"❌ Height: {current_height:.0f}\" > 151\"")
        lines.append("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;".join(status_parts))

        # Tread issues
        if results['tread_issues']:
            lines.append(f"❌ Tread Issues: {', '.join(results['tread_issues'][:2])}")

        # Recommendations
        violations = []
        if not results['walk_space_compliant']:
            violations.append('walk_space')
        if not results['walkline_compliant']:
            violations.append('walkline')
        if results['mid_landing_required']:
            violations.append('mid_landing')

        if violations:
            lines.append("")
            lines.append("")
            lines.append("💡 <b>RECOMMENDATIONS:</b>")
            lines.append("")
            basic_params = config.get('basic_parameters', {})
            center_pole_dia = float(basic_params.get('center_pole_diameter', 5.563))
            current_rotation = float(basic_params.get('total_rotation', 450))
            mid_landing_enabled = config.get('component_settings', {}).get('mid_landing_enabled', False)
            recommendations = self._generate_recommendations(violations, walk_space, walkline_width, current_diameter, current_height, center_pole_dia, current_rotation, mid_landing_enabled)
            for rec in recommendations:
                lines.append(f"• {rec}")

        return "\n".join(lines)

    def _generate_recommendations(self, violations, walk_space, walkline_width, current_diameter, current_height, current_center_pole, current_rotation, mid_landing_enabled):
        """
        Generate improvement recommendations based on current configuration.
        """
        recommendations = []

        # Load center pole sizes from UI ini file
        center_pole_sizes = self._load_center_pole_sizes()

        if 'walk_space' in violations:
            needed_space = 26 - walk_space

            # Test center pole reductions
            holistic_solutions = []
            for display_name, diameter in center_pole_sizes.items():
                if diameter < current_center_pole:
                    test_results = self._test_holistic_compliance(
                        current_diameter, diameter, current_rotation, current_height
                    )
                    if test_results['walk_space_ok'] and test_results['walkline_ok']:
                        holistic_solutions.append((diameter, display_name, test_results))

            if holistic_solutions:
                holistic_solutions.sort(reverse=True)
                best_diameter, best_name, test_results = holistic_solutions[0]
                recommendations.append(f"Reduce center pole to {best_name} → Walk Space: {test_results['walk_space']:.1f}\", Walkline: {test_results['walkline_width']:.3f}\"")
            else:
                recommendations.append("⚠️ Center pole reduction would break walkline compliance")

            # Option 2: Increase diameter
            test_diameter = current_diameter + (needed_space * 2)
            test_results = self._test_holistic_compliance(
                test_diameter, current_center_pole, current_rotation, current_height
            )
            if test_results['walk_space_ok'] and test_results['walkline_ok']:
                recommendations.append(f"Increase outside diameter to {test_diameter:.1f}\" → Walk Space: {test_results['walk_space']:.1f}\", Walkline: {test_results['walkline_width']:.3f}\"")

        if 'walkline' in violations:
            needed_walkline = 6.75 - walkline_width
            if needed_walkline <= 0.01:
                recommendations.append(f"Walkline {walkline_width:.3f}\" very close to 6.75\" minimum (acceptable)")
            else:
                num_treads = math.ceil(current_height / 9.5)

                # Option 1: Increase center pole diameter
                holistic_center_pole_solutions = []
                for display_name, diameter in center_pole_sizes.items():
                    if diameter > current_center_pole:
                        test_results = self._test_holistic_compliance(
                            current_diameter, diameter, current_rotation, current_height
                        )
                        if test_results['walkline_ok'] and test_results['walk_space_ok']:
                            holistic_center_pole_solutions.append((diameter, display_name, test_results))

                if holistic_center_pole_solutions:
                    # Prefer standard pipe sizes (PIPE designation) when available
                    pipe_solutions = [sol for sol in holistic_center_pole_solutions if "PIPE" in sol[1]]
                    if pipe_solutions:
                        pipe_solutions.sort()  # Smallest increase first among pipes
                        best_diameter, best_name, test_results = pipe_solutions[0]
                    else:
                        holistic_center_pole_solutions.sort()  # Smallest increase first
                        best_diameter, best_name, test_results = holistic_center_pole_solutions[0]
                    recommendations.append(f"Increase center pole to {best_name} → Walkline: {test_results['walkline_width']:.3f}\", Walk Space: {test_results['walk_space']:.1f}\"")

                # Option 2: Calculate specific rotation needed
                walkline_radius = (current_center_pole / 2.0) + 12.0
                needed_tread_angle_rad = 6.75 / walkline_radius

                if mid_landing_enabled:
                    target_rotation = math.degrees(needed_tread_angle_rad) * (num_treads - 2) + 90
                else:
                    target_rotation = math.degrees(needed_tread_angle_rad) * (num_treads - 1)

                if target_rotation <= 720 and target_rotation > current_rotation:
                    test_results = self._test_holistic_compliance(
                        current_diameter, current_center_pole, target_rotation, current_height
                    )
                    recommendations.append(f"Increase rotation to {target_rotation:.0f}° (from {current_rotation:.0f}°) → Walkline: {test_results['walkline_width']:.3f}\"")
                else:
                    recommendations.append("Increase rotation for larger tread angle")

        if 'mid_landing' in violations:
            recommendations.append("Enable Mid Landing component, set position around step 8-10")

        return recommendations

    def _test_holistic_compliance(self, diameter, center_pole, rotation, height):
        """
        Test compliance for given parameters.
        """
        handrail_diameter = 1.5
        walk_space = (diameter - center_pole) / 2 - handrail_diameter

        num_treads = math.ceil(height / 9.5) if height > 0 else 16
        mid_landing_enabled = False  # Default for testing

        if mid_landing_enabled:
            tread_angle = (rotation - 90) / (num_treads - 2) if num_treads > 2 else 30.0
        else:
            tread_angle = rotation / (num_treads - 1) if num_treads > 1 else 30.0

        walkline_radius = (center_pole / 2.0) + 12.0
        walkline_width = walkline_radius * abs(math.radians(tread_angle))

        return {
            'walk_space': walk_space,
            'walk_space_ok': walk_space >= 26,
            'walkline_width': walkline_width,
            'walkline_ok': walkline_width >= 6.74,
            'tread_angle': tread_angle
        }

    def _create_simple_compliance_report(self, results, walk_space):
        """
        Simple report for basic feedback.
        """
        lines = ["🔍 IBC SPIRAL STAIR COMPLIANCE", ""]
        if results['walk_space_compliant']:
            lines.append(f"✅ Walk Space: {walk_space:.1f}\" (PASS - minimum 26\")")
        else:
            lines.append(f"❌ Walk Space: {walk_space:.1f}\" (FAIL - minimum 26\")")
        if not results['tread_issues']:
            lines.append("✅ Tread Compliance: PASS")
        else:
            lines.append("❌ Tread Issues Found:")
            for issue in results['tread_issues'][:2]:
                lines.append(f"  • {issue}")
        return "\n".join(lines)