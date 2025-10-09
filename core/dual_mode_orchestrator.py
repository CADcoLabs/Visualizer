"""
Dual-Mode Orchestrator for Spiral Stair Generation and Visualization.

Provides seamless integration between New_UI production mode (AutoCAD) and
VISUALIZER preview mode (CadQuery + PyVista) within a unified interface.
"""

import logging
from typing import Dict, Any, Optional, Tuple
from enum import Enum
from pathlib import Path
import sys

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Production mode imports (New_UI)
try:
    # Try to import New_UI orchestrator
    original_app_path = project_root / "OriginalApp"
    if original_app_path.exists():
        sys.path.insert(0, str(original_app_path))
        from core.orchestrator import MasterStairOrchestrator
        PRODUCTION_MODE_AVAILABLE = True
    else:
        PRODUCTION_MODE_AVAILABLE = False
        MasterStairOrchestrator = None
except ImportError:
    PRODUCTION_MODE_AVAILABLE = False
    MasterStairOrchestrator = None

# Preview mode imports (VISUALIZER)
from .preview_orchestrator import PreviewOrchestrator
from .visualizer_interface import VisualizerInterface


class OperationMode(Enum):
    """Operation modes for the dual-mode orchestrator."""
    PREVIEW = "preview"        # CadQuery + PyVista visualization
    PRODUCTION = "production"  # AutoCAD production mode
    DUAL = "dual"             # Both modes available


class DualModeOrchestrator:
    """
    Dual-mode orchestrator for spiral stair generation and visualization.
    
    Integrates both production (AutoCAD) and preview (CadQuery/PyVista) modes
    to provide seamless workflow for design review and production.
    """
    
    def __init__(self):
        self.logger = logging.getLogger("core.dual_mode_orchestrator")
        
        # Initialize orchestrators
        self.preview_orchestrator = PreviewOrchestrator()
        self.production_orchestrator = None
        self.visualizer = VisualizerInterface()
        
        # Current state
        self.current_mode = OperationMode.PREVIEW
        self.current_config = None
        self.current_assembly = None
        
        # Check production mode availability
        self.production_available = PRODUCTION_MODE_AVAILABLE
        if self.production_available:
            try:
                self.production_orchestrator = MasterStairOrchestrator()
                self.logger.info("Production mode (AutoCAD) available")
            except Exception as e:
                self.logger.warning(f"Production mode initialization failed: {e}")
                self.production_available = False
        
        # Determine available modes
        if self.production_available:
            self.available_modes = [OperationMode.PREVIEW, OperationMode.PRODUCTION]
        else:
            self.available_modes = [OperationMode.PREVIEW]
        
        self.logger.info(f"Dual-mode orchestrator initialized. Available modes: {[mode.value for mode in self.available_modes]}")
    
    def get_available_modes(self) -> list:
        """Get list of available operation modes."""
        return [mode.value for mode in self.available_modes]
    
    def set_mode(self, mode: str) -> bool:
        """
        Set the current operation mode.
        
        Args:
            mode: Mode string ('preview' or 'production')
            
        Returns:
            True if mode set successfully, False otherwise
        """
        try:
            target_mode = OperationMode(mode.lower())
            if target_mode in self.available_modes:
                self.current_mode = target_mode
                self.logger.info(f"Mode set to: {mode}")
                return True
            else:
                self.logger.error(f"Mode not available: {mode}")
                return False
        except ValueError:
            self.logger.error(f"Invalid mode: {mode}")
            return False
    
    def get_current_mode(self) -> str:
        """Get the current operation mode."""
        return self.current_mode.value
    
    def configure_stair(self, config: Dict[str, Any]) -> bool:
        """
        Configure stair parameters for both modes.
        
        Args:
            config: Stair configuration dictionary
            
        Returns:
            True if configuration accepted, False otherwise
        """
        try:
            # Validate configuration
            if not self._validate_config(config):
                return False
            
            self.current_config = config
            self.logger.info("Stair configuration set")
            return True
            
        except Exception as e:
            self.logger.error(f"Configuration failed: {e}")
            return False
    
    def generate_stair(self, mode: Optional[str] = None) -> Tuple[bool, Any]:
        """
        Generate stair assembly in specified or current mode.
        
        Args:
            mode: Target mode ('preview', 'production', or None for current)
            
        Returns:
            Tuple of (success: bool, result: Any)
        """
        if mode:
            if not self.set_mode(mode):
                return False, f"Mode not available: {mode}"
        
        if not self.current_config:
            return False, "No configuration set"
        
        try:
            if self.current_mode == OperationMode.PREVIEW:
                return self._generate_preview()
            elif self.current_mode == OperationMode.PRODUCTION:
                return self._generate_production()
            else:
                return False, f"Unsupported mode: {self.current_mode}"
                
        except Exception as e:
            self.logger.error(f"Generation failed in {self.current_mode.value} mode: {e}")
            return False, str(e)
    
    def _generate_preview(self) -> Tuple[bool, Any]:
        """Generate stair in preview mode (CadQuery + PyVista)."""
        try:
            self.logger.info("Generating stair in preview mode")
            
            # Generate CadQuery assembly
            assembly = self.preview_orchestrator.generate_complete_stair(self.current_config)
            self.current_assembly = assembly
            
            self.logger.info("Preview mode generation completed")
            return True, assembly
            
        except Exception as e:
            self.logger.error(f"Preview generation failed: {e}")
            return False, str(e)
    
    def _generate_production(self) -> Tuple[bool, Any]:
        """Generate stair in production mode (AutoCAD)."""
        if not self.production_available:
            return False, "Production mode not available"
        
        try:
            self.logger.info("Generating stair in production mode")
            
            # Use New_UI orchestrator for AutoCAD generation
            result = self.production_orchestrator.generate_stair(self.current_config)
            
            self.logger.info("Production mode generation completed")
            return True, result
            
        except Exception as e:
            self.logger.error(f"Production generation failed: {e}")
            return False, str(e)
    
    def visualize_stair(self, widget_parent=None) -> Optional[Any]:
        """
        Create visualization widget for current assembly.
        
        Args:
            widget_parent: Parent widget for Qt integration
            
        Returns:
            Visualization widget or None if failed
        """
        if not self.current_assembly:
            self.logger.error("No assembly available for visualization")
            return None
        
        try:
            # Use visualizer to create Qt widget
            viz_widget = self.visualizer.create_qt_widget(widget_parent)
            
            # Visualize current assembly
            self.visualizer.visualize_stair_in_widget(self.current_assembly)
            
            return viz_widget
            
        except Exception as e:
            self.logger.error(f"Visualization failed: {e}")
            return None
    
    def export_screenshot(self, filename: str = None, width: int = 1920, height: int = 1080) -> bool:
        """Export screenshot of current visualization."""
        return self.visualizer.export_screenshot(filename, width, height)
    
    def export_3d_model(self, filename: str, format: str = "stl") -> bool:
        """Export 3D model of current assembly."""
        return self.visualizer.export_3d_model_with_format(filename, format)
    
    def get_assembly_info(self) -> Dict[str, Any]:
        """Get information about the current assembly."""
        if self.current_mode == OperationMode.PREVIEW:
            return self.preview_orchestrator.get_assembly_info()
        elif self.current_mode == OperationMode.PRODUCTION and self.production_orchestrator:
            # Get info from production orchestrator
            return {
                "status": "Production mode",
                "mode": "AutoCAD",
                "components": "AutoCAD entities"
            }
        else:
            return {"status": "No assembly generated"}
    
    def _validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate stair configuration."""
        required_sections = ["basic_parameters"]
        
        for section in required_sections:
            if section not in config:
                self.logger.error(f"Missing required configuration section: {section}")
                return False
        
        basic_params = config["basic_parameters"]
        required_basic = ["overall_height", "outside_diameter", "total_rotation"]
        
        for param in required_basic:
            if param not in basic_params:
                self.logger.error(f"Missing required parameter: {param}")
                return False
        
        return True
    
    def get_mode_capabilities(self) -> Dict[str, Dict[str, Any]]:
        """Get capabilities of available modes."""
        capabilities = {
            "preview": {
                "name": "Preview Mode",
                "description": "CadQuery + PyVista 3D visualization",
                "features": [
                    "Interactive 3D visualization",
                    "Material and lighting controls", 
                    "Screenshot export",
                    "3D model export (STL/OBJ/PLY)",
                    "Real-time rendering"
                ],
                "requirements": ["CadQuery", "PyVista", "pyvistaqt"],
                "available": True
            }
        }
        
        if self.production_available:
            capabilities["production"] = {
                "name": "Production Mode", 
                "description": "AutoCAD production generation",
                "features": [
                    "AutoCAD drawing generation",
                    "Production-ready entities",
                    "IBC compliance checking",
                    "Layer management",
                    "Dimension generation"
                ],
                "requirements": ["AutoCAD", "pywin32", "Git Bash environment"],
                "available": True
            }
        
        return capabilities
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        return {
            "current_mode": self.current_mode.value,
            "available_modes": [mode.value for mode in self.available_modes],
            "production_available": self.production_available,
            "config_set": self.current_config is not None,
            "assembly_generated": self.current_assembly is not None,
            "preview_orchestrator": "Available",
            "production_orchestrator": "Available" if self.production_orchestrator else "Not Available",
            "visualizer": "Available"
        }
    
    def switch_mode_and_generate(self, target_mode: str) -> Tuple[bool, Any]:
        """
        Switch to specified mode and generate stair.
        
        Args:
            target_mode: Target mode ('preview' or 'production')
            
        Returns:
            Tuple of (success: bool, result: Any)
        """
        if not self.set_mode(target_mode):
            return False, f"Failed to switch to mode: {target_mode}"
        
        return self.generate_stair()
    
    def cleanup(self) -> None:
        """Clean up all orchestrators and resources."""
        if self.preview_orchestrator:
            self.preview_orchestrator.cleanup()
        
        if self.production_orchestrator:
            try:
                # New_UI orchestrator cleanup
                if hasattr(self.production_orchestrator, 'cleanup'):
                    self.production_orchestrator.cleanup()
            except Exception as e:
                self.logger.warning(f"Production orchestrator cleanup failed: {e}")
        
        if self.visualizer:
            self.visualizer.cleanup()
        
        self.current_assembly = None
        self.logger.info("Dual-mode orchestrator cleaned up")


# Factory function for easy instantiation
def create_dual_mode_orchestrator() -> DualModeOrchestrator:
    """Create and return a dual-mode orchestrator instance."""
    return DualModeOrchestrator()
