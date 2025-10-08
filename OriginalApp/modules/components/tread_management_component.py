"""
Tread Management Component - Individual tread operations and lifecycle management.
Extracted from TreadModule to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface


@dataclass
class TreadModificationData:
    """Data for tread modification operations."""
    index: int
    operation: str  # 'add', 'remove', 'modify'
    parameters: Dict[str, Any]
    success: bool
    error_message: Optional[str] = None


@dataclass
class TreadManagementState:
    """State data for tread management."""
    treads_created: List[Dict[str, Any]]
    tread_count: int
    mid_landing_index: int
    riser_height: float
    tread_angle: float


class TreadManagementComponent(BaseStairComponent):
    """
    Handles individual tread operations and lifecycle management.
    
    Responsibilities:
    - Add individual treads at specific indices
    - Remove treads with proper cleanup
    - Modify existing tread parameters
    - Recalculate tread angles after modifications
    - Manage tread entity tracking
    
    Zero Dependencies: Operates completely independently with no cross-component calls.
    """

    def __init__(self):
        """Initialize tread management component."""
        super().__init__("TreadManagement")
        self.management_state = None
        self.created_entities = []

    @property
    def treads(self) -> List[Dict[str, Any]]:
        """
        Get the treads data for compatibility with tests.

        Returns:
            List of tread data dictionaries
        """
        if self.management_state is None:
            return []
        return self.management_state.treads_created

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "center_pole_diameter",
            "outside_diameter",
            "overall_height",
            "total_rotation",
            "is_clockwise",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for tread management operations.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        basic_params = config.get("basic_parameters", {})

        # Required parameters for management operations
        center_pole_dia = basic_params.get("center_pole_diameter", 0)
        outside_dia = basic_params.get("outside_diameter", 0)
        overall_height = basic_params.get("overall_height", 0)
        total_rotation = basic_params.get("total_rotation", 0)

        if center_pole_dia <= 0:
            raise ValueError("Center pole diameter must be > 0 for tread management")
        if outside_dia <= center_pole_dia:
            raise ValueError("Outside diameter must be > center pole diameter for tread management")
        if overall_height <= 0:
            raise ValueError("Overall height must be > 0 for tread management")
        if total_rotation <= 0:
            raise ValueError("Total rotation must be > 0 for tread management")

        return True

    def initialize_management_state(
        self,
        treads_data: List[Dict[str, Any]],
        mid_landing_index: int,
        riser_height: float,
        tread_angle: float
    ) -> bool:
        """
        Initialize management state from created tread data.

        Args:
            treads_data: List of created tread data
            mid_landing_index: Index of mid-landing tread (-1 if none)
            riser_height: Height of each riser
            tread_angle: Angle of each tread

        Returns:
            bool: True if initialization successful
        """
        try:
            self.management_state = TreadManagementState(
                treads_created=treads_data.copy(),
                tread_count=len(treads_data),
                mid_landing_index=mid_landing_index,
                riser_height=riser_height,
                tread_angle=tread_angle
            )
            
            print(f"TreadManagement: Initialized with {self.management_state.tread_count} treads")
            if self.management_state.mid_landing_index >= 0:
                print(f"Mid-landing at tread #{self.management_state.mid_landing_index + 1}")
            
            self.is_generated = True
            return True

        except Exception as e:
            self.last_error = str(e)
            print(f"Error initializing tread management state: {str(e)}")
            return False

    def add_tread_at_index(
        self, 
        index: int, 
        autocad_interface: AutoCADInterface, 
        config: Dict[str, Any]
    ) -> TreadModificationData:
        """
        Add a new tread at the specified index.
        
        Args:
            index: Index where to insert the new tread
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary
            
        Returns:
            TreadModificationData with operation results
        """
        try:
            if not self.management_state:
                error_msg = "Management state not initialized - call initialize_management_state first"
                return TreadModificationData(
                    index=index, operation='add', parameters={}, 
                    success=False, error_message=error_msg
                )
                
            if index < 0 or index > self.management_state.tread_count:
                error_msg = f"Index {index} out of range (0-{self.management_state.tread_count})"
                return TreadModificationData(
                    index=index, operation='add', parameters={}, 
                    success=False, error_message=error_msg
                )
            
            basic_params = config.get("basic_parameters", {})
            is_clockwise = basic_params.get("is_clockwise", True)
            direction = 1 if is_clockwise else -1
            
            # Update mid-landing index if affected by insertion
            if index <= self.management_state.mid_landing_index:
                self.management_state.mid_landing_index += 1
                
            # Calculate new tread angle distribution
            new_num_treads = self.management_state.tread_count + 1
            if self.management_state.mid_landing_index >= 0:
                new_tread_angle = (basic_params.get("total_rotation", 360) - 90) / (new_num_treads - 2)
            else:
                new_tread_angle = basic_params.get("total_rotation", 360) / (new_num_treads - 1)
                
            signed_tread_angle = direction * new_tread_angle
            
            # Calculate position for new tread
            start_angle, end_angle, tread_height = self._calculate_tread_position(
                index, signed_tread_angle, direction, basic_params
            )
            
            # Create new tread data
            new_tread = {
                "index": index,
                "start_angle": math.degrees(start_angle),
                "end_angle": math.degrees(end_angle),
                "height": tread_height,
                "is_mid_landing": index == self.management_state.mid_landing_index,
            }
            
            # Insert the new tread in the list
            self.management_state.treads_created.insert(index, new_tread)
            
            # Update indices for subsequent treads
            for i in range(index + 1, len(self.management_state.treads_created)):
                self.management_state.treads_created[i]["index"] = i
                
            # Update management state
            self.management_state.tread_count = len(self.management_state.treads_created)
            self.management_state.tread_angle = new_tread_angle
            
            # Recalculate remaining tread angles
            self._recalculate_tread_angles_from_index(autocad_interface, config, index + 1)
            
            print(f"TreadManagement: Successfully added tread at index {index}")
            
            return TreadModificationData(
                index=index, operation='add', 
                parameters=new_tread, success=True
            )
            
        except Exception as e:
            self.last_error = str(e)
            error_msg = f"Failed to add tread at index {index}: {str(e)}"
            print(error_msg)
            return TreadModificationData(
                index=index, operation='add', parameters={}, 
                success=False, error_message=error_msg
            )

    def remove_tread_at_index(
        self, 
        index: int, 
        autocad_interface: AutoCADInterface
    ) -> TreadModificationData:
        """
        Remove a tread at the specified index.
        
        Args:
            index: Index of tread to remove
            autocad_interface: AutoCAD interface for geometry removal
            
        Returns:
            TreadModificationData with operation results
        """
        try:
            if not self.management_state:
                error_msg = "Management state not initialized"
                return TreadModificationData(
                    index=index, operation='remove', parameters={}, 
                    success=False, error_message=error_msg
                )
                
            if index < 0 or index >= self.management_state.tread_count:
                error_msg = f"Index {index} out of range (0-{self.management_state.tread_count-1})"
                return TreadModificationData(
                    index=index, operation='remove', parameters={}, 
                    success=False, error_message=error_msg
                )
                
            if self.management_state.tread_count <= 2:
                error_msg = "Cannot remove treads - minimum tread count is 2"
                return TreadModificationData(
                    index=index, operation='remove', parameters={}, 
                    success=False, error_message=error_msg
                )
            
            # Store data of removed tread for return
            removed_tread = self.management_state.treads_created[index].copy()

            # Delete the AutoCAD entity if it exists
            if "autocad_entity" in removed_tread and removed_tread["autocad_entity"] is not None:
                try:
                    entity = removed_tread["autocad_entity"]
                    if hasattr(entity, "Delete"):
                        entity.Delete()
                    elif hasattr(autocad_interface, "delete_entity"):
                        autocad_interface.delete_entity(entity)
                except Exception as delete_error:
                    print(f"Warning: Failed to delete tread entity: {str(delete_error)}")

            # Remove from tread list
            self.management_state.treads_created.pop(index)
            
            # Update mid-landing index if needed
            if self.management_state.mid_landing_index > index:
                self.management_state.mid_landing_index -= 1
            elif self.management_state.mid_landing_index == index:
                self.management_state.mid_landing_index = -1  # Remove mid-landing
                
            # Update indices for remaining treads
            for i in range(index, len(self.management_state.treads_created)):
                self.management_state.treads_created[i]["index"] = i
                
            # Update management state
            self.management_state.tread_count = len(self.management_state.treads_created)
            
            print(f"TreadManagement: Successfully removed tread at index {index}")
            
            return TreadModificationData(
                index=index, operation='remove', 
                parameters=removed_tread, success=True
            )
            
        except Exception as e:
            self.last_error = str(e)
            error_msg = f"Failed to remove tread at index {index}: {str(e)}"
            print(error_msg)
            return TreadModificationData(
                index=index, operation='remove', parameters={}, 
                success=False, error_message=error_msg
            )

    def modify_tread(
        self, 
        index: int, 
        params: Dict[str, Any], 
        autocad_interface: AutoCADInterface, 
        config: Dict[str, Any]
    ) -> TreadModificationData:
        """
        Modify an existing tread at the specified index.
        
        Args:
            index: Index of tread to modify
            params: Dictionary of parameters to modify (angle, height, etc.)
            autocad_interface: AutoCAD interface for geometry modification
            config: Configuration dictionary
            
        Returns:
            TreadModificationData with operation results
        """
        try:
            if not self.management_state:
                error_msg = "Management state not initialized"
                return TreadModificationData(
                    index=index, operation='modify', parameters=params, 
                    success=False, error_message=error_msg
                )
                
            if index < 0 or index >= self.management_state.tread_count:
                error_msg = f"Index {index} out of range (0-{self.management_state.tread_count-1})"
                return TreadModificationData(
                    index=index, operation='modify', parameters=params, 
                    success=False, error_message=error_msg
                )
            
            # Store original tread data
            original_tread = self.management_state.treads_created[index].copy()
            
            # Get basic parameters
            basic_params = config.get("basic_parameters", {})
            is_clockwise = basic_params.get("is_clockwise", True)
            direction = 1 if is_clockwise else -1
            
            # Calculate new parameters
            new_start_angle = params.get("start_angle", None)
            new_end_angle = params.get("end_angle", None)
            new_height = params.get("height", None)
            
            # Use existing values if not provided
            if index == 0:
                start_angle = 0.0 if new_start_angle is None else math.radians(new_start_angle)
            else:
                prev_tread = self.management_state.treads_created[index - 1]
                start_angle = (math.radians(prev_tread["end_angle"]) 
                              if new_start_angle is None else math.radians(new_start_angle))
            
            if new_end_angle is not None:
                end_angle = math.radians(new_end_angle)
            else:
                # Calculate based on current tread angle
                if self.management_state.mid_landing_index >= 0:
                    tread_angle = (basic_params.get("total_rotation", 360) - 90) / (self.management_state.tread_count - 1)
                else:
                    tread_angle = basic_params.get("total_rotation", 360) / self.management_state.tread_count
                end_angle = start_angle + (tread_angle * direction if index != self.management_state.mid_landing_index else direction * math.radians(90))
            
            # Calculate height
            if new_height is not None:
                tread_height = new_height
            else:
                tread_height = self.management_state.riser_height * (index + 1) - 0.25
                if tread_height + 0.25 > basic_params.get("overall_height", 120.0):
                    tread_height = basic_params.get("overall_height", 120.0) - 0.25
            
            # Update the tread data
            modified_tread = {
                "index": index,
                "start_angle": math.degrees(start_angle),
                "end_angle": math.degrees(end_angle),
                "height": tread_height,
                "is_mid_landing": index == self.management_state.mid_landing_index,
            }
            
            self.management_state.treads_created[index] = modified_tread
            
            print(f"TreadManagement: Successfully modified tread at index {index}")
            
            return TreadModificationData(
                index=index, operation='modify', 
                parameters={"original": original_tread, "modified": modified_tread}, 
                success=True
            )
            
        except Exception as e:
            self.last_error = str(e)
            error_msg = f"Failed to modify tread at index {index}: {str(e)}"
            print(error_msg)
            return TreadModificationData(
                index=index, operation='modify', parameters=params, 
                success=False, error_message=error_msg
            )

    def _calculate_tread_position(
        self,
        index: int,
        signed_tread_angle: float,
        direction: int,
        basic_params: Dict[str, Any]
    ) -> Tuple[float, float, float]:
        """
        Calculate start angle, end angle, and height for a tread at given index.
        
        Args:
            index: Tread index
            signed_tread_angle: Signed tread angle in radians
            direction: Direction multiplier (1 for clockwise, -1 for CCW)
            basic_params: Basic configuration parameters
            
        Returns:
            Tuple of (start_angle, end_angle, tread_height)
        """
        # Calculate start angle based on previous treads
        if index == 0:
            start_angle = 0.0
        else:
            prev_tread = self.management_state.treads_created[index - 1]
            start_angle = math.radians(prev_tread["end_angle"])
        
        # Calculate end angle
        if index == self.management_state.mid_landing_index:
            # Mid-landing tread: 90-degree sector
            end_angle = start_angle + direction * math.radians(90)
        else:
            # Normal tread: calculated angle
            end_angle = start_angle + math.radians(signed_tread_angle)
        
        # Calculate tread height
        tread_height = self.management_state.riser_height * (index + 1) - 0.25
        if tread_height + 0.25 > basic_params.get("overall_height", 120.0):
            tread_height = basic_params.get("overall_height", 120.0) - 0.25
            
        return start_angle, end_angle, tread_height

    def _recalculate_tread_angles_from_index(
        self,
        autocad_interface: AutoCADInterface,
        config: Dict[str, Any],
        start_index: int
    ) -> bool:
        """
        Recalculate angles for treads starting from the specified index.
        
        Args:
            autocad_interface: AutoCAD interface
            config: Configuration dictionary
            start_index: Index from which to start recalculating
            
        Returns:
            bool: True if recalculation successful
        """
        try:
            if not self.management_state:
                return False
                
            basic_params = config.get("basic_parameters", {})
            is_clockwise = basic_params.get("is_clockwise", True)
            direction = 1 if is_clockwise else -1
            
            # Use updated tread angle from management state
            signed_tread_angle = direction * self.management_state.tread_angle
            
            # Recalculate from start_index onwards
            for i in range(start_index, self.management_state.tread_count):
                start_angle, end_angle, tread_height = self._calculate_tread_position(
                    i, signed_tread_angle, direction, basic_params
                )
                
                # Update tread data
                self.management_state.treads_created[i].update({
                    "index": i,
                    "start_angle": math.degrees(start_angle),
                    "end_angle": math.degrees(end_angle),
                    "height": tread_height,
                    "is_mid_landing": i == self.management_state.mid_landing_index,
                })
                
            print(f"TreadManagement: Recalculated angles from index {start_index}")
            return True
            
        except Exception as e:
            self.last_error = str(e)
            print(f"Error recalculating tread angles: {str(e)}")
            return False

    def get_management_summary(self) -> Dict[str, Any]:
        """
        Get summary of current management state.
        
        Returns:
            Dict with management state summary
        """
        if not self.management_state:
            return {
                "status": "not_initialized",
                "message": "Management state not initialized"
            }
            
        return {
            "status": "initialized",
            "tread_count": self.management_state.tread_count,
            "mid_landing_index": self.management_state.mid_landing_index,
            "riser_height": round(self.management_state.riser_height, 3),
            "tread_angle": round(self.management_state.tread_angle, 2),
            "has_mid_landing": self.management_state.mid_landing_index >= 0,
            "treads_data": self.management_state.treads_created.copy()
        }

    def generate_geometry(self, autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - validates management capability.
        
        Args:
            autocad_interface: AutoCAD interface
            config: Configuration dictionary
            
        Returns:
            bool: True if management operations are available
        """
        try:
            self.validate_parameters(config)
            # This component manages existing treads, doesn't create new geometry
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Clean up management component state.
        
        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            print("TreadManagement: Cleaning up management state")
            self.management_state = None
            self.created_entities.clear()
            self.is_generated = False
        except Exception as e:
            print(f"Error during tread management cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        management_summary = self.get_management_summary()
        
        status.update({
            "component_type": "management",
            "has_autocad_entities": False,  # Manages but doesn't create entities
            "supports_mock_mode": True,
            "management_status": management_summary.get("status", "unknown"),
            "managed_treads": management_summary.get("tread_count", 0),
            "has_mid_landing": management_summary.get("has_mid_landing", False),
        })
        return status