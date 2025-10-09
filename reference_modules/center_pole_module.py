"""
Center Pole Module - Migrated from VBA Module1.bas CreateCenterPole function.
Creates the central support pole for the spiral staircase.
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent


class CenterPoleModule(BaseStairComponent):
    """
    Center pole component that creates the central support cylinder.

    Migrated from VBA CreateCenterPole function with identical geometry:
    - Creates cylinder with base at Z=0 (bottom at ground level)
    - Diameter from configuration
    - Height matches overall stair height plus any extension
    - Color handled by layer (CENTERPOLE layer)
    - Positioned with bottom at Z=0, extends upward
    """

    def __init__(self):
        """Initialize center pole module."""
        super().__init__("CenterPole")

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate center pole parameters.
 
        Args:
            config: Configuration dictionary
 
        Returns:
            bool: True if parameters are valid
 
        Raises:
            ValueError: If parameters are invalid
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            # SECURITY: Validate configuration security before processing
            self._validate_configuration_security(config)
         
            basic_params = config.get("basic_parameters", {})
 
            # Get required parameters
            center_pole_diameter = basic_params.get("center_pole_diameter")
            overall_height = basic_params.get("overall_height")
            center_pole_extension = basic_params.get("center_pole_extension", 0.0)
 
            # Validate center pole diameter
            if center_pole_diameter is None:
                raise ValueError("center_pole_diameter is required")
            if not isinstance(center_pole_diameter, (int, float)):
                raise ValueError("center_pole_diameter must be a number")
            if center_pole_diameter <= 0:
                raise ValueError("Center pole diameter must be greater than 0")
            if center_pole_diameter > 24.0:
                raise ValueError("Center pole diameter cannot exceed 24.0 inches")
 
            # Validate overall height
            if overall_height is None:
                raise ValueError("overall_height is required")
            if not isinstance(overall_height, (int, float)):
                raise ValueError("overall_height must be a number")
            if overall_height <= 0:
                raise ValueError("Overall height must be greater than 0")
            if overall_height > 240.0:
                raise ValueError("overall_height must be <= 240 inches")
 
            # Validate center pole extension
            if not isinstance(center_pole_extension, (int, float)):
                raise ValueError("center_pole_extension must be a number")
            
            # Validate extension range - only validate positive values (0 means no extension)
            if center_pole_extension > 0:
                if center_pole_extension < 0.01:
                    raise ValueError("center_pole_extension must be at least 0.01 inch when enabled")
                if center_pole_extension > 220.0:
                    raise ValueError("center_pole_extension cannot exceed 220 inches")
            elif center_pole_extension < 0:
                raise ValueError("center_pole_extension cannot be negative")
 
            # Calculate total height including extension
            total_height = overall_height + center_pole_extension
            if total_height > 460.0:  # Allow for max height (240) + max extension (220)
                raise ValueError("total center pole height must be <= 460 inches")
 
            return True
            
        except Exception as e:
            self.last_error = f"Parameter validation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            raise

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        Generate center pole geometry in AutoCAD using coordinated components.
 
        Recreates the exact VBA logic:
        1. Create cylinder at origin with specified diameter and height
        2. Color handled by layer (CENTERPOLE layer)
        3. Transform to position center at Z = height/2
 
        Args:
            autocad_interface: AutoCAD interface (real or mock)
            config: Validated configuration parameters
 
        Returns:
            bool: True if generation successful
 
        Raises:
            Exception: If AutoCAD operations fail
        """
        try:
            # Clear any previous error
            self.last_error = None
            
            # Log environment status for debugging (based on Original_UnAltered pattern)
            import os
            self.logger.info(f"Center Pole Generation Environment Check:")
            self.logger.info(f"AUTOCAD_MOCK_MODE={os.environ.get('AUTOCAD_MOCK_MODE', 'Not Set')}")
            
            # Check for Git Bash indicators in real mode
            if os.environ.get('AUTOCAD_MOCK_MODE', 'false').lower() == 'false':
                git_bash_indicators = ['MSYSTEM', 'MINGW_PREFIX', 'SHELL']
                detected_indicators = [var for var in git_bash_indicators if var in os.environ]
                in_git_bash = len(detected_indicators) > 0
                self.logger.info(f"Git Bash environment detected: {in_git_bash}")
                if in_git_bash:
                    self.logger.info("✅ Using proven environment from Original_UnAltered (82.6% success rate)")
                else:
                    self.logger.warning("⚠️  Windows CMD environment may cause COM errors")
            
            basic_params = config.get("basic_parameters", {})
            center_pole_diameter = basic_params["center_pole_diameter"]
            overall_height = basic_params["overall_height"]
            center_pole_extension = basic_params.get("center_pole_extension", 0.0)
 
            # Calculate radius (VBA uses diameter/2)
            radius = center_pole_diameter / 2.0
 
            # Calculate total height including extension
            pole_height = overall_height + center_pole_extension
             
            # Set active layer to CENTERPOLE before creating entities
            autocad_interface.set_active_layer("CENTERPOLE")
             
            # Create center pole as a 3D solid using proven Original_UnAltered approach
            if hasattr(autocad_interface, "entities"):  # Mock interface
                # For mock, create simplified representation (positioning doesn't matter in mock)
                pole = autocad_interface.create_cylinder(
                    (0.0, 0.0, 0.0), radius, pole_height
                )
            else:
                # Real AutoCAD: Use AddCylinder - it centers the cylinder at the given point
                # To get bottom at Z=0, center point must be at Z = height/2  
                center_point = (0.0, 0.0, pole_height / 2.0)
                pole = autocad_interface.create_cylinder(center_point, radius, pole_height)
                
                print(f"AutoCAD: Created 3D solid center pole cylinder with center at Z={pole_height/2.0}, bottom at Z=0, height={pole_height}")
 
            # Store created entity for cleanup if needed
            self._created_entities = [pole]
 
            # Color is set by layer (CENTERPOLE layer), no individual color assignment needed
 
            # Store geometry parameters for get_geometry_info()
            self.diameter = center_pole_diameter
            self.height = pole_height
            self.extension = center_pole_extension
            self.radius = radius
            self.center_z = pole_height / 2.0
            self.bottom_z = 0.0
            self.top_z = pole_height
             
            self.is_generated = True
            print(
                f'Center pole created: diameter={center_pole_diameter}", '
                f'total_height={pole_height}", extension={center_pole_extension}", radius={radius}"'
            )
            print(f'Center pole positioned: bottom Z={self.bottom_z}", center Z={self.center_z}", top Z={self.top_z}"')
 
            return True
 
        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.
 
        Returns:
            List of required parameter paths
        """
        return [
            "basic_parameters.center_pole_diameter",
            "basic_parameters.overall_height",
            "basic_parameters.center_pole_extension",
        ]

    def cleanup(self, autocad_interface) -> None:
        """
        Clean up center pole geometry if generation fails.

        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            if hasattr(self, "_created_entities"):
                for entity in self._created_entities:
                    try:
                        if hasattr(entity, "Delete"):
                            entity.Delete()
                        elif hasattr(autocad_interface, "delete_entity"):
                            autocad_interface.delete_entity(entity)
                    except Exception as cleanup_error:
                        print(f"{self.name}: Warning during entity cleanup: {str(cleanup_error)}")
                self._created_entities = []
        except Exception as e:
            self.last_error = f"Cleanup failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")

        self.is_generated = False
        print("Center pole geometry cleaned up")

    def get_geometry_info(self) -> Dict[str, Any]:
        """
        Get information about generated geometry for debugging.
 
        Returns:
            Dict with geometry details
        """
        if not self.is_generated:
            return {"status": "not_generated"}
 
        return {
            "status": "generated",
            "type": "cylinder",
            "diameter": getattr(self, 'diameter', 0.0),
            "total_height": getattr(self, 'height', 0.0),
            "extension": getattr(self, 'extension', 0.0),
            "radius": getattr(self, 'radius', 0.0),
            "center_z": getattr(self, 'center_z', 0.0),
            "bottom_z": getattr(self, 'bottom_z', 0.0),
            "top_z": getattr(self, 'top_z', 0.0),
            "color": "ByLayer",
            "position": "bottom_at_z_zero",
            "note": "Center pole positioned with bottom at Z=0, height = overall_height + extension",
        }
