"""
Master Orchestrator for Spiral Stair Component Generation.

Coordinates stair component generation with dependency resolution, progress tracking,
and error handling, replacing the MockOrchestrator with full functionality.
"""

import os
import time
from typing import Dict, Any, List, Optional, Callable, Tuple
from enum import Enum
from concurrent.futures import ThreadPoolExecutor
import threading

from .base_component import BaseStairComponent
from .config_manager import ConfigManager
from .autocad_interface import AutoCADInterface, create_autocad_interface
from .logging_config import get_logger
from .exceptions import (
    SpiralStairException, 
    ComponentNotFoundError, 
    GenerationError, 
    ConfigurationError,
    AutoCADConnectionError,
    handle_exception_chain
)

# Math import for calculations
import math

class ComponentStatus(Enum):
    """Status enumeration for component generation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"

class GenerationPhase(Enum):
    """Generation phases for progress tracking."""
    INITIALIZATION = "initialization"
    VALIDATION = "validation"
    AUTOCAD_CONNECTION = "autocad_connection"
    COMPONENT_GENERATION = "component_generation"
    CLEANUP = "cleanup"
    COMPLETED = "completed"
    FAILED = "failed"

class ComponentInfo:
    """Information about a registered component."""
    def __init__(self, name: str, component_class: type, dependencies: List[str] = None,
                 config_key: str = None, required: bool = True):
        self.name = name
        self.component_class = component_class
        self.dependencies = dependencies or []
        self.config_key = config_key
        self.required = required
        self.status = ComponentStatus.PENDING
        self.instance: Optional[BaseStairComponent] = None
        self.error: Optional[Exception] = None
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None

    def is_enabled(self, config: Dict[str, Any]) -> bool:
        """Check if component is enabled in configuration."""
        if not self.config_key:
            return True
        keys = self.config_key.split('.')
        current = config
        for key in keys:
            if not isinstance(current, dict) or key not in current:
                return self.required
            current = current[key]
        return bool(current)

    def get_duration(self) -> Optional[float]:
        """Get component generation duration in seconds."""
        return self.end_time - self.start_time if self.start_time and self.end_time else None

class PostsComponentInfo(ComponentInfo):
    """Component info for Posts, enabled only with horizontal pickets."""
    def is_enabled(self, config: Dict[str, Any]) -> bool:
        if not config.get('horizontal_picket_configuration', {}).get('enabled', False):
            return False
        return super().is_enabled(config)

class StandardHandrailComponentInfo(ComponentInfo):
    """Component info for Standard Handrail, enabled when handrail is ON and mid-landing is OFF."""
    def is_enabled(self, config: Dict[str, Any]) -> bool:
        # Check if handrail is enabled
        if not super().is_enabled(config):
            return False
        # Only enable if mid-landing is NOT enabled
        mid_landing_enabled = config.get('basic_parameters', {}).get('mid_landing_enabled', False)
        return not mid_landing_enabled

class MidLandingHandrailComponentInfo(ComponentInfo):
    """Component info for Mid-Landing Handrail, enabled when BOTH handrail and mid-landing are ON."""
    def is_enabled(self, config: Dict[str, Any]) -> bool:
        # Check if handrail is enabled
        if not super().is_enabled(config):
            return False
        # Only enable if mid-landing is also enabled
        mid_landing_enabled = config.get('basic_parameters', {}).get('mid_landing_enabled', False)
        return mid_landing_enabled

class MasterStairOrchestrator:
    """Coordinates spiral stair component generation with dependency resolution and error handling."""
    def __init__(self, config_manager: Optional[ConfigManager] = None):
        self.logger = get_logger(__name__)
        self.config_manager = config_manager or ConfigManager()
        self.autocad_interface: Optional[AutoCADInterface] = None
        self.components: Dict[str, ComponentInfo] = {}
        self.generation_order: List[str] = []
        self.current_phase = GenerationPhase.INITIALIZATION
        self.is_generating = False
        self.generation_cancelled = False
        self.total_progress = 0.0
        self.generation_stats = {
            'start_time': None, 'end_time': None, 'total_components': 0,
            'successful_components': 0, 'failed_components': 0, 'skipped_components': 0
        }
        self.progress_callback: Optional[Callable[[float], None]] = None
        self.status_callback: Optional[Callable[[str], None]] = None
        self.log_callback: Optional[Callable[[str], None]] = None
        self.logger.info("Master Stair Orchestrator initialized")
        self._register_components()

    def _register_components(self):
        """Register stair components with dependencies in a fixed order."""
        from modules.center_pole_module import CenterPoleModule
        from modules.tread_module import TreadModule
        from modules.landing_module import LandingModule
        from modules.post_module import PostModule
        from modules.vertical_picket_module import VerticalPicketModule

        # Import both handrail modules for height-based selection
        try:
            from modules.handrail_standard_module import StandardHandrailModule
            from modules.handrail_midlanding import MidLandingHandrailModule
            HANDRAIL_MODULES_AVAILABLE = True
        except Exception as e:
            StandardHandrailModule = None
            MidLandingHandrailModule = None
            HANDRAIL_MODULES_AVAILABLE = False
            self.logger.warning(f"Handrail modules could not be imported: {e}")

        # Import both horizontal picket modules for mid-landing selection
        try:
            from modules.horizontal_picket_standard_module import HorizontalPicketStandardModule
            from modules.horizontal_picket_midlanding_module import HorizontalPicketMidLandingModule
            HORIZONTAL_PICKET_MODULES_AVAILABLE = True
        except Exception as e:
            HorizontalPicketStandardModule = None
            HorizontalPicketMidLandingModule = None
            HORIZONTAL_PICKET_MODULES_AVAILABLE = False
            self.logger.warning(f"Horizontal picket modules could not be imported: {e}")

        component_definitions = [
            ("Center Pole", CenterPoleModule, [], "component_settings.center_pole_enabled", False),
            ("Treads", TreadModule, [], "component_settings.treads_enabled", False),
            ("Landings", LandingModule, [], "component_settings.landings_enabled", False),
            ("Posts", PostModule, [], "post_configuration.enabled", False, PostsComponentInfo),
            ("Vertical Pickets", VerticalPicketModule, [], "vertical_picket_configuration.enabled", False),
        ]

        # Add both handrail modules if available (mid-landing-based selection at runtime)
        if HANDRAIL_MODULES_AVAILABLE:
            component_definitions.append((
                "Standard Handrail",
                StandardHandrailModule,
                [],
                "handrail_configuration.enabled",
                False,
                StandardHandrailComponentInfo
            ))
            component_definitions.append((
                "Mid-Landing Handrail",
                MidLandingHandrailModule,
                [],
                "handrail_configuration.enabled",
                False,
                MidLandingHandrailComponentInfo
            ))

        # Add both horizontal picket modules if available (mid-landing-based selection at runtime)
        if HORIZONTAL_PICKET_MODULES_AVAILABLE:
            component_definitions.append((
                "Standard Horizontal Pickets",
                HorizontalPicketStandardModule,
                [],
                "horizontal_picket_configuration.enabled",
                False,
                StandardHandrailComponentInfo  # Reuse same pattern: enabled when mid-landing is OFF
            ))
            component_definitions.append((
                "Mid-Landing Horizontal Pickets",
                HorizontalPicketMidLandingModule,
                [],
                "horizontal_picket_configuration.enabled",
                False,
                MidLandingHandrailComponentInfo  # Reuse same pattern: enabled when mid-landing is ON
            ))

        self.generation_order = [name for name, *_ in component_definitions]
        for definition in component_definitions:
            if len(definition) == 6:
                name, cls, deps, key, req, comp_info_cls = definition
            else:
                name, cls, deps, key, req = definition
                comp_info_cls = ComponentInfo
            self.components[name] = comp_info_cls(name, cls, deps, key, req)
            self.logger.debug(f"Registered component: {name}")

        if HANDRAIL_MODULES_AVAILABLE:
            self.logger.info("Handrail modules available - mid-landing-based handrail generation enabled")
        if HORIZONTAL_PICKET_MODULES_AVAILABLE:
            self.logger.info("Horizontal picket modules available - mid-landing-based horizontal picket generation enabled")
        else:
            self.logger.info("Handrail module not available - handrail generation disabled")

        self.logger.info(f"Component generation order: {{' -> '.join(self.generation_order)}}")

    def calculate_full_specification(self, config: dict) -> dict:
        """
        Takes a raw UI config and returns a comprehensive specification with all
        derived values calculated by the authoritative modules.

        This method is the Single Source of Truth for stair calculations.
        """
        try:
            # 1. Instantiate necessary calculation modules/components (lazy import to avoid circular dependencies)
            from modules.tread_module import TreadModule
            from modules.ibc_compliance_module import IBCComplianceModule

            tread_module = TreadModule()
            ibc_module = IBCComplianceModule()

            # 2. Get calculated values from the modules
            tread_specs = tread_module.calculation_component.calculate_geometry(config)
            ibc_results = ibc_module.validate_compliance(config)

            # Extract values from nested config structure with defaults
            basic_params = config.get('basic_parameters', {})
            handrail_config = config.get('handrail', {})

            center_pole_diameter = basic_params.get('center_pole_diameter', 5.560)
            outside_diameter = basic_params.get('outside_diameter', 72.0)

            # Perform calculations that were previously in the UI
            walkline_radius = (center_pole_diameter / 2.0) + 12.0
            walkline_width = walkline_radius * abs(math.radians(tread_specs.tread_angle)) if tread_specs.tread_angle > 0 else 0
            handrail_diameter = handrail_config.get('diameter', 1.5)
            walk_space = (outside_diameter - center_pole_diameter) / 2.0 - handrail_diameter

            # 3. Determine overall compliance based on individual checks (Orchestrator is the source of truth)
            riser_ok = tread_specs.riser_height <= 9.5
            walk_space_ok = walk_space >= 26.0
            walkline_width_ok = walkline_width >= 6.75
            height_ok = basic_params.get('overall_height', 0) <= 151.0 or basic_params.get('mid_landing_enabled', False)
            
            overall_compliance = all([riser_ok, walk_space_ok, walkline_width_ok, height_ok])

            # 4. Combine raw config with calculated values
            full_spec = {
                **config,  # Original user inputs
                'calculated_parameters': {
                    'number_of_treads': tread_specs.num_treads,
                    'riser_height': tread_specs.riser_height,
                    'tread_angle': tread_specs.tread_angle,
                    'walkline_width': walkline_width,
                    'walk_space': walk_space,
                },
                'compliance_report': {
                    'is_compliant': overall_compliance,
                    'report_text': ibc_results.get('report'),
                    # Add individual checks for the UI to use without its own logic
                    'riser_ok': riser_ok,
                    'walk_space_ok': walk_space_ok,
                    'walkline_width_ok': walkline_width_ok,
                    'height_ok': height_ok
                }
            }
            return full_spec

        except Exception as e:
            # Handle errors gracefully
            self.logger.error(f"Failed to calculate specification: {e}", exc_info=True)
            return {'error': f"Failed to calculate specification: {e}"}

    def set_callbacks(self, progress_callback: Optional[Callable[[float], None]] = None,
                     status_callback: Optional[Callable[[str], None]] = None,
                     log_callback: Optional[Callable[[str], None]] = None):
        """Set UI callback functions for progress, status, and log updates."""
        self.progress_callback, self.status_callback, self.log_callback = progress_callback, status_callback, log_callback
        self.logger.debug("UI callbacks configured")

    def _notify(self, progress: Optional[float] = None, status: Optional[str] = None, log: Optional[str] = None):
        """Unified notification method for progress, status, and log updates."""
        if progress is not None and self.progress_callback:
            try:
                self.progress_callback(min(100.0, max(0.0, progress)))
            except Exception as e:
                self.logger.warning(f"Progress callback failed: {e}")
        if status and self.status_callback:
            try:
                self.status_callback(status)
            except Exception as e:
                self.logger.warning(f"Status callback failed: {e}")
        if log and self.log_callback:
            try:
                self.log_callback(log)
            except Exception as e:
                self.logger.warning(f"Log callback failed: {e}")

    def validate_configuration(self, config: Dict[str, Any]) -> Tuple[bool, Dict[str, str]]:
        """Validate configuration for all enabled components."""
        self.logger.debug("Validating configuration...")
        errors = {}
        try:
            is_valid, config_errors = self.config_manager.validate_config(config)
            if not is_valid:
                errors.update(config_errors)
        except Exception as e:
            errors['config_manager'] = str(e)

        for name, comp_info in self.components.items():
            if comp_info.is_enabled(config):
                print(f"DEBUG VALIDATION: Calling validate_parameters on {comp_info.name}")
                print(f"Object type: {type(comp_info.component_class())}")
                instance = comp_info.component_class()
                print(f"Instance has validate_parameters: {hasattr(instance, 'validate_parameters')}")
                if hasattr(instance, 'calculation_component'):
                    print(f"Calculation component has validate_parameters: {hasattr(instance.calculation_component, 'validate_parameters')}")
                try:
                    comp_info.component_class().validate_parameters(config)
                    self.logger.debug(f"Component {name} validation passed")
                except Exception as e:
                    errors[f'component_{name.lower().replace(" ", "_")}'] = str(e)
                    self.logger.warning(f"Component {name} validation failed: {e}")

        is_valid = not errors
        self.logger.info(f"Configuration validation {'passed' if is_valid else 'failed'}")
        return is_valid, errors

    def generate_stair(self, config: Dict[str, Any], autocad_interface: Optional[AutoCADInterface] = None) -> bool:
        """Generate spiral stair with enabled components."""
        if self.is_generating:
            raise GenerationError("Generation already in progress")

        # DEBUG: Print the config received by orchestrator
        print(f"DEBUG ORCHESTRATOR: vertical_picket_configuration = {config.get('vertical_picket_configuration', {})}")

        self.logger.info("Starting spiral stair generation")
        self._notify(log="Starting spiral stair generation...", status="Initializing generation...", progress=5.0)
        self.is_generating = True
        self.generation_cancelled = False
        self.current_phase = GenerationPhase.INITIALIZATION
        self.total_progress = 0.0
        self.generation_stats.update({'start_time': time.time(), 'end_time': None})

        try:
            self.current_phase = GenerationPhase.VALIDATION
            is_valid, errors = self.validate_configuration(config)
            if not is_valid:
                raise ConfigurationError(f"Configuration validation failed: {errors}", validation_errors=errors)
            self._notify(log=f"Configuration validated: {len(config)} sections", progress=10.0)

            self.current_phase = GenerationPhase.AUTOCAD_CONNECTION
            self._notify(status="Connecting to AutoCAD...")
            if not self._initialize_autocad(config, autocad_interface):
                return False
            self._notify(progress=15.0)

            self.current_phase = GenerationPhase.COMPONENT_GENERATION
            success = self._generate_components(config)
            self.current_phase = GenerationPhase.COMPLETED if success else GenerationPhase.FAILED
            self._notify(
                status="Stair generation completed successfully!" if success else "Stair generation completed with errors",
                log="All components generated successfully" if success else "Stair generation completed with errors",
                progress=100.0
            )
            return success

        except Exception as e:
            self.current_phase = GenerationPhase.FAILED
            self.logger.error(f"Stair generation failed: {e}", exc_info=True)
            self._notify(status=f"Generation failed: {str(e)}", log=f"ERROR: {str(e)}")
            self._cleanup_failed_generation()
            return False

        finally:
            self.is_generating = False
            self.generation_stats['end_time'] = time.time()
            total_time = self.generation_stats['end_time'] - self.generation_stats['start_time']
            self._notify(log=f"Generation finished in {total_time:.2f} seconds")
            self.logger.info(f"Generation finished in {total_time:.2f} seconds")

    def _initialize_autocad(self, config: Dict[str, Any], provided_autocad: Optional[AutoCADInterface] = None) -> bool:
        """Initialize AutoCAD interface based on configuration."""
        mock_mode = config.get('advanced_settings', {}).get('mock_mode', False)
        self._notify(log=f"Initializing AutoCAD interface... (Mock mode: {mock_mode})")
        self.logger.info(f"Initializing AutoCAD interface... (Mock mode: {mock_mode})")

        try:
            # Set environment variable for create_autocad_interface()
            if mock_mode:
                os.environ['AUTOCAD_MOCK_MODE'] = 'true'
            else:
                os.environ.pop('AUTOCAD_MOCK_MODE', None)

            self.autocad_interface = provided_autocad or create_autocad_interface()
            if not self.autocad_interface:
                raise AutoCADConnectionError("Failed to create AutoCAD interface")
            self._notify(log=f"{'Using provided' if provided_autocad else 'Created'} AutoCAD interface")

            if not self.autocad_interface.connect() or not self.autocad_interface.is_connected():
                raise AutoCADConnectionError("Failed to connect to AutoCAD")
            self._notify(log="AutoCAD connected successfully")

            self._create_standard_layers()
            self._notify(log="AutoCAD initialization completed")
            return True
        except Exception as e:
            self._notify(log=f"AutoCAD initialization failed: {str(e)}")
            self.logger.error(f"AutoCAD initialization failed: {e}", exc_info=True)
            raise

    def _create_standard_layers(self):
        """Create standard AutoCAD layers with predefined colors."""
        if not self.autocad_interface or not self.autocad_interface.is_connected():
            raise AutoCADConnectionError("AutoCAD interface not initialized or connected")

        layers = {
            "CENTERPOLE": 252, "TREADS": 254, "LANDINGS": 143,
            "HANDRAILS": 130, "PICKETS": 253, "POSTS": 6
        }
        layers_created = 0
        for name, color in layers.items():
            try:
                self.autocad_interface.create_layer(name, color)
                layers_created += 1
            except Exception as e:
                self._notify(log=f"Warning: Failed to create layer '{name}': {str(e)}")
                self.logger.warning(f"Failed to create layer '{name}': {e}")
        self._notify(log=f"Created {layers_created}/{len(layers)} standard layers")
        self.logger.info(f"Created {layers_created}/{len(layers)} standard layers")

    def _generate_components(self, config: Dict[str, Any]) -> bool:
        """Generate enabled components in order."""
        enabled_components = [name for name in self.generation_order if self.components[name].is_enabled(config)]
        if not enabled_components:
            self._notify(log="No components enabled for generation")
            self.logger.warning("No components enabled")
            return True

        # CRITICAL FIX: Force clockwise generation for ALL components if counter-clockwise was requested
        # This ensures all components (treads, pickets, handrails) generate in clockwise mode first
        # Then we mirror the complete spiral at the end
        basic_params = config.get("basic_parameters", {})
        original_is_clockwise = basic_params.get("is_clockwise", True)

        if not original_is_clockwise:
            self.logger.info("Counter-clockwise requested - forcing ALL components to generate clockwise first")
            self._notify(log="Generating complete clockwise spiral first (will mirror at end)...")
            # Temporarily override to clockwise for all component generation
            config["basic_parameters"]["is_clockwise"] = True

        self.generation_stats['total_components'] = len(enabled_components)
        self._notify(log=f"Generating {len(enabled_components)} components...")
        progress_increment = 80.0 / len(enabled_components)
        current_progress = 15.0

        for i, name in enumerate(enabled_components):
            if self.generation_cancelled:
                self.logger.info("Generation cancelled by user")
                return False

            comp_info = self.components[name]
            self._notify(status=f"Generating {name}...")
            try:
                self._verify_dependencies(name, config)
                success = self._generate_single_component(comp_info, config)
                comp_info.status = ComponentStatus.COMPLETED if success else ComponentStatus.SKIPPED
                self.generation_stats['successful_components' if success else 'skipped_components'] += 1
                self._notify(log=f"{name} generation {'completed successfully' if success else 'skipped due to error'}")

                if success and name == "Treads":
                    self.logger.info("Tread module generated. Capturing tread data for subsequent modules.")
                    if hasattr(comp_info.instance, 'tread_data_list'):
                        config['tread_data_list'] = comp_info.instance.tread_data_list
                        self.logger.info(f"Successfully captured {len(config['tread_data_list'])} tread data items.")

                        # Also capture the tread angle for modules that need it
                        if hasattr(comp_info.instance, 'tread_angle'):
                            config['tread_angle'] = comp_info.instance.tread_angle
                            self.logger.info(f"Captured tread angle: {comp_info.instance.tread_angle}°")

                        # Also capture riser_height for modules that need it (e.g., handrail)
                        if hasattr(comp_info.instance, 'riser_height'):
                            config['riser_height'] = comp_info.instance.riser_height
                            self.logger.info(f"Captured riser height: {comp_info.instance.riser_height}\"")
                    else:
                        self.logger.warning("Tread module ran, but 'tread_data_list' was not found.")

                if not success and comp_info.required:
                    raise GenerationError(f"Required component {name} failed")
            except Exception as e:
                comp_info.status = ComponentStatus.FAILED
                comp_info.error = e
                self.generation_stats['failed_components'] += 1
                self._notify(log=f"WARNING: {name} failed: {str(e)}")
                if comp_info.required:
                    self.logger.error(f"Required component {name} failed: {e}")
                    raise
                self.logger.warning(f"Optional component {name} failed: {e}")

            current_progress += progress_increment
            self._notify(progress=current_progress)
            if i < len(enabled_components) - 1:
                time.sleep(0.25)

        self._notify(status="Finalizing generation...", progress=95.0)

        # Check if counter-clockwise rotation was requested and apply mirror
        # Note: original_is_clockwise was already captured at line 392 before config modification

        if not original_is_clockwise:
            # Restore original is_clockwise value before applying mirror
            config["basic_parameters"]["is_clockwise"] = original_is_clockwise

            self._notify(status="Applying counter-clockwise mirror...", progress=97.0)
            self.logger.info("Complete clockwise spiral generated - now applying mirror transformation")

            try:
                if hasattr(self.autocad_interface, 'mirror_all_entities_user_style'):
                    mirror_success = self.autocad_interface.mirror_all_entities_user_style()
                    if mirror_success:
                        self.logger.info("Mirror transformation completed successfully")
                        self._notify(log="Applied mirror transformation for counter-clockwise spiral")
                    else:
                        self.logger.warning("Mirror transformation failed, but continuing")
                        self._notify(log="WARNING: Mirror transformation failed")
                else:
                    self.logger.warning("Mirror method not available on interface")
                    self._notify(log="WARNING: Mirror method not available")
            except Exception as e:
                self.logger.error(f"Mirror transformation error: {e}", exc_info=True)
                self._notify(log=f"WARNING: Mirror transformation error: {str(e)}")
                # Don't fail the entire generation for mirror issues

        self.actual_specs = self._collect_actual_specifications(config)
        return True

    def _verify_dependencies(self, component_name: str, config: Dict[str, Any]):
        """Verify all dependencies for a component are completed."""
        for dep in self.components[component_name].dependencies:
            dep_comp = self.components.get(dep)
            if not dep_comp:
                raise ComponentNotFoundError(dep, list(self.components.keys()))
            if dep_comp.is_enabled(config) and dep_comp.status != ComponentStatus.COMPLETED:
                raise GenerationError(f"Dependency {dep} not completed for {component_name}")

    def _generate_single_component(self, comp_info: ComponentInfo, config: Dict[str, Any]) -> bool:
        """Generate a single component."""
        self.logger.info(f"Starting generation of {comp_info.name}")
        comp_info.start_time = time.time()
        comp_info.status = ComponentStatus.IN_PROGRESS

        try:
            comp_info.instance = comp_info.instance or comp_info.component_class()
            comp_info.instance.validate_parameters(config)
            success = comp_info.instance.generate_geometry(self.autocad_interface, config)
            comp_info.end_time = time.time()
            self.logger.info(f"{comp_info.name} generated {'successfully' if success else 'with issues'} in {comp_info.get_duration():.2f}s")
            return success
        except Exception as e:
            comp_info.end_time = time.time()
            comp_info.error = handle_exception_chain(e)
            self.logger.error(f"{comp_info.name} generation failed: {e}", exc_info=True)
            if comp_info.instance:
                try:
                    comp_info.instance.cleanup(self.autocad_interface)
                except Exception as cleanup_error:
                    self.logger.warning(f"Cleanup failed for {comp_info.name}: {cleanup_error}")
            raise

    def _cleanup_failed_generation(self):
        """Clean up partially generated components."""
        self._notify(status="Cleaning up...")
        for comp_info in self.components.values():
            if comp_info.instance and comp_info.status == ComponentStatus.IN_PROGRESS:
                try:
                    comp_info.instance.cleanup(self.autocad_interface)
                    self.logger.debug(f"Cleaned up {comp_info.name}")
                except Exception as e:
                    self.logger.warning(f"Cleanup failed for {comp_info.name}: {e}")
        if self.autocad_interface:
            try:
                self.autocad_interface.disconnect()
            except Exception as e:
                self.logger.warning(f"AutoCAD disconnection failed: {e}")

    def cancel_generation(self):
        """Cancel ongoing generation."""
        if self.is_generating:
            self.generation_cancelled = True
            self._notify(status="Cancelling generation...", log="Generation cancelled by user")
            self.logger.info("Generation cancellation requested")

    def get_component_status(self, component_name: str) -> Dict[str, Any]:
        """Get detailed status for a specific component."""
        comp_info = self.components.get(component_name)
        if not comp_info:
            raise ComponentNotFoundError(component_name, list(self.components.keys()))
        status = {
            'name': comp_info.name, 'status': comp_info.status.value, 'required': comp_info.required,
            'dependencies': comp_info.dependencies, 'duration': comp_info.get_duration(),
            'error': str(comp_info.error) if comp_info.error else None
        }
        if comp_info.instance:
            status.update(comp_info.instance.get_status())
        return status

    def get_generation_status(self) -> Dict[str, Any]:
        """Get overall generation status and statistics."""
        return {
            'is_generating': self.is_generating, 'current_phase': self.current_phase.value,
            'progress': self.total_progress, 'cancelled': self.generation_cancelled,
            'statistics': self.generation_stats.copy(),
            'components': {name: self.get_component_status(name) for name in self.components}
        }

    def get_available_components(self) -> List[str]:
        """Get list of all registered component names."""
        return list(self.components.keys())

    def validate_all_components(self, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Validate all enabled components."""
        results = []
        for name, comp_info in self.components.items():
            if comp_info.is_enabled(config):
                try:
                    comp_info.component_class().validate_parameters(config)
                    results.append({'component': name, 'valid': True, 'error': None})
                except Exception as e:
                    results.append({'component': name, 'valid': False, 'error': str(e)})
        return results

    def reset(self):
        """Reset orchestrator state."""
        self.logger.debug("Resetting orchestrator state")
        for comp_info in self.components.values():
            comp_info.status = ComponentStatus.PENDING
            comp_info.instance = comp_info.error = comp_info.start_time = comp_info.end_time = None
        self.current_phase = GenerationPhase.INITIALIZATION
        self.is_generating = self.generation_cancelled = False
        self.total_progress = 0.0
        if self.autocad_interface:
            try:
                self.autocad_interface.disconnect()
            except Exception as e:
                self.logger.warning(f"Error disconnecting AutoCAD during reset: {e}")
            self.autocad_interface = None

    def _collect_actual_specifications(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Collect actual measurements from generated components."""
        try:
            basic_params = config.get("basic_parameters", {})
            specs = {
                'center_pole_diameter': basic_params.get("center_pole_diameter", 5.563),
                'overall_height': basic_params.get("overall_height", 144.0),
                'outside_diameter': basic_params.get("outside_diameter", 72.0),
                'total_rotation': basic_params.get("total_rotation", 450.0),
            }

            for name, comp_info in self.components.items():
                if comp_info.status != ComponentStatus.COMPLETED or not comp_info.instance or not hasattr(comp_info.instance, 'get_geometry_info'):
                    continue
                try:
                    geometry_info = comp_info.instance.get_geometry_info()
                    if name == "Treads":
                        specs.update({
                            'number_of_treads': geometry_info.get('tread_count', 16),
                            'riser_height': geometry_info.get('riser_height', 9.0),
                            'tread_angle': geometry_info.get('tread_angle', 30.0),
                            'walkline_width': (specs['center_pole_diameter'] / 2 + 12.0) * math.radians(abs(geometry_info.get('tread_angle', 30.0))),
                            'walk_space': (specs['outside_diameter'] - specs['center_pole_diameter']) / 2 - config.get('handrail_configuration', {}).get('diameter', 1.5)
                        })
                    elif name == "Handrails":
                        specs.update({
                            'handrail_length': geometry_info.get('total_length', 0),
                            'handrail_height': geometry_info.get('height_above_tread', 36.0)
                        })
                    elif name == "Vertical Pickets":
                        specs.update({
                            'vertical_picket_count': geometry_info.get('total_pickets', 0),
                            'vertical_picket_spacing': geometry_info.get('actual_spacing', 0)
                        })
                    elif name == "Horizontal Pickets":
                        specs.update({
                            'horizontal_rail_levels': geometry_info.get('rail_levels', 0),
                            'horizontal_rail_length': geometry_info.get('total_length', 0)
                        })
                except Exception as e:
                    self.logger.warning(f"Could not collect geometry info from {name}: {e}")
            self.logger.info(f"Collected actual specifications from {len(specs)} measurements")
            return specs
        except Exception as e:
            self.logger.error(f"Error collecting actual specifications: {e}")
            return {}

    def get_actual_specifications(self) -> Dict[str, Any]:
        """Get collected actual specifications from the last generation."""
        return getattr(self, 'actual_specs', {})