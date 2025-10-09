"""
Base component class for all stair components following the Master Orchestrator Pattern.
All stair component modules inherit from this base class.
"""

import os
import re
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Set


class BaseStairComponent(ABC):
    """
    Abstract base class for all stair components.

    Provides common interface and error handling patterns for:
    - Center pole
    - Treads
    - Landings
    - Pickets (future)
    - Handrails (future)
    - Posts (future)
    """

    def __init__(self, name: str):
        """
        Initialize base component.

        Args:
            name: Component name for logging and error reporting
        """
        self.name = name
        self.is_generated = False
        self.last_error = None
        
        # Initialize logger for this component
        self.logger = logging.getLogger(f"modules.{name.lower()}_module")
        
        # Security configuration constants
        self._MAX_STRING_LENGTH = 1000  # Maximum length for configuration strings
        self._VALID_ENV_VALUES = {
            'AUTOCAD_MOCK_MODE': {'true', 'false', '1', '0'}
        }
        self._DANGEROUS_CONFIG_KEYS = {
            '__class__', '__bases__', '__dict__', '__module__', '__name__',
            'exec', 'eval', 'import', '__import__', 'open', 'file',
            'compile', 'execfile', 'reload', '__builtins__', 'globals',
            'locals', 'vars', 'dir', 'delattr', 'getattr', 'setattr',
            'hasattr', 'callable'
        }

    @abstractmethod
    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate component-specific parameters.

        Args:
            config: Configuration dictionary containing all parameters

        Returns:
            bool: True if parameters are valid, False otherwise

        Raises:
            ValueError: If parameters are invalid with descriptive message
        """
        pass

    @abstractmethod
    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        Generate AutoCAD geometry for this component.

        Args:
            autocad_interface: AutoCAD COM interface wrapper
            config: Validated configuration parameters

        Returns:
            bool: True if generation successful, False otherwise

        Raises:
            Exception: Component-specific generation errors
        """
        pass

    @abstractmethod
    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters for this component.

        Returns:
            List[str]: Required parameter names
        """
        pass

    def cleanup(self, autocad_interface) -> None:
        """
        Cleanup any partial geometry if generation fails.
        Base implementation - override if component needs specific cleanup.

        Args:
            autocad_interface: AutoCAD COM interface wrapper
        """
        # Base cleanup - components can override for specific cleanup
        if hasattr(self, "_created_entities"):
            # TODO: Implement entity cleanup through AutoCAD interface
            pass

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status for debugging and monitoring.

        Returns:
            Dict with component status information
        """
        return {
            "name": self.name,
            "is_generated": self.is_generated,
            "last_error": str(self.last_error) if self.last_error else None,
        }

    def _validate_environment_security(self) -> None:
        """
        Validate environment variables for security compliance.
        
        Raises:
            ValueError: If environment variables contain invalid or potentially dangerous values
        """
        for env_var, valid_values in self._VALID_ENV_VALUES.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                env_value_lower = env_value.lower()
                if env_value_lower not in valid_values:
                    raise ValueError(
                        f"Security validation failed: Environment variable '{env_var}' "
                        f"has invalid value '{env_value}'. Valid values are: {sorted(valid_values)}"
                    )

    def _validate_string_length(self, value: Any, key_path: str) -> None:
        """
        Validate string length for security compliance.
        
        Args:
            value: Value to validate
            key_path: Configuration key path for error reporting
            
        Raises:
            ValueError: If string exceeds maximum allowed length
        """
        if isinstance(value, str) and len(value) > self._MAX_STRING_LENGTH:
            raise ValueError(
                f"Security validation failed: Configuration value at '{key_path}' "
                f"exceeds maximum length limit of {self._MAX_STRING_LENGTH} characters "
                f"(actual length: {len(value)}). This may indicate a security threat."
            )

    def _validate_configuration_injection(self, config: Dict[str, Any], path: str = "") -> None:
        """
        Validate configuration dictionary against injection attacks.
        
        Args:
            config: Configuration dictionary to validate
            path: Current path in the configuration for error reporting
            
        Raises:
            ValueError: If dangerous configuration keys are detected
        """
        if not isinstance(config, dict):
            return
            
        for key, value in config.items():
            current_path = f"{path}.{key}" if path else key
            
            # Check for dangerous keys
            if key in self._DANGEROUS_CONFIG_KEYS:
                raise ValueError(
                    f"Security validation failed: Dangerous configuration key '{key}' "
                    f"detected at path '{current_path}'. This key is blocked for security reasons."
                )
            
            # Validate string length
            self._validate_string_length(value, current_path)
            
            # Recursively validate nested dictionaries
            if isinstance(value, dict):
                self._validate_configuration_injection(value, current_path)
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    if isinstance(item, dict):
                        self._validate_configuration_injection(item, f"{current_path}[{i}]")
                    elif isinstance(item, str):
                        self._validate_string_length(item, f"{current_path}[{i}]")

    def _sanitize_path(self, path: str) -> str:
        """
        Sanitize file paths to prevent path traversal attacks.
        
        Args:
            path: File path to sanitize
            
        Returns:
            str: Sanitized path with dangerous sequences removed
        """
        if not isinstance(path, str):
            return path
            
        # Remove path traversal sequences
        sanitized = path.replace('..', '').replace('//', '/').replace('\\\\', '\\')
        
        # Remove dangerous path patterns
        dangerous_patterns = [
            r'(?i)\\\\[^\\]+\\',  # UNC paths
            r'(?i)^[a-z]:\\windows\\',  # Windows system paths
            r'(?i)^/etc/',  # Unix system paths
            r'(?i)^/bin/',  # Unix binary paths
            r'(?i)^/usr/',  # Unix user paths
            r'(?i)^/var/',  # Unix variable paths
        ]
        
        for pattern in dangerous_patterns:
            sanitized = re.sub(pattern, '', sanitized)
        
        return sanitized

    def _validate_configuration_security(self, config: Dict[str, Any]) -> None:
        """
        Comprehensive security validation of configuration parameters.
        
        This method should be called by all component implementations before 
        processing configuration parameters.
        
        Args:
            config: Configuration dictionary to validate
            
        Raises:
            ValueError: If security validation fails
        """
        # Validate environment variables
        self._validate_environment_security()
        
        # Validate against configuration injection
        self._validate_configuration_injection(config)
        
        # Sanitize any file paths in the configuration
        self._sanitize_configuration_paths(config)

    def _sanitize_configuration_paths(self, config: Dict[str, Any]) -> None:
        """
        Sanitize file paths in configuration to prevent path traversal.
        
        Args:
            config: Configuration dictionary (modified in-place)
        """
        path_keys = ['file_path', 'path', 'filename', 'directory', 'folder']
        
        def sanitize_recursive(obj: Any, parent_key: str = "") -> None:
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key.lower() in path_keys or 'path' in key.lower():
                        if isinstance(value, str):
                            obj[key] = self._sanitize_path(value)
                    elif isinstance(value, (dict, list)):
                        sanitize_recursive(value, key)
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    if isinstance(item, (dict, list)):
                        sanitize_recursive(item, f"{parent_key}[{i}]")
        
        sanitize_recursive(config)
