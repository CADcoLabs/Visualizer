"""
Unified Configuration Manager for Dual-Mode Spiral Stair Application

Provides comprehensive configuration management supporting both AutoCAD Production
and Preview modes with seamless integration and mode-specific settings.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union, List
from dataclasses import dataclass, asdict
from copy import deepcopy

from .config_manager import ConfigManager
from .exceptions import ConfigurationError


@dataclass
class PreviewSettings:
    """Preview mode specific settings."""
    lighting_preset: str = "studio"
    material_preset: str = "brushed_aluminum"
    mesh_tolerance: float = 0.1
    camera_view: str = "isometric"
    render_quality: str = "high"
    auto_rotate: bool = False
    show_grid: bool = True
    show_axes: bool = True
    background_color: str = "white"
    
    def validate(self) -> bool:
        """Validate preview settings."""
        valid_lighting = ["studio", "outdoor", "presentation"]
        valid_materials = ["brushed_aluminum", "anodized_aluminum", "painted_aluminum", 
                          "galvanized_steel", "compliance_indicator"]
        valid_views = ["isometric", "top", "front", "side", "perspective"]
        valid_quality = ["low", "medium", "high", "ultra"]
        
        return (self.lighting_preset in valid_lighting and
                self.material_preset in valid_materials and
                self.camera_view in valid_views and
                self.render_quality in valid_quality and
                0.01 <= self.mesh_tolerance <= 1.0)


@dataclass
class ProductionSettings:
    """Production mode (AutoCAD) specific settings."""
    layer_name: str = "SPIRAL_STAIR"
    drawing_units: str = "inches"
    autocad_version: str = "2025"
    create_dimensions: bool = True
    create_layers: bool = True
    use_existing_layers: bool = False
    coordinate_system: str = "WCS"
    scaling_factor: float = 1.0
    
    def validate(self) -> bool:
        """Validate production settings."""
        valid_units = ["inches", "millimeters", "centimeters"]
        valid_versions = ["2020", "2021", "2022", "2023", "2024", "2025"]
        valid_cs = ["WCS", "UCS"]
        
        return (self.drawing_units in valid_units and
                self.autocad_version in valid_versions and
                self.coordinate_system in valid_cs and
                self.scaling_factor > 0)


@dataclass
class UISettings:
    """UI settings common to both modes."""
    window_width: int = 1200
    window_height: int = 800
    splitter_sizes: List[int] = None
    recent_files: List[str] = None
    auto_save: bool = True
    auto_save_interval: int = 300  # seconds
    show_tips: bool = True
    theme: str = "default"
    
    def __post_init__(self):
        """Initialize default values."""
        if self.splitter_sizes is None:
            self.splitter_sizes = [300, 900]
        if self.recent_files is None:
            self.recent_files = []
    
    def validate(self) -> bool:
        """Validate UI settings."""
        return (self.window_width > 0 and self.window_height > 0 and
                len(self.splitter_sizes) == 2 and
                self.auto_save_interval > 0)


class UnifiedConfigManager:
    """
    Unified configuration manager for dual-mode spiral stair application.
    
    Manages configuration for both production and preview modes with
    shared settings and mode-specific configurations.
    """
    
    def __init__(self, config_dir: Optional[Path] = None):
        """
        Initialize the unified configuration manager.
        
        Args:
            config_dir: Configuration directory path (defaults to project/config)
        """
        self.logger = logging.getLogger(__name__)
        
        if config_dir is None:
            config_dir = Path(__file__).parent.parent / "config"
        
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(exist_ok=True)
        
        self.default_config_file = self.config_dir / "default_config.json"
        self.user_config_file = self.config_dir / "user_config.json"
        self.recent_configs_file = self.config_dir / "recent_configs.json"
        
        # Initialize base config manager
        self.base_config_manager = ConfigManager()
        
        # Load configurations
        self.default_config = self._load_default_config()
        self.user_config = self._load_user_config()
        self.recent_configs = self._load_recent_configs()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration."""
        if self.default_config_file.exists():
            try:
                with open(self.default_config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Failed to load default config: {e}")
        
        # Create comprehensive default configuration
        return self._create_default_config()
    
    def _load_user_config(self) -> Dict[str, Any]:
        """Load user configuration."""
        if self.user_config_file.exists():
            try:
                with open(self.user_config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Failed to load user config: {e}")
        
        return {}
    
    def _load_recent_configs(self) -> List[Dict[str, Any]]:
        """Load recent configurations."""
        if self.recent_configs_file.exists():
            try:
                with open(self.recent_configs_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Failed to load recent configs: {e}")
        
        return []
    
    def _create_default_config(self) -> Dict[str, Any]:
        """Create comprehensive default configuration."""
        # Get base configuration from existing manager
        base_config = self.base_config_manager.config  # Use the actual config attribute
        
        # Add unified configuration structure
        unified_config = {
            "metadata": {
                "version": "1.0",
                "created_by": "UnifiedConfigManager",
                "last_modified": "",
                "description": "Unified configuration for dual-mode spiral stair application"
            },
            "basic_parameters": base_config.get("basic_parameters", {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            }),
            "component_parameters": base_config.get("component_parameters", {
                "center_pole": {
                    "diameter": 6.0,
                    "height": 120.0
                },
                "treads": {
                    "width": 30.0,
                    "thickness": 0.25,
                    "nosing": 1.0
                },
                "handrail": {
                    "diameter": 1.5,
                    "height": 36.0,
                    "extensions": 12.0
                },
                "pickets": {
                    "diameter": 0.75,
                    "spacing": 4.0,
                    "height": 36.0
                }
            }),
            "preview_settings": asdict(PreviewSettings()),
            "production_settings": asdict(ProductionSettings()),
            "ui_settings": asdict(UISettings()),
            "generation_flags": {
                "generate_center_pole": True,
                "generate_treads": True,
                "generate_handrail": True,
                "generate_pickets": True,
                "generate_landing": False,
                "generate_compliance_indicators": False
            },
            "advanced_settings": {
                "helix_resolution": 100,
                "mesh_quality": "high",
                "performance_mode": False,
                "debug_mode": False,
                "logging_level": "INFO"
            }
        }
        
        # Save default configuration
        self.save_default_config(unified_config)
        
        return unified_config
    
    def get_config(self, mode: str = "preview", include_user_overrides: bool = True) -> Dict[str, Any]:
        """
        Get configuration for specified mode.
        
        Args:
            mode: Operation mode ("preview", "production", or "dual")
            include_user_overrides: Whether to include user configuration overrides
            
        Returns:
            Complete configuration dictionary
        """
        # Start with default configuration
        config = deepcopy(self.default_config)
        
        # Apply user overrides if requested
        if include_user_overrides:
            config = self._merge_configs(config, self.user_config)
        
        # Add mode-specific metadata
        config["metadata"]["current_mode"] = mode
        config["metadata"]["config_source"] = "unified_config_manager"
        
        # Filter configuration based on mode
        if mode == "preview":
            # Remove production-specific settings for preview mode
            config.pop("production_settings", None)
        elif mode == "production":
            # Remove preview-specific settings for production mode
            config.pop("preview_settings", None)
        # For dual mode, keep both
        
        return config
    
    def save_config(self, config: Dict[str, Any], is_user_config: bool = False) -> bool:
        """
        Save configuration to file.
        
        Args:
            config: Configuration dictionary to save
            is_user_config: Whether to save as user configuration
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Update metadata
            if "metadata" not in config:
                config["metadata"] = {}
            
            config["metadata"]["last_modified"] = str(Path(__file__).stat().st_mtime)
            
            if is_user_config:
                file_path = self.user_config_file
                self.user_config = config
            else:
                file_path = self.default_config_file
                self.default_config = config
            
            with open(file_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            self.logger.info(f"Configuration saved to {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save configuration: {e}")
            return False
    
    def save_default_config(self, config: Dict[str, Any]) -> bool:
        """Save default configuration."""
        return self.save_config(config, is_user_config=False)
    
    def save_user_config(self, config: Dict[str, Any]) -> bool:
        """Save user configuration."""
        return self.save_config(config, is_user_config=True)
    
    def add_recent_config(self, config: Dict[str, Any], max_recent: int = 10) -> None:
        """
        Add configuration to recent configurations list.
        
        Args:
            config: Configuration to add
            max_recent: Maximum number of recent configurations to keep
        """
        # Create recent config entry
        recent_entry = {
            "name": config.get("metadata", {}).get("name", "Unnamed Configuration"),
            "mode": config.get("metadata", {}).get("current_mode", "unknown"),
            "timestamp": str(Path(__file__).stat().st_mtime),
            "config": config
        }
        
        # Add to beginning of list
        self.recent_configs.insert(0, recent_entry)
        
        # Remove duplicates
        self.recent_configs = [entry for i, entry in enumerate(self.recent_configs) 
                              if entry not in self.recent_configs[:i]]
        
        # Limit to max_recent
        self.recent_configs = self.recent_configs[:max_recent]
        
        # Save recent configurations
        self._save_recent_configs()
    
    def _save_recent_configs(self) -> None:
        """Save recent configurations to file."""
        try:
            with open(self.recent_configs_file, 'w') as f:
                json.dump(self.recent_configs, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save recent configurations: {e}")
    
    def get_recent_configs(self, mode: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get recent configurations.
        
        Args:
            mode: Optional mode filter ("preview", "production", or None for all)
            
        Returns:
            List of recent configurations
        """
        if mode is None:
            return self.recent_configs
        
        return [config for config in self.recent_configs 
                if config.get("mode") == mode]
    
    def validate_config(self, config: Dict[str, Any]) -> tuple[bool, List[str]]:
        """
        Validate configuration.
        
        Args:
            config: Configuration to validate
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Validate basic parameters
        basic_params = config.get("basic_parameters", {})
        if "outside_diameter" in basic_params:
            if not (24 <= basic_params["outside_diameter"] <= 240):
                errors.append("Outside diameter must be between 24 and 240 inches")
        
        if "tread_count" in basic_params:
            if not (8 <= basic_params["tread_count"] <= 50):
                errors.append("Tread count must be between 8 and 50")
        
        if "overall_height" in basic_params:
            if not (48 <= basic_params["overall_height"] <= 480):
                errors.append("Overall height must be between 48 and 480 inches")
        
        # Validate preview settings
        if "preview_settings" in config:
            preview_settings = PreviewSettings(**config["preview_settings"])
            if not preview_settings.validate():
                errors.append("Invalid preview settings")
        
        # Validate production settings
        if "production_settings" in config:
            production_settings = ProductionSettings(**config["production_settings"])
            if not production_settings.validate():
                errors.append("Invalid production settings")
        
        # Validate UI settings
        if "ui_settings" in config:
            ui_settings = UISettings(**config["ui_settings"])
            if not ui_settings.validate():
                errors.append("Invalid UI settings")
        
        return len(errors) == 0, errors
    
    def _merge_configs(self, base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge two configuration dictionaries.
        
        Args:
            base: Base configuration
            override: Override configuration
            
        Returns:
            Merged configuration
        """
        result = deepcopy(base)
        
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_configs(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def export_config(self, config: Dict[str, Any], file_path: Path) -> bool:
        """
        Export configuration to file.
        
        Args:
            config: Configuration to export
            file_path: Output file path
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(file_path, 'w') as f:
                json.dump(config, f, indent=2)
            
            self.logger.info(f"Configuration exported to {file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to export configuration: {e}")
            return False
    
    def import_config(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        Import configuration from file.
        
        Args:
            file_path: Configuration file path
            
        Returns:
            Imported configuration or None if failed
        """
        try:
            with open(file_path, 'r') as f:
                config = json.load(f)
            
            # Validate configuration
            is_valid, errors = self.validate_config(config)
            if not is_valid:
                self.logger.error(f"Invalid configuration: {errors}")
                return None
            
            self.logger.info(f"Configuration imported from {file_path}")
            return config
            
        except Exception as e:
            self.logger.error(f"Failed to import configuration: {e}")
            return None
    
    def get_config_schema(self) -> Dict[str, Any]:
        """
        Get configuration schema for validation and UI generation.
        
        Returns:
            Configuration schema dictionary
        """
        return {
            "basic_parameters": {
                "outside_diameter": {"type": "float", "min": 24, "max": 240, "default": 72.0},
                "tread_count": {"type": "int", "min": 8, "max": 50, "default": 12},
                "overall_height": {"type": "float", "min": 48, "max": 480, "default": 120.0},
                "total_rotation": {"type": "float", "min": 90, "max": 720, "default": 360.0}
            },
            "preview_settings": {
                "lighting_preset": {"type": "enum", "values": ["studio", "outdoor", "presentation"], "default": "studio"},
                "material_preset": {"type": "enum", "values": ["brushed_aluminum", "anodized_aluminum", "painted_aluminum", "galvanized_steel"], "default": "brushed_aluminum"},
                "mesh_tolerance": {"type": "float", "min": 0.01, "max": 1.0, "default": 0.1},
                "camera_view": {"type": "enum", "values": ["isometric", "top", "front", "side", "perspective"], "default": "isometric"},
                "render_quality": {"type": "enum", "values": ["low", "medium", "high", "ultra"], "default": "high"}
            },
            "production_settings": {
                "layer_name": {"type": "string", "default": "SPIRAL_STAIR"},
                "drawing_units": {"type": "enum", "values": ["inches", "millimeters", "centimeters"], "default": "inches"},
                "autocad_version": {"type": "enum", "values": ["2020", "2021", "2022", "2023", "2024", "2025"], "default": "2025"},
                "create_dimensions": {"type": "bool", "default": True},
                "create_layers": {"type": "bool", "default": True}
            },
            "ui_settings": {
                "window_width": {"type": "int", "min": 800, "max": 2560, "default": 1200},
                "window_height": {"type": "int", "min": 600, "max": 1440, "default": 800},
                "auto_save": {"type": "bool", "default": True},
                "show_tips": {"type": "bool", "default": True},
                "theme": {"type": "string", "default": "default"}
            }
        }
