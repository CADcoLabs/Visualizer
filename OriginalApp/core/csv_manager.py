"""
CSV Import/Export Manager for Spiral Stair Creator

Handles CSV operations for parameter exchange between app instances and
development workflow support. Follows modular independence pattern.

Key Features:
- App parameter format export/import
- Desktop default file location
- Validation with graceful unknown parameter handling
- Mock/Real mode compatibility
"""

import os
import csv
import logging
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path

from .logging_config import get_logger
from .exceptions import SpiralStairException


class CSVManagerError(SpiralStairException):
    """Raised when CSV operations fail."""
    pass


class CSVManager:
    """
    Manages CSV import/export operations for Spiral Stair Creator.

    Handles App parameter format with Desktop default location and
    graceful handling of unknown parameters during import.
    """

    def __init__(self):
        self.logger = get_logger(__name__)
        self._desktop_path = self._get_desktop_path()

    def _get_desktop_path(self) -> str:
        """Get user's Desktop path for default CSV file location."""
        try:
            # Windows Desktop path
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            if os.path.exists(desktop):
                return desktop

            # Fallback to user home directory
            return os.path.expanduser("~")

        except Exception as e:
            self.logger.warning(f"Could not determine Desktop path: {e}")
            return os.getcwd()

    def get_default_export_path(self, filename: str = "spiral_stair_config.csv") -> str:
        """Get default export path on Desktop."""
        return os.path.join(self._desktop_path, filename)

    def export_app_parameters(self, config: Dict[str, Any], file_path: str) -> bool:
        """
        Export app parameters to CSV in App format.

        Args:
            config: Configuration dictionary from UI tabs
            file_path: Target CSV file path

        Returns:
            bool: True if export successful

        Raises:
            CSVManagerError: If export fails
        """
        try:
            self.logger.info(f"Exporting app parameters to: {file_path}")

            # Flatten nested config structure for CSV
            flattened_params = self._flatten_config(config)

            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)

                # Write header
                writer.writerow(['Parameter', 'Value', 'Type', 'Description'])

                # Write parameter rows
                for param_name, param_data in flattened_params.items():
                    writer.writerow([
                        param_name,
                        param_data['value'],
                        param_data['type'],
                        param_data.get('description', 'User parameter')
                    ])

            self.logger.info(f"Successfully exported {len(flattened_params)} parameters")
            return True

        except Exception as e:
            error_msg = f"Failed to export parameters: {e}"
            self.logger.error(error_msg)
            raise CSVManagerError(error_msg) from e

    def import_app_parameters(self, file_path: str) -> Tuple[Dict[str, Any], List[str]]:
        """
        Import app parameters from CSV in App format.

        Args:
            file_path: Source CSV file path

        Returns:
            Tuple[Dict[str, Any], List[str]]: (config_dict, warnings)

        Raises:
            CSVManagerError: If import fails
        """
        try:
            self.logger.info(f"Importing app parameters from: {file_path}")

            if not os.path.exists(file_path):
                raise CSVManagerError(f"File not found: {file_path}")

            imported_params = {}
            warnings = []
            known_parameters = self._get_known_parameters()

            with open(file_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    param_name = row.get('Parameter', '').strip()
                    param_value = row.get('Value', '').strip()
                    param_type = row.get('Type', 'string').strip()

                    if not param_name:
                        continue

                    # Check if parameter is known to our app
                    if param_name not in known_parameters:
                        warnings.append(f"Unknown parameter ignored: {param_name}")
                        continue

                    # Convert value to appropriate type
                    try:
                        converted_value = self._convert_value(param_value, param_type)
                        imported_params[param_name] = converted_value

                    except ValueError as ve:
                        warnings.append(f"Invalid value for {param_name}: {param_value} ({ve})")
                        continue

            # Reconstruct nested config structure
            config = self._reconstruct_config(imported_params)

            self.logger.info(f"Successfully imported {len(imported_params)} parameters with {len(warnings)} warnings")
            return config, warnings

        except Exception as e:
            error_msg = f"Failed to import parameters: {e}"
            self.logger.error(error_msg)
            raise CSVManagerError(error_msg) from e

    def _flatten_config(self, config: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        Flatten nested config structure for CSV export.

        Converts nested dict to flat parameter names with metadata.
        """
        flattened = {}

        for section_name, section_data in config.items():
            if isinstance(section_data, dict):
                for param_name, param_value in section_data.items():
                    flat_key = f"{section_name}.{param_name}"
                    flattened[flat_key] = {
                        'value': param_value,
                        'type': self._get_value_type(param_value),
                        'description': f"Parameter from {section_name} section"
                    }
            else:
                # Top-level parameter
                flattened[section_name] = {
                    'value': section_data,
                    'type': self._get_value_type(section_data),
                    'description': f"Top-level parameter"
                }

        return flattened

    def _reconstruct_config(self, flattened_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reconstruct nested config structure from flattened parameters.
        """
        config = {}

        for param_name, param_value in flattened_params.items():
            if '.' in param_name:
                # Nested parameter
                section_name, field_name = param_name.split('.', 1)
                if section_name not in config:
                    config[section_name] = {}
                config[section_name][field_name] = param_value
            else:
                # Top-level parameter
                config[param_name] = param_value

        return config

    def _get_value_type(self, value: Any) -> str:
        """Get string representation of value type."""
        if isinstance(value, bool):
            return 'boolean'
        elif isinstance(value, int):
            return 'integer'
        elif isinstance(value, float):
            return 'float'
        elif isinstance(value, str):
            return 'string'
        else:
            return 'string'

    def _convert_value(self, value_str: str, value_type: str) -> Any:
        """
        Convert string value to appropriate Python type.

        Raises ValueError if conversion fails.
        """
        if value_type == 'boolean':
            if value_str.lower() in ('true', '1', 'yes', 'on'):
                return True
            elif value_str.lower() in ('false', '0', 'no', 'off'):
                return False
            else:
                raise ValueError(f"Invalid boolean value: {value_str}")

        elif value_type == 'integer':
            return int(value_str)

        elif value_type == 'float':
            return float(value_str)

        else:  # string or unknown
            return value_str

    def _get_known_parameters(self) -> set:
        """
        Get set of known parameter names that our app recognizes.

        This prevents import errors from unknown parameters while allowing
        the app to use what it knows and disregard the rest.
        """
        # Known parameters from UI tabs - expand as needed
        return {
            # Basic Parameters
            'basic_parameters.center_pole_diameter',
            'basic_parameters.overall_height',
            'basic_parameters.outside_diameter',
            'basic_parameters.total_rotation',
            'basic_parameters.starting_angle',
            'basic_parameters.tread_width',
            'basic_parameters.enable_mid_landing',
            'basic_parameters.mid_landing_height',

            # Component Settings
            'component_settings.treads_enabled',
            'component_settings.landing_enabled',
            'component_settings.handrails_enabled',
            'component_settings.pickets_enabled',
            'component_settings.posts_enabled',

            # Picket Parameters
            'picket_configuration.vertical_picket_spacing',
            'picket_configuration.horizontal_pickets_enabled',
            'picket_configuration.picket_material',

            # Handrail Parameters
            'handrail_configuration.handrail_height',
            'handrail_configuration.handrail_diameter',
            'handrail_configuration.support_posts_enabled',

            # Advanced Settings
            'advanced_settings.mock_mode',
            'advanced_settings.generation_timeout',
            'advanced_settings.debug_mode',
        }

    def validate_csv_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """
        Validate CSV file format and content.

        Args:
            file_path: Path to CSV file

        Returns:
            Tuple[bool, List[str]]: (is_valid, error_messages)
        """
        errors = []

        try:
            if not os.path.exists(file_path):
                errors.append("File does not exist")
                return False, errors

            with open(file_path, 'r', encoding='utf-8') as csvfile:
                # Check if file is readable as CSV
                sample = csvfile.read(1024)
                csvfile.seek(0)

                sniffer = csv.Sniffer()
                if not sniffer.has_header(sample):
                    errors.append("CSV file appears to lack proper header row")

                reader = csv.DictReader(csvfile)
                required_columns = {'Parameter', 'Value'}

                if not required_columns.issubset(set(reader.fieldnames or [])):
                    missing = required_columns - set(reader.fieldnames or [])
                    errors.append(f"Missing required columns: {missing}")

                # Check for at least one valid row
                row_count = sum(1 for row in reader if row.get('Parameter', '').strip())
                if row_count == 0:
                    errors.append("No valid parameter rows found")

            return len(errors) == 0, errors

        except Exception as e:
            errors.append(f"File validation error: {e}")
            return False, errors