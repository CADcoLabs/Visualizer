"""
Parameter validation utilities extracted from UI components.
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QValidator, QDoubleValidator, QIntValidator


class ExtensionValidator(QValidator):
    """Custom validator for center pole extension values (1-220 inches)."""

    def __init__(self, parent=None):
        super().__init__(parent)

    def validate(self, text, pos):
        """Validate extension input allowing partial entries during typing."""
        if not text:
            return QValidator.State.Intermediate, text, pos

        # Allow decimal point and digits
        if text in ['.', '-', '+']:
            return QValidator.State.Intermediate, text, pos

        try:
            value = float(text)
            if 1.0 <= value <= 220.0:
                return QValidator.State.Acceptable, text, pos
            elif 0 <= value < 1.0:
                return QValidator.State.Intermediate, text, pos
            else:
                return QValidator.State.Invalid, text, pos
        except ValueError:
            # Allow partial numeric entry (e.g., "1.", "12", etc.)
            if all(c.isdigit() or c in '.+-' for c in text):
                return QValidator.State.Intermediate, text, pos
            return QValidator.State.Invalid, text, pos


class ParameterValidator:
    """Static validation utilities for UI parameters."""

    @staticmethod
    def create_diameter_validator(min_diameter=36.0, max_diameter=144.0):
        """Create a double validator for diameter input."""
        validator = QDoubleValidator(min_diameter, max_diameter, 2)
        validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        return validator

    @staticmethod
    def create_height_validator(min_height=24.0, max_height=240.0):
        """Create a double validator for height input."""
        validator = QDoubleValidator(min_height, max_height, 2)
        validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        return validator

    @staticmethod
    def create_rotation_validator(min_rotation=90.0, max_rotation=720.0):
        """Create a double validator for rotation input."""
        validator = QDoubleValidator(min_rotation, max_rotation, 1)
        validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        return validator

    @staticmethod
    def create_mid_landing_validator(min_position=1, max_position=20):
        """Create an integer validator for mid-landing position."""
        return QIntValidator(min_position, max_position)

    @staticmethod
    def validate_basic_parameters(height, outside_diameter, rotation, center_pole, extension_enabled=False, extension_value=None):
        """Validate basic parameters with comprehensive checks."""
        errors = []

        # Validate positive values
        if height <= 0:
            errors.append("Height must be positive")
        if outside_diameter <= 0:
            errors.append("Outside diameter must be positive")
        if rotation <= 0:
            errors.append("Rotation must be positive")
        if center_pole <= 0:
            errors.append("Center pole diameter must be positive")

        # Validate geometric constraints
        if center_pole >= outside_diameter:
            errors.append("Center pole must be smaller than outside diameter")

        # Validate extension if enabled
        if extension_enabled:
            if not extension_value or not str(extension_value).strip():
                errors.append("Extension value required when 'Extend Center Pole' is checked")
            else:
                try:
                    extension = float(str(extension_value).strip())
                    if extension < 1.0:
                        errors.append("Extension must be at least 1 inch")
                    if extension > 220.0:
                        errors.append("Extension cannot exceed 220 inches")
                    if extension != round(extension, 3):
                        errors.append("Extension precision limited to 3 decimal places")
                except ValueError:
                    errors.append("Extension must be a valid number")

        return errors

    @staticmethod
    def validate_center_pole_extension(value):
        """Validate center pole extension value specifically."""
        if not value or not str(value).strip():
            return False, "Extension value required"

        try:
            extension = float(str(value).strip())
            if 1.0 <= extension <= 220.0:
                return True, ""
            elif extension < 1.0:
                return False, "Extension must be at least 1 inch"
            else:
                return False, "Extension cannot exceed 220 inches"
        except ValueError:
            return False, "Extension must be a valid number"

    @staticmethod
    def format_validation_errors(errors):
        """Format validation errors for display."""
        if not errors:
            return "Valid"

        return "; ".join(errors)

    @staticmethod
    def is_valid_configuration(errors):
        """Check if configuration is valid based on errors list."""
        return len(errors) == 0