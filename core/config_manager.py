import json
import os
import hashlib
from typing import Dict, Any, Tuple, Optional
from jsonschema import validate, ValidationError, Draft7Validator
from collections import OrderedDict
import time

class ConfigManager:
    """Manages spiral stair configuration with JSON schema validation."""
    
    def __init__(self):
        self.schema = self._get_schema()
        self.config = self._get_default_config()
        self._compiled_validator = Draft7Validator(self.schema)
        self._basic_validator = Draft7Validator(self._get_basic_schema())
        self._validation_cache = OrderedDict()  # LRU cache for validation results
        self._cache_max_size = 100

    def _get_schema(self) -> Dict[str, Any]:
        """Return JSON schema for spiral stair configuration."""
        return {
            "type": "object",
            "properties": {
                "basic_parameters": {
                    "type": "object",
                    "properties": {
                        "center_pole_diameter": {"type": "number", "minimum": 1.0, "maximum": 24.0},
                        "center_pole_extension": {"type": "number", "minimum": 0.0, "maximum": 48.0, "default": 0.0},
                        "overall_height": {"type": "number", "minimum": 60.0, "maximum": 240.0},
                        "outside_diameter": {"type": "number", "minimum": 36.0, "maximum": 144.0},
                        "total_rotation": {"type": "number", "minimum": 90.0, "maximum": 720.0},
                        "direction": {"type": "string", "enum": ["clockwise", "counterclockwise"], "default": "clockwise"},
                        "is_clockwise": {"type": "boolean"},
                        "mid_landing_enabled": {"type": "boolean", "default": False},
                        "mid_landing_tread_index": {"type": "integer", "minimum": -1, "maximum": 50, "default": -1},
                        "mid_landing_position": {"type": "integer", "minimum": 1, "maximum": 50, "default": 8},
                        "keep_original_tread_geometry": {"type": "boolean", "default": False},
                    },
                    "required": ["center_pole_diameter", "overall_height", "outside_diameter", "total_rotation"],
                    "additionalProperties": False,
                },
                "compliance_settings": {
                    "type": "object",
                    "properties": {
                        "ibc_compliance_enabled": {"type": "boolean"},
                        "regional_code": {"type": "string", "enum": ["IBC_2021", "IBC_2018", "IBC_2015", "Custom"], "default": "IBC_2021"},
                    },
                    "additionalProperties": False,
                },
                "component_settings": {
                    "type": "object",
                    "properties": {
                        "center_pole_enabled": {"type": "boolean", "default": True},
                        "treads_enabled": {"type": "boolean", "default": True},
                        "landings_enabled": {"type": "boolean", "default": True},
                    },
                    "additionalProperties": False,
                },
                "post_configuration": {
                    "type": "object",
                    "properties": {
                        "enabled": {"type": "boolean", "default": False},
                        "spacing": {"type": "integer", "minimum": 1, "maximum": 3, "default": 1},
                        "diameter": {"type": "number", "minimum": 0.5, "maximum": 6.0, "default": 2.0},
                        "material": {"type": "string", "enum": ["steel", "aluminum", "wood", "composite"], "default": "steel"},
                        "position": {"type": "string", "enum": ["outer_edge", "mid_tread", "inner_edge"], "default": "outer_edge"},
                    },
                    "additionalProperties": False,
                },
                "handrail_configuration": {
                    "type": "object",
                    "properties": {
                        "enabled": {"type": "boolean", "default": True},
                        "height_above_tread": {"type": "number", "minimum": 30.0, "maximum": 42.0, "default": 36.0},
                        "diameter": {"type": "number", "minimum": 1.25, "maximum": 2.5, "default": 1.75},
                        "material": {"type": "string", "enum": ["steel", "aluminum", "wood", "composite"], "default": "steel"},
                        "continuous": {"type": "boolean", "default": True},
                        "end_treatment": {"type": "string", "enum": ["cap", "return", "extended"], "default": "cap"},
                        "brackets": {
                            "type": "object",
                            "properties": {
                                "enabled": {"type": "boolean", "default": True},
                                "spacing_inches": {"type": "number", "minimum": 12.0, "maximum": 48.0, "default": 24.0},
                                "bracket_type": {"type": "string", "enum": ["post_mount", "wall_mount", "under_mount"], "default": "post_mount"},
                            },
                            "additionalProperties": False,
                        },
                        "custom_offset": {"type": "number", "minimum": -10.0, "maximum": 10.0, "default": 0.0},
                    },
                    "additionalProperties": False,
                },
                "vertical_picket_configuration": {
                    "type": "object",
                    "properties": {
                        "enabled": {"type": "boolean", "default": False},
                        "style": {"type": "string", "enum": ["vertical", "horizontal"], "default": "vertical"},
                        "spacing_inches": {"type": "number", "minimum": 1.0, "maximum": 4.0, "default": 3.5},
                        "material": {"type": "string", "enum": ["aluminum", "steel", "wood", "composite"], "default": "aluminum"},
                        "diameter": {"type": "number", "minimum": 0.375, "maximum": 2.0, "default": 0.75},
                        "quantity": {"type": "integer", "minimum": 1, "maximum": 20, "default": 3},
                        "position": {"type": "string", "enum": ["under_handrail", "outside_diameter", "custom_dimension"], "default": "under_handrail"},
                        "custom_dimension": {"type": "number", "minimum": 0.0, "maximum": 24.0, "default": 0.0},
                        "cross_section": {"type": "string", "enum": ["round", "square", "custom"], "default": "square"},
                        "side_length": {"type": "number", "minimum": 0.25, "maximum": 2.0, "default": 0.75},
                        "custom_specification": {"type": "string", "default": "Custom specification"},
                    },
                    "additionalProperties": False,
                },
                "horizontal_picket_configuration": {
                    "type": "object",
                    "properties": {
                        "enabled": {"type": "boolean", "default": False},
                        "style": {"type": "string", "enum": ["vertical", "horizontal"], "default": "horizontal"},
                        "position": {"type": "string", "enum": ["under_handrail", "outside_diameter", "custom_dimension"], "default": "under_handrail"},
                        "custom_dimension": {"type": "number", "minimum": 0.0, "maximum": 24.0, "default": 0.0},
                        "cross_section": {"type": "string", "enum": ["round", "square", "custom"], "default": "square"},
                        "diameter": {"type": "number", "minimum": 0.375, "maximum": 2.0, "default": 0.75},
                        "side_length": {"type": "number", "minimum": 0.25, "maximum": 2.0, "default": 0.75},
                        "custom_specification": {"type": "string", "default": "Custom specification"},
                        "guard_height": {"type": "number", "minimum": 30.0, "maximum": 60.0, "default": 42.0},
                        "rail_material": {"type": "string", "enum": ["aluminum", "steel", "wood", "composite"], "default": "aluminum"},
                        "rail_profile": {"type": "string", "enum": ["square_1x1", "rectangular_1x2", "round_1", "custom"], "default": "square_1x1"},
                        "rail_levels": {"type": "integer", "minimum": 2, "maximum": 8, "default": 4},
                        "level_distribution": {"type": "string", "enum": ["even", "concentrated_lower", "concentrated_upper", "custom"], "default": "even"},
                        "mounting_system": {"type": "string", "enum": ["bracket_mount", "weld_mount", "clamp_mount"], "default": "bracket_mount"},
                        "bracket_material": {"type": "string", "enum": ["aluminum", "steel", "stainless"], "default": "aluminum"},
                        "connection_type": {"type": "string", "enum": ["post_mount", "direct_tread", "handrail_mount"], "default": "post_mount"},
                        "galvanic_isolation": {"type": "boolean", "default": True},
                        "rail_length_max": {"type": "number", "minimum": 12.0, "maximum": 120.0, "default": 72.0},
                        "deflection_limit": {"type": "number", "minimum": 0.1, "maximum": 1.0, "default": 0.25},
                        "custom_levels": {"type": "array", "items": {"type": "number"}, "default": []},
                    },
                    "additionalProperties": False,
                },
                "advanced_settings": {
                    "type": "object",
                    "properties": {
                        "mock_mode": {"type": "boolean", "default": True},
                        "generation_timeout": {"type": "integer", "minimum": 30, "maximum": 300, "default": 120},
                    },
                    "additionalProperties": False,
                },
            },
            "required": ["basic_parameters"],
            "additionalProperties": True,
        }

    def _get_basic_schema(self) -> Dict[str, Any]:
        """Return schema for basic parameters validation."""
        return {
            "type": "object",
            "properties": {"basic_parameters": self.schema["properties"]["basic_parameters"]},
            "required": ["basic_parameters"],
            "additionalProperties": True,
        }

    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            "basic_parameters": {
                "center_pole_diameter": 5.563,
                "overall_height": 144.0,
                "outside_diameter": 72.0,
                "total_rotation": 450.0,
                "is_clockwise": True,
                "keep_original_tread_geometry": False,
            },
            "compliance_settings": {"ibc_compliance_enabled": True, "regional_code": "IBC_2021"},
            "component_settings": {"center_pole_enabled": True, "treads_enabled": True, "landings_enabled": True},
            "post_configuration": {"enabled": False, "spacing": 1, "diameter": 2.0, "material": "steel", "position": "outer_edge"},
            "handrail_configuration": {
                "enabled": True,
                "height_above_tread": 36.0,
                "diameter": 1.75,
                "material": "steel",
                "continuous": True,
                "end_treatment": "cap",
                "custom_offset": 0.0,
                "brackets": {"enabled": True, "spacing_inches": 24.0, "bracket_type": "post_mount"},
            },
            "vertical_picket_configuration": {
                "enabled": True,
                "style": "vertical",
                "spacing_inches": 3.5,
                "material": "aluminum",
                "diameter": 0.75,
                "quantity": 3,
                "position": "under_handrail",
                "custom_dimension": 0.0,
                "cross_section": "square",
                "side_length": 0.75,
                "custom_specification": "Custom specification",
            },
            "horizontal_picket_configuration": {
                "enabled": False,
                "guard_height": 42.0,
                "rail_material": "aluminum",
                "rail_profile": "square_1x1",
                "rail_levels": 4,
                "level_distribution": "even",
                "mounting_system": "bracket_mount",
                "bracket_material": "aluminum",
                "connection_type": "post_mount",
                "galvanic_isolation": True,
                "rail_length_max": 72.0,
                "deflection_limit": 0.25,
                "custom_levels": [],
            },
            "advanced_settings": {"mock_mode": True, "generation_timeout": 120},
        }

    def _get_config_hash(self, config: Dict[str, Any]) -> str:
        """Generate hash for configuration caching."""
        return hashlib.md5(json.dumps(config, sort_keys=True).encode()).hexdigest()

    def _validate(self, config: Dict[str, Any], fast_mode: bool) -> Tuple[bool, Dict[str, str]]:
        """Validate configuration against schema."""
        config_hash = self._get_config_hash(config)
        cache_key = f"{config_hash}_{fast_mode}"
        
        if cache_key in self._validation_cache:
            return self._validation_cache[cache_key]
        
        if len(self._validation_cache) >= self._cache_max_size:
            self._validation_cache.popitem(last=False)
        
        errors = {}
        try:
            validator = self._basic_validator if fast_mode else self._compiled_validator
            validator.validate(config)
            result = (True, errors)
        except ValidationError as e:
            errors[str(e.schema_path)] = str(e.message)
            result = (False, errors)
        
        self._validation_cache[cache_key] = result
        return result

    def load_config(self, file_path: str) -> Dict[str, Any]:
        """Load and validate configuration from JSON file."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Configuration file not found: {file_path}")
        
        with open(file_path, "r") as f:
            config = json.load(f)
        
        config = self._migrate_legacy_config(config)
        validate(instance=config, schema=self.schema)
        self.config = self._merge_with_defaults(config)
        return self.config

    def save_config(self, config: Dict[str, Any], file_path: str) -> bool:
        """Save configuration to JSON file."""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w") as f:
                json.dump(config, f, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save configuration: {str(e)}")
            return False

    def validate_config(self, config: Optional[Dict[str, Any]] = None, fast_mode: bool = False) -> Tuple[bool, Dict[str, str]]:
        """Validate configuration with optional fast mode."""
        return self._validate(config or self.config, fast_mode)

    def validate_with_performance_metrics(self, config: Optional[Dict[str, Any]] = None) -> Tuple[bool, Dict[str, str], Dict[str, float]]:
        """Validate configuration and return performance metrics."""
        start_time = time.perf_counter()
        result = self._validate(config or self.config, fast_mode=False)
        validation_time = (time.perf_counter() - start_time) * 1000
        return result[0], result[1], {
            "validation_time_ms": validation_time,
            "used_cache": self._get_config_hash(config or self.config) + "_False" in self._validation_cache,
            "cache_size": len(self._validation_cache),
        }

    def get_parameter(self, section: str, key: str) -> Any:
        """Get specific configuration parameter."""
        return self.config.get(section, {}).get(key)

    def set_parameter(self, section: str, key: str, value: Any, skip_full_validation: bool = False) -> bool:
        """Set configuration parameter with validation."""
        if section not in self.config:
            self.config[section] = {}
        
        old_value = self.config[section].get(key)
        self.config[section][key] = value
        
        config_hash = self._get_config_hash(self.config)
        self._validation_cache = OrderedDict((k, v) for k, v in self._validation_cache.items() if not k.startswith(config_hash))
        
        is_valid, _ = self._validate(self.config, skip_full_validation)
        if not is_valid:
            if old_value is not None:
                self.config[section][key] = old_value
            else:
                del self.config[section][key]
            return False
        return True

    def clear_validation_cache(self) -> None:
        """Clear validation cache."""
        self._validation_cache.clear()

    def get_cache_stats(self) -> Dict[str, Any]:
        """Return validation cache statistics."""
        return {
            "cache_size": len(self._validation_cache),
            "max_cache_size": self._cache_max_size,
            "cache_keys": list(self._validation_cache.keys()),
        }

    def get_basic_parameters(self) -> Dict[str, Any]:
        """Return basic parameters for VBA compatibility."""
        return self.config.get("basic_parameters", {})

    def _merge_with_defaults(self, loaded_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge loaded configuration with defaults."""
        result = self._get_default_config()
        for section, values in loaded_config.items():
            if section in result and isinstance(values, dict):
                result[section].update(values)
            else:
                result[section] = values
        return result

    def _migrate_legacy_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate legacy picket configuration to dual-module format."""
        if "picket_configuration" not in config:
            return config
        
        print("Migrating legacy picket configuration...")
        legacy = config["picket_configuration"]
        style = legacy.get("style", "vertical")
        
        vertical_config = {
            "enabled": legacy.get("enabled", False) and style == "vertical",
            "spacing_inches": legacy.get("spacing_inches", 3.5),
            "material": legacy.get("material", "aluminum"),
            "diameter": legacy.get("diameter", 0.75),
            "quantity": legacy.get("quantity", 3),
            "position": legacy.get("position", "outer"),
        }
        
        horizontal_config = {
            "enabled": legacy.get("enabled", False) and style == "horizontal",
            "guard_height": 42.0,
            "rail_material": legacy.get("material", "aluminum"),
            "rail_profile": "square_1x1",
            "rail_levels": 4,
            "level_distribution": "even",
            "mounting_system": "bracket_mount",
            "bracket_material": legacy.get("material", "aluminum"),
            "connection_type": "post_mount",
            "galvanic_isolation": True,
            "rail_length_max": 72.0,
            "deflection_limit": 0.25,
            "custom_levels": [],
        }
        
        config = config.copy()
        del config["picket_configuration"]
        config["vertical_picket_configuration"] = vertical_config
        config["horizontal_picket_configuration"] = horizontal_config
        print(f"Legacy migration complete: Vertical={vertical_config['enabled']}, Horizontal={horizontal_config['enabled']}")
        return config