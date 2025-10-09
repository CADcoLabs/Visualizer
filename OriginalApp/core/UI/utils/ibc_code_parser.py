"""
IBC Code Parser - Extracts and maps IBC code requirements to parameters.
Parses the IBC_Compliance.md file to create lookup mappings for tooltips.
"""

import re
from typing import Dict, Any


class IBCCodeParser:
    """Parser for IBC compliance documentation to extract code text for tooltips."""

    def __init__(self):
        """Initialize parser with IBC code mappings."""
        self.parameter_code_mapping = self._create_parameter_mapping()

    def _create_parameter_mapping(self) -> Dict[str, Dict[str, str]]:
        """
        Create mapping of parameters to their IBC code requirements.
        Returns dict with parameter names as keys and code info as values.
        """
        return {
            'walk_space': {
                'parameter_name': 'Walk Space',
                'requirement': 'minimum 26 inches',
                'code_section': 'IBC Section 1011.10',
                'code_text': 'The minimum stairway clear width at and below the handrail shall be 26 inches (660 mm).',
                'violation_threshold': 26.0,
                'units': 'inches'
            },
            'walkline': {
                'parameter_name': 'Walkline (Tread Depth)',
                'requirement': 'minimum 6.75 inches at walk line',
                'code_section': 'IBC Section 1011.10',
                'code_text': 'A spiral stairway shall have a 6 3/4-inch (171 mm) minimum clear tread depth at a point 12 inches (305 mm) from the narrow edge.',
                'violation_threshold': 6.74,
                'units': 'inches'
            },
            'height': {
                'parameter_name': 'Overall Height',
                'requirement': 'maximum 151 inches without mid-landing',
                'code_section': 'IBC Section 1011.10',
                'code_text': 'Spiral stairways over 151 inches in height require intermediate landings to provide adequate egress and reduce fatigue. The IBC requires landings at intervals that prevent excessive continuous climbing.',
                'violation_threshold': 151.0,
                'units': 'inches'
            },
            'riser_height': {
                'parameter_name': 'Riser Height',
                'requirement': 'maximum 9.5 inches',
                'code_section': 'IBC Section 1011.10',
                'code_text': 'riser height shall not be more than 9 1/2 inches (241 mm).',
                'violation_threshold': 9.5,
                'units': 'inches'
            },
            'headroom': {
                'parameter_name': 'Headroom',
                'requirement': 'minimum 78 inches',
                'code_section': 'IBC Section 1011.10 & 1011.3 Exception 1',
                'code_text': 'The risers shall be sufficient to provide a headroom of 78 inches (1981 mm) minimum... Spiral stairways complying with Section 1011.10 are permitted a 78-inch (1981 mm) headroom clearance.',
                'violation_threshold': 78.0,
                'units': 'inches'
            },
            'handrail_height': {
                'parameter_name': 'Handrail Height',
                'requirement': '34-38 inches above tread nosings',
                'code_section': 'IBC Section 1014.2',
                'code_text': 'Handrail height, measured above stair tread nosings... shall be uniform in height and shall be not less than 34 inches (864 mm) and not more than 38 inches (965 mm).',
                'violation_threshold': {'min': 34.0, 'max': 38.0},
                'units': 'inches'
            },
            'handrail_grip': {
                'parameter_name': 'Handrail Grip Size',
                'requirement': '1.25-2.0 inches diameter (circular)',
                'code_section': 'IBC Section 1014.3',
                'code_text': 'For a circular handrail, the outside diameter must be between 1.25 inches (32 mm) and 2 inches (51 mm). For a non-circular handrail (e.g., aluminum extrusion), it must have a perimeter dimension between 4 inches (102 mm) and 6.25 inches (159 mm) with a maximum cross-section dimension of 2.25 inches (57 mm).',
                'violation_threshold': {'min': 1.25, 'max': 2.0},
                'units': 'inches'
            },
            'guard_height': {
                'parameter_name': 'Guard Height',
                'requirement': 'minimum 42 inches',
                'code_section': 'IBC Section 1015.2',
                'code_text': 'Guards shall be not less than 42 inches (1067 mm) high... measured vertically from the nosing of the treads.',
                'violation_threshold': 42.0,
                'units': 'inches'
            },
            'guard_opening': {
                'parameter_name': 'Guard Opening (4-inch sphere rule)',
                'requirement': 'no opening > 4 inches up to 36 inches height',
                'code_section': 'IBC Section 1015.4',
                'code_text': 'Guards must be constructed so that a 4-inch-diameter sphere cannot pass through any opening up to a height of 36 inches. This is a critical check for the spacing between balusters or panels.',
                'violation_threshold': 4.0,
                'units': 'inches'
            },
            'landing_size': {
                'parameter_name': 'Landing Size',
                'requirement': 'minimum 26 inches width and depth',
                'code_section': 'IBC Section 1011.7',
                'code_text': 'Stairway landings shall... be not less than the required width of the stairway. This means the top landing must be at least 26 inches wide and deep, matching the stair\'s clear width.',
                'violation_threshold': 26.0,
                'units': 'inches'
            }
        }

    def get_code_text_for_parameter(self, parameter_name: str) -> str:
        """
        Get the full IBC code text for a given parameter.

        Args:
            parameter_name: The parameter name (e.g., 'walk_space', 'walkline', 'height')

        Returns:
            Formatted string with code section and full text, or empty string if not found
        """
        if parameter_name not in self.parameter_code_mapping:
            return ""

        code_info = self.parameter_code_mapping[parameter_name]
        return f"{code_info['code_section']}: {code_info['code_text']}"

    def get_violation_info(self, parameter_name: str, current_value: float) -> Dict[str, Any]:
        """
        Get violation information for a parameter.

        Args:
            parameter_name: The parameter name
            current_value: The current parameter value

        Returns:
            Dict with violation status, code text, and violation details
        """
        if parameter_name not in self.parameter_code_mapping:
            return {'is_violation': False, 'code_text': '', 'details': ''}

        code_info = self.parameter_code_mapping[parameter_name]
        threshold = code_info['violation_threshold']

        # Check violation based on threshold type
        is_violation = False
        violation_details = ""

        if isinstance(threshold, dict):  # Range threshold (min/max)
            if current_value < threshold['min'] or current_value > threshold['max']:
                is_violation = True
                violation_details = f"Current: {current_value}{code_info['units']}, Required: {threshold['min']}-{threshold['max']} {code_info['units']}"
        else:  # Single threshold
            if parameter_name in ['walk_space', 'walkline', 'headroom', 'guard_height', 'landing_size']:
                # These require minimum values
                if current_value < threshold:
                    is_violation = True
                    violation_details = f"Current: {current_value}{code_info['units']}, Minimum Required: {threshold} {code_info['units']}"
            elif parameter_name in ['height', 'riser_height', 'guard_opening']:
                # These have maximum limits
                if current_value > threshold:
                    is_violation = True
                    violation_details = f"Current: {current_value}{code_info['units']}, Maximum Allowed: {threshold} {code_info['units']}"

        return {
            'is_violation': is_violation,
            'code_text': self.get_code_text_for_parameter(parameter_name),
            'details': violation_details,
            'parameter_display': code_info['parameter_name'],
            'requirement': code_info['requirement']
        }

    def parse_violation_from_display_text(self, display_text: str) -> str:
        """
        Parse parameter name from UI display text like "❌ Walk Space: 25.7"".

        Args:
            display_text: The display text from the UI

        Returns:
            Parameter name for lookup, or empty string if not recognized
        """
        # Extract parameter name from display text
        text = display_text.strip()

        # Remove status icons and extract parameter name
        if "Walk Space:" in text:
            return 'walk_space'
        elif "Walkline:" in text:
            return 'walkline'
        elif "Height:" in text:
            return 'height'
        elif "Riser:" in text:
            return 'riser_height'
        elif "Headroom:" in text:
            return 'headroom'
        elif "Handrail Height:" in text:
            return 'handrail_height'
        elif "Guard Height:" in text:
            return 'guard_height'
        elif "Guard Opening:" in text or "4-inch sphere" in text:
            return 'guard_opening'
        elif "Landing:" in text:
            return 'landing_size'

        return ""

    def get_all_parameters(self) -> Dict[str, str]:
        """
        Get all available parameters and their display names.

        Returns:
            Dict mapping parameter keys to display names
        """
        return {key: info['parameter_name'] for key, info in self.parameter_code_mapping.items()}