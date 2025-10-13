"""
Preview orchestrator for combining all CadQuery modules into complete stair assembly.

Orchestrates the generation of all stair components using CadQuery modules
and provides unified interface for the visualizer.
"""

# Optional CadQuery import - UI can launch without it
try:
    import cadquery as cq
    CADQUERY_AVAILABLE = True
except ImportError:
    CADQUERY_AVAILABLE = False
    cq = None

import logging
from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Optional CadQuery module imports
if CADQUERY_AVAILABLE:
    from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
    from modules_preview.tread_module_cq import TreadModuleCQ
    from modules_preview.landing_module_cq import LandingModuleCQ
    from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
    from modules_preview.handrail_midlanding_module_cq import HandrailMidlandingModuleCQ
    from modules_preview.vertical_picket_module_cq import VerticalPicketModuleCQ
    from modules_preview.horizontal_picket_standard_module_cq import HorizontalPicketStandardModuleCQ
    from modules_preview.horizontal_picket_midlanding_module_cq import HorizontalPicketMidlandingModuleCQ
    from modules_preview.ibc_compliance_module_cq import IBCComplianceModuleCQ

from shared.geometry_calculator import SpiralStairGeometry


class PreviewOrchestrator:
    """
    Orchestrates the generation of complete stair assembly using CadQuery modules.
    
    This class coordinates all 9 CadQuery modules to create a complete spiral stair
    assembly that can be visualized using the visualizer interface.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("core.preview_orchestrator")
        self.modules = {}
        self.assembly = None
        self.cadquery_available = CADQUERY_AVAILABLE

        if not CADQUERY_AVAILABLE:
            self.logger.warning("CadQuery not available - 3D preview disabled")
        else:
            self._initialize_modules()

    def _initialize_modules(self) -> None:
        """Initialize all CadQuery modules."""
        if not CADQUERY_AVAILABLE:
            self.logger.error("Cannot initialize modules - CadQuery not available")
            return

        self.modules = {
            "center_pole": CenterPoleModuleCQ({}),
            "treads": TreadModuleCQ({}),
            "landing": LandingModuleCQ({}),
            "handrail_standard": HandrailStandardModuleCQ({}),
            "handrail_midlanding": HandrailMidlandingModuleCQ({}),
            "vertical_picket": VerticalPicketModuleCQ({}),
            "horizontal_picket_standard": HorizontalPicketStandardModuleCQ({}),
            "horizontal_picket_midlanding": HorizontalPicketMidlandingModuleCQ({}),
            "ibc_compliance": IBCComplianceModuleCQ({})
        }
        
        self.logger.info(f"Initialized {len(self.modules)} CadQuery modules")
    
    def generate_complete_stair(self, config: Dict[str, Any]) -> Optional['cq.Assembly']:
        """
        Generate complete stair assembly using all modules.

        Args:
            config: Stair configuration dictionary

        Returns:
            CadQuery Assembly with all components, or None if CadQuery unavailable
        """
        if not CADQUERY_AVAILABLE:
            self.logger.error("Cannot generate stair - CadQuery not available")
            return None

        self.logger.info("Generating complete stair assembly")

        # Create main assembly
        main_assembly = cq.Assembly(name="spiral_stair")
        
        try:
            # Get component settings to determine which components to generate
            component_settings = config.get("component_settings", {})
            center_pole_enabled = component_settings.get("center_pole_enabled", True)
            treads_enabled = component_settings.get("treads_enabled", True)
            landings_enabled = component_settings.get("landings_enabled", True)
            
            # Generate center pole if enabled
            if center_pole_enabled:
                self.logger.info("Generating center pole")
                center_pole_config = self._extract_center_pole_config(config)
                center_pole_module = self.modules["center_pole"]
                
                if center_pole_module.validate_parameters(center_pole_config):
                    center_pole_assembly = center_pole_module.generate_geometry(center_pole_config)
                    self.logger.info(f"Center pole assembly type: {type(center_pole_assembly)}")
                    main_assembly.add(center_pole_assembly, name="center_pole")
                else:
                    self.logger.warning(f"Center pole validation failed: {center_pole_module.last_error}")
            else:
                self.logger.info("Skipping center pole (disabled by component settings)")
            
            # Generate treads if enabled
            if treads_enabled:
                self.logger.info("Generating treads")
                tread_config = self._extract_tread_config(config)
                tread_module = self.modules["treads"]
                
                if tread_module.validate_parameters(tread_config):
                    tread_assembly = tread_module.generate_geometry(tread_config)
                    main_assembly.add(tread_assembly, name="treads")
                else:
                    self.logger.warning(f"Tread validation failed: {tread_module.last_error}")
            else:
                self.logger.info("Skipping treads (disabled by component settings)")
            
            # Generate landing if enabled
            if landings_enabled:
                self.logger.info("Generating landing")
                landing_config = self._extract_landing_config(config)
                landing_module = self.modules["landing"]
                
                if landing_module.validate_parameters(landing_config):
                    landing_assembly = landing_module.generate_geometry(landing_config)
                    main_assembly.add(landing_assembly, name="landing")
                else:
                    self.logger.warning(f"Landing validation failed: {landing_module.last_error}")
            else:
                self.logger.info("Skipping landing (disabled by component settings)")
            
            # Generate handrails (if needed based on settings that may exist)
            handrail_enabled = component_settings.get("handrails_enabled", False)  # Default to False if not specified
            if handrail_enabled:
                self.logger.info("Generating handrails")
                handrail_config = self._extract_handrail_config(config)
                
                # Standard handrail sections
                handrail_standard_module = self.modules["handrail_standard"]
                if handrail_standard_module.validate_parameters(handrail_config):
                    handrail_assembly = handrail_standard_module.generate_geometry(handrail_config)
                    main_assembly.add(handrail_assembly, name="handrail_standard")
                
                # Mid-landing handrail sections
                handrail_midlanding_module = self.modules["handrail_midlanding"]
                if handrail_midlanding_module.validate_parameters(handrail_config):
                    midlanding_assembly = handrail_midlanding_module.generate_geometry(handrail_config)
                    main_assembly.add(midlanding_assembly, name="handrail_midlanding")
            else:
                self.logger.info("Skipping handrails (disabled by component settings)")
            
            # Generate pickets (if needed based on settings that may exist)
            picket_enabled = component_settings.get("pickets_enabled", False)  # Default to False if not specified
            if picket_enabled:
                self.logger.info("Generating pickets")
                picket_config = self._extract_picket_config(config)
                
                # Vertical pickets
                vertical_picket_module = self.modules["vertical_picket"]
                if vertical_picket_module.validate_parameters(picket_config):
                    vertical_assembly = vertical_picket_module.generate_geometry(picket_config)
                    main_assembly.add(vertical_assembly, name="vertical_pickets")
                
                # Horizontal pickets - standard
                horizontal_standard_module = self.modules["horizontal_picket_standard"]
                if horizontal_standard_module.validate_parameters(picket_config):
                    horizontal_standard_assembly = horizontal_standard_module.generate_geometry(picket_config)
                    main_assembly.add(horizontal_standard_assembly, name="horizontal_pickets_standard")
                
                # Horizontal pickets - mid-landing
                horizontal_midlanding_module = self.modules["horizontal_picket_midlanding"]
                if horizontal_midlanding_module.validate_parameters(picket_config):
                    horizontal_midlanding_assembly = horizontal_midlanding_module.generate_geometry(picket_config)
                    main_assembly.add(horizontal_midlanding_assembly, name="horizontal_pickets_midlanding")
            else:
                self.logger.info("Skipping pickets (disabled by component settings)")
            
            # Generate IBC compliance indicators
            self.logger.info("Generating IBC compliance indicators")
            ibc_config = self._extract_ibc_config(config)
            ibc_module = self.modules["ibc_compliance"]
            
            if ibc_module.validate_parameters(ibc_config):
                ibc_assembly = ibc_module.generate_geometry(ibc_config)
                main_assembly.add(ibc_assembly, name="ibc_compliance")
            
            self.assembly = main_assembly
            self.logger.info(f"Complete stair assembly generated with {len(main_assembly.objects)} components")
            
            return main_assembly
            
        except Exception as e:
            self.logger.error(f"Failed to generate complete stair assembly: {e}")
            raise
    
    def _extract_center_pole_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract center pole configuration from main config."""
        basic_params = config.get("basic_parameters", {})
        
        return {
            "pole_diameter": basic_params.get("center_pole_diameter", 6.0),
            "pole_height": basic_params.get("overall_height", 120.0)
        }
    
    def _extract_tread_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract tread configuration from main config."""
        basic_params = config.get("basic_parameters", {})
        tread_config = config.get("tread_configuration", {})

        return {
            "outside_diameter": basic_params.get("outside_diameter", 72.0),
            "center_pole_diameter": basic_params.get("center_pole_diameter", 6.0),
            "tread_count": SpiralStairGeometry._calculate_num_treads(basic_params.get("overall_height", 120.0)),
            "tread_width": tread_config.get("width", 48.0),
            "tread_depth": tread_config.get("depth", 10.0),
            "tread_thickness": tread_config.get("thickness", 0.25),  # Match OriginalApp's 0.25"
            "nose_extension": tread_config.get("nose_extension", 1.0),
            "total_rotation": basic_params.get("total_rotation", 450.0),
            "overall_height": basic_params.get("overall_height", 120.0),
            "is_clockwise": basic_params.get("is_clockwise", True)
        }
    
    def _extract_landing_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract landing configuration from main config."""
        basic_params = config.get("basic_parameters", {})
        landing_config = config.get("landing_configuration", {})

        return {
            "outside_diameter": basic_params.get("outside_diameter", 72.0),
            "inside_diameter": basic_params.get("center_pole_diameter", 6.0),
            "landing_thickness": landing_config.get("thickness", 0.25),  # Match OriginalApp's 0.25"
            "landing_width": landing_config.get("width", 50.0),  # Match OriginalApp's fixed 50"
            "height": basic_params.get("overall_height", 120.0),
            "landing_position_z": basic_params.get("overall_height", 120.0),  # Landing at top of stair
            "landing_angle_deg": basic_params.get("total_rotation", 450.0),  # Landing at end of rotation
            "is_clockwise": basic_params.get("is_clockwise", True)  # Direction for perpendicular offset
        }
    
    def _extract_handrail_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract handrail configuration from main config."""
        basic_params = config.get("basic_parameters", {})
        handrail_config = config.get("handrail_configuration", {})

        # Calculate handrail radius from outside diameter
        outside_diameter = basic_params.get("outside_diameter", 72.0)
        handrail_radius = (outside_diameter / 2.0) - 2.0  # 2 inches inside stair edge

        return {
            "outside_diameter": outside_diameter,
            "handrail_radius": handrail_radius,
            "handrail_diameter": handrail_config.get("diameter", 1.5),
            "handrail_height": handrail_config.get("height_above_tread", 36.0),
            "total_rotation": basic_params.get("total_rotation", 450.0),
            "overall_height": basic_params.get("overall_height", 120.0),
            "is_clockwise": basic_params.get("is_clockwise", True),
            # Mid-landing parameters for handrail_midlanding module
            "landing_radius": outside_diameter / 2.0,
            "landing_position_z": basic_params.get("overall_height", 120.0) * 0.5,  # Halfway up
            "landing_angle_deg": basic_params.get("total_rotation", 450.0) * 0.5,  # Halfway through rotation
            "mid_landing_position": basic_params.get("mid_landing_position", 8)
        }
    
    def _extract_picket_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract picket configuration from main config."""
        basic_params = config.get("basic_parameters", {})
        vertical_picket_config = config.get("vertical_picket_configuration", {})
        horizontal_picket_config = config.get("horizontal_picket_configuration", {})
        handrail_config = config.get("handrail_configuration", {})

        outside_diameter = basic_params.get("outside_diameter", 72.0)
        stair_radius = outside_diameter / 2.0

        return {
            "outside_diameter": outside_diameter,
            "stair_radius": stair_radius,
            "picket_diameter": vertical_picket_config.get("diameter", 0.75),
            "picket_spacing": vertical_picket_config.get("spacing_inches", 15.0),  # Angular spacing in degrees
            "handrail_diameter": handrail_config.get("diameter", 1.5),
            "handrail_height": handrail_config.get("height_above_tread", 36.0),
            "total_rotation": basic_params.get("total_rotation", 450.0),
            "overall_height": basic_params.get("overall_height", 120.0),
            "is_clockwise": basic_params.get("is_clockwise", True)
        }
    
    def _extract_ibc_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Extract IBC compliance configuration from main config."""
        basic_params = config.get("basic_parameters", {})
        
        return {
            "outside_diameter": basic_params.get("outside_diameter", 72.0),
            "overall_height": basic_params.get("overall_height", 120.0),
            "total_rotation": basic_params.get("total_rotation", 450.0),
            "show_indicators": True
        }
    
    def get_assembly_info(self) -> Dict[str, Any]:
        """Get information about the current assembly."""
        if self.assembly is None:
            return {"status": "No assembly generated"}
        
        return {
            "status": "Assembly generated",
            "component_count": len(self.assembly.objects),
            "components": [key for key in self.assembly.objects.keys()]
        }
    
    def cleanup(self) -> None:
        """Clean up all modules."""
        for module in self.modules.values():
            module.cleanup()
        
        self.assembly = None
        self.logger.info("Preview orchestrator cleaned up")
