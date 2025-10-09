"""
Horizontal Picket Management Component - Rail system lifecycle and operations management.
Extracted from HorizontalPicketModule to maintain absolute modular independence.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface


@dataclass
class RailSystemState:
    """Data transfer object for rail system management state."""
    rail_levels: List[float]
    total_rail_entities: List[Any]
    total_bracket_entities: List[Any]
    rail_count_per_level: List[int]
    system_configuration: Dict[str, Any]
    is_initialized: bool


@dataclass
class RailOperationResult:
    """Data transfer object for rail operation results."""
    success: bool
    operation_type: str
    affected_entities: List[Any]
    error_message: Optional[str] = None


class HorizontalPicketManagementComponent(BaseStairComponent):
    """
    Handles lifecycle management and operations for horizontal picket rail system.
    
    Responsibilities:
    - Track rail system state and entity collections
    - Handle individual rail modifications and updates
    - Manage rail system lifecycle operations
    - Coordinate cleanup and error recovery
    - Handle rail system reconfiguration
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize horizontal picket management component."""
        super().__init__("HorizontalPicketManagement")
        self.rail_system_state = None
        self.operation_history = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "center_pole_diameter",
            "overall_height",
            "outside_diameter", 
            "total_rotation"
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for management operations.

        Args:
            config: Configuration dictionary containing all parameters

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid with descriptive message
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        # Get horizontal picket configuration
        horizontal_config = config.get("horizontal_picket_configuration", {})
        
        # Check if horizontal pickets are enabled
        if not horizontal_config.get("enabled", False):
            return True  # Skip validation if not enabled
            
        # Validate management-related parameters
        rail_levels = horizontal_config.get("rail_levels", 4)
        rail_material = horizontal_config.get("rail_material", "aluminum")
        mounting_system = horizontal_config.get("mounting_system", "bracket_mount")

        # Validate parameters for management operations
        if rail_levels < 1:
            raise ValueError("At least 1 rail level required for management operations")
        
        # Validate material for compatibility tracking
        valid_materials = ["aluminum", "steel", "wood", "composite"]
        if rail_material not in valid_materials:
            raise ValueError(
                f"Rail material must be one of {valid_materials} for management operations. "
                f"Got: {rail_material}"
            )
            
        return True

    def initialize_rail_system_state(
        self, 
        rail_levels: List[float],
        rail_entities: List[Any],
        bracket_entities: List[Any],
        configuration: Dict[str, Any]
    ) -> RailSystemState:
        """
        Initialize management state for the rail system.
        
        Args:
            rail_levels: List of rail level heights
            rail_entities: All created rail entities
            bracket_entities: All created bracket entities  
            configuration: System configuration
            
        Returns:
            RailSystemState object
        """
        # Calculate entities per level (assuming even distribution)
        entities_per_level = len(rail_entities) // len(rail_levels) if rail_levels else 0
        rail_count_per_level = [entities_per_level] * len(rail_levels)
        
        self.rail_system_state = RailSystemState(
            rail_levels=rail_levels.copy(),
            total_rail_entities=rail_entities.copy(),
            total_bracket_entities=bracket_entities.copy(),
            rail_count_per_level=rail_count_per_level,
            system_configuration=configuration.copy(),
            is_initialized=True
        )
        
        print(f"Rail system state initialized:")
        print(f"  - Rail levels: {len(rail_levels)}")
        print(f"  - Rail entities: {len(rail_entities)}")
        print(f"  - Bracket entities: {len(bracket_entities)}")
        
        return self.rail_system_state

    def get_rail_system_status(self) -> Dict[str, Any]:
        """
        Get current status of the rail system.
        
        Returns:
            Dictionary with comprehensive system status
        """
        if not self.rail_system_state or not self.rail_system_state.is_initialized:
            return {
                'initialized': False,
                'error': 'Rail system not initialized'
            }
        
        state = self.rail_system_state
        
        return {
            'initialized': True,
            'rail_levels': len(state.rail_levels),
            'total_rail_entities': len(state.total_rail_entities),
            'total_bracket_entities': len(state.total_bracket_entities),
            'rail_count_per_level': state.rail_count_per_level,
            'system_configuration': state.system_configuration,
            'operation_history_count': len(self.operation_history)
        }

    def modify_rail_level(
        self,
        autocad_interface: AutoCADInterface,
        level_index: int,
        new_height: float,
        recalculate_system: bool = True
    ) -> RailOperationResult:
        """
        Modify the height of a specific rail level.
        
        Args:
            autocad_interface: AutoCAD interface
            level_index: Index of level to modify
            new_height: New height for the level
            recalculate_system: Whether to recalculate dependent geometry
            
        Returns:
            RailOperationResult with operation status
        """
        if not self.rail_system_state or not self.rail_system_state.is_initialized:
            return RailOperationResult(
                success=False,
                operation_type="modify_rail_level",
                affected_entities=[],
                error_message="Rail system not initialized"
            )
        
        if level_index < 0 or level_index >= len(self.rail_system_state.rail_levels):
            return RailOperationResult(
                success=False,
                operation_type="modify_rail_level",
                affected_entities=[],
                error_message=f"Invalid level index: {level_index}"
            )
        
        try:
            # Update rail level height
            old_height = self.rail_system_state.rail_levels[level_index]
            self.rail_system_state.rail_levels[level_index] = new_height
            
            # In a full implementation, this would update the actual AutoCAD entities
            # For now, we track the operation
            affected_entities = []  # Would contain actual modified entities
            
            operation_result = RailOperationResult(
                success=True,
                operation_type="modify_rail_level",
                affected_entities=affected_entities
            )
            
            # Log operation
            self.operation_history.append({
                'operation': 'modify_rail_level',
                'level_index': level_index,
                'old_height': old_height,
                'new_height': new_height,
                'timestamp': 'current_time',  # Would use actual timestamp
                'success': True
            })
            
            print(f"Modified rail level {level_index}: {old_height:.1f}\" → {new_height:.1f}\"")
            
            return operation_result
            
        except Exception as e:
            return RailOperationResult(
                success=False,
                operation_type="modify_rail_level",
                affected_entities=[],
                error_message=str(e)
            )

    def add_rail_level(
        self,
        autocad_interface: AutoCADInterface, 
        height: float,
        insert_index: Optional[int] = None
    ) -> RailOperationResult:
        """
        Add a new rail level to the system.
        
        Args:
            autocad_interface: AutoCAD interface
            height: Height for new rail level
            insert_index: Index to insert at (None for append)
            
        Returns:
            RailOperationResult with operation status
        """
        if not self.rail_system_state or not self.rail_system_state.is_initialized:
            return RailOperationResult(
                success=False,
                operation_type="add_rail_level",
                affected_entities=[],
                error_message="Rail system not initialized"
            )
        
        try:
            # Determine insertion point
            if insert_index is None:
                insert_index = len(self.rail_system_state.rail_levels)
            
            # Insert new level
            self.rail_system_state.rail_levels.insert(insert_index, height)
            self.rail_system_state.rail_count_per_level.insert(insert_index, 0)
            
            # In full implementation, would create actual geometry
            new_entities = []  # Would contain newly created entities
            
            operation_result = RailOperationResult(
                success=True,
                operation_type="add_rail_level", 
                affected_entities=new_entities
            )
            
            # Log operation
            self.operation_history.append({
                'operation': 'add_rail_level',
                'height': height,
                'insert_index': insert_index,
                'timestamp': 'current_time',
                'success': True
            })
            
            print(f"Added rail level at index {insert_index}, height {height:.1f}\"")
            
            return operation_result
            
        except Exception as e:
            return RailOperationResult(
                success=False,
                operation_type="add_rail_level",
                affected_entities=[],
                error_message=str(e)
            )

    def remove_rail_level(
        self, 
        autocad_interface: AutoCADInterface,
        level_index: int
    ) -> RailOperationResult:
        """
        Remove a rail level from the system.
        
        Args:
            autocad_interface: AutoCAD interface
            level_index: Index of level to remove
            
        Returns:
            RailOperationResult with operation status
        """
        if not self.rail_system_state or not self.rail_system_state.is_initialized:
            return RailOperationResult(
                success=False,
                operation_type="remove_rail_level",
                affected_entities=[],
                error_message="Rail system not initialized"
            )
        
        if level_index < 0 or level_index >= len(self.rail_system_state.rail_levels):
            return RailOperationResult(
                success=False,
                operation_type="remove_rail_level",
                affected_entities=[],
                error_message=f"Invalid level index: {level_index}"
            )
        
        try:
            # Remove level and associated data
            removed_height = self.rail_system_state.rail_levels.pop(level_index)
            removed_count = self.rail_system_state.rail_count_per_level.pop(level_index)
            
            # In full implementation, would delete actual entities
            removed_entities = []  # Would contain deleted entities
            
            operation_result = RailOperationResult(
                success=True,
                operation_type="remove_rail_level",
                affected_entities=removed_entities
            )
            
            # Log operation
            self.operation_history.append({
                'operation': 'remove_rail_level',
                'level_index': level_index,
                'removed_height': removed_height,
                'removed_count': removed_count,
                'timestamp': 'current_time',
                'success': True
            })
            
            print(f"Removed rail level {level_index} at height {removed_height:.1f}\"")
            
            return operation_result
            
        except Exception as e:
            return RailOperationResult(
                success=False,
                operation_type="remove_rail_level",
                affected_entities=[],
                error_message=str(e)
            )

    def reconfigure_rail_system(
        self,
        autocad_interface: AutoCADInterface,
        new_configuration: Dict[str, Any]
    ) -> RailOperationResult:
        """
        Reconfigure the entire rail system with new parameters.
        
        Args:
            autocad_interface: AutoCAD interface
            new_configuration: New system configuration
            
        Returns:
            RailOperationResult with operation status
        """
        if not self.rail_system_state or not self.rail_system_state.is_initialized:
            return RailOperationResult(
                success=False,
                operation_type="reconfigure_rail_system",
                affected_entities=[],
                error_message="Rail system not initialized"
            )
        
        try:
            # Store old configuration for rollback
            old_configuration = self.rail_system_state.system_configuration.copy()
            
            # Update configuration
            self.rail_system_state.system_configuration.update(new_configuration)
            
            # In full implementation, would regenerate geometry based on new config
            affected_entities = []  # Would contain all modified entities
            
            operation_result = RailOperationResult(
                success=True,
                operation_type="reconfigure_rail_system",
                affected_entities=affected_entities
            )
            
            # Log operation
            self.operation_history.append({
                'operation': 'reconfigure_rail_system',
                'old_configuration': old_configuration,
                'new_configuration': new_configuration,
                'timestamp': 'current_time',
                'success': True
            })
            
            print("Rail system reconfigured successfully")
            
            return operation_result
            
        except Exception as e:
            return RailOperationResult(
                success=False,
                operation_type="reconfigure_rail_system",
                affected_entities=[],
                error_message=str(e)
            )

    def cleanup_rail_system(self, autocad_interface: AutoCADInterface) -> RailOperationResult:
        """
        Clean up all rail system entities and reset state.
        
        Args:
            autocad_interface: AutoCAD interface
            
        Returns:
            RailOperationResult with cleanup status
        """
        try:
            cleaned_entities = []
            
            if self.rail_system_state and self.rail_system_state.is_initialized:
                # In full implementation, would delete all tracked entities
                rail_count = len(self.rail_system_state.total_rail_entities)
                bracket_count = len(self.rail_system_state.total_bracket_entities)
                
                cleaned_entities.extend(self.rail_system_state.total_rail_entities)
                cleaned_entities.extend(self.rail_system_state.total_bracket_entities)
                
                print(f"Cleaned up {rail_count} rail entities and {bracket_count} bracket entities")
            
            # Reset state
            self.rail_system_state = None
            self.operation_history.clear()
            
            return RailOperationResult(
                success=True,
                operation_type="cleanup_rail_system",
                affected_entities=cleaned_entities
            )
            
        except Exception as e:
            return RailOperationResult(
                success=False,
                operation_type="cleanup_rail_system", 
                affected_entities=[],
                error_message=str(e)
            )

    def get_operation_history(self) -> List[Dict[str, Any]]:
        """
        Get history of all operations performed on the rail system.
        
        Returns:
            List of operation history records
        """
        return self.operation_history.copy()

    def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
        """
        This component handles management operations, not direct geometry generation.
        Maintained for BaseStairComponent interface compliance.
        """
        return True

    def cleanup(self, autocad_interface) -> None:
        """
        Cleanup management component state and any tracked entities.
        
        Args:
            autocad_interface: AutoCAD COM interface wrapper
        """
        cleanup_result = self.cleanup_rail_system(autocad_interface)
        
        if cleanup_result.success:
            print("Horizontal picket management component cleanup completed")
        else:
            print(f"Management component cleanup warning: {cleanup_result.error_message}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status for debugging and monitoring.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        
        if self.rail_system_state and self.rail_system_state.is_initialized:
            status.update({
                "rail_levels": len(self.rail_system_state.rail_levels),
                "total_rail_entities": len(self.rail_system_state.total_rail_entities),
                "total_bracket_entities": len(self.rail_system_state.total_bracket_entities),
                "operations_performed": len(self.operation_history)
            })
        else:
            status.update({
                "rail_levels": 0,
                "total_rail_entities": 0,
                "total_bracket_entities": 0,
                "operations_performed": 0
            })
        
        return status