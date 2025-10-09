"""
2D Geometry Module - Creates 2D geometric entities with compliance checking.
"""

import math
import time
from typing import Dict, Any, List, Optional, Tuple
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface

# Import component modules
from .components.geometry_2d_management_component import GeometryManagementComponent


class Geometry2DModule(BaseStairComponent):
    """
    Creates 2D geometric entities with compliance checking.
    
    This module provides comprehensive 2D geometry creation capabilities with:
    - Support for multiple 2D shapes (rectangles, circles, polygons, etc.)
    - Compliance checking against building codes and safety standards
    - Proper AutoCAD entity creation with layer management
    - Mock mode support for testing without AutoCAD
    
    The module follows the Coordinated Component Pattern with zero cross-dependencies.
    """

    def __init__(self):
        """Initialize 2D geometry module."""
        super().__init__("2DGeometry")
        
        # Initialize management component
        self.management_component = GeometryManagementComponent()
        
        # Track created entities for cleanup
        self.created_entities = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "geometry_operations",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for 2D geometry generation.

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
            
            # Validate using management component
            return self.management_component.validate_parameters(config)
            
        except Exception as e:
            self.last_error = f"Parameter validation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            raise

    def generate_geometry(
        self, 
        autocad_interface: AutoCADInterface, 
        config: Dict[str, Any]
    ) -> bool:
        """
        Generate 2D geometry entities in AutoCAD.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary with geometry operations

        Returns:
            bool: True if geometry generation successful
        """
        try:
            start_time = time.time()
            
            # Validate parameters
            if not self.validate_parameters(config):
                raise ValueError("Invalid configuration parameters")
            
            # Execute geometry operations through management component
            result = self.management_component.execute_geometry_operations(
                autocad_interface, 
                config
            )
            
            if result.success:
                # Track created entities
                self.created_entities.extend(result.entities_created)
                
                generation_time = time.time() - start_time
                print(f"2D Geometry Module: Successfully generated {len(result.entities_created)} entities "
                      f"in {generation_time:.3f} seconds")
                
                self.is_generated = True
                return True
            else:
                raise ValueError(f"Geometry generation failed: {result.error_message}")
                
        except Exception as e:
            self.last_error = f"Geometry generation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False

    def create_standard_shapes(
        self, 
        autocad_interface: AutoCADInterface, 
        config: Dict[str, Any]
    ) -> bool:
        """
        Create standard 2D shapes with compliance checking.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary with shapes to create

        Returns:
            bool: True if shape creation successful
        """
        try:
            start_time = time.time()
            
            # Use management component to create shapes
            result = self.management_component.create_standard_shapes(
                autocad_interface, 
                config
            )
            
            if result.success:
                # Track created entities
                self.created_entities.extend(result.entities_created)
                
                generation_time = time.time() - start_time
                print(f"2D Geometry Module: Successfully created {len(result.entities_created)} shapes "
                      f"in {generation_time:.3f} seconds")
                
                self.is_generated = True
                return True
            else:
                raise ValueError(f"Shape creation failed: {result.error_message}")
                
        except Exception as e:
            self.last_error = f"Standard shapes creation failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Clean up 2D geometry entities on failure.

        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            print("2DGeometryModule: Cleaning up geometry entities")
            
            # Clean up through management component
            self.management_component.cleanup(autocad_interface)
            
            # Clear our entity tracking
            self.created_entities.clear()
            self.is_generated = False

        except Exception as e:
            self.last_error = f"Cleanup failed: {str(e)}"
            print(f"{self.name}: {self.last_error}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current module status.

        Returns:
            Dict with module status information
        """
        status = super().get_status()
        status.update({
            "entities_created": len(self.created_entities),
            "sub_components": self.management_component.get_status()
        })
        return status