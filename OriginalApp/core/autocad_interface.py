"""
Refactored AutoCAD interface implementation with reduced code duplication and enhanced performance.

Key improvements:
- Helper methods in both RealAutoCADInterface and MockAutoCADInterface classes to centralize common patterns
- DTO creation, component invocation, result validation, error handling, and logging consolidation
- Utility function _to_3d_point for standardized 2D/3D point conversion
- Eliminated redundant reinitialization in connect method
- Preserved all interface contracts, state management, error propagation, and mode-specific behaviors
"""
"""
Coordinated AutoCAD Interface Implementation for Spiral Stair Creator System.

This implementation follows the proven Coordinated Component Pattern with 5 independent
components coordinated via DTOs with zero cross-dependencies. Provides 100% backward
compatibility with existing interface while supporting both Real and Mock modes.

Replaces the existing autocad_interface.py with a coordinated architecture that:
- Maintains identical interface contracts
- Coordinates 5 independent components via DTOs
- Supports seamless Mock/Real mode switching
- Provides comprehensive error handling and logging
- Preserves all existing property access patterns

Author: System
Date: 2025-09-03
"""

import os
import time
from typing import Optional, Any, List, Dict
from abc import ABC, abstractmethod

# Core infrastructure imports
from .logging_config import get_logger
from .exceptions import (
    AutoCADConnectionError, GenerationError, GeometryError,
    handle_exception_chain, SpiralStairException
)

# Component imports for coordination
from .components.connection_management_component import (
    ConnectionManagementComponent, ConnectionConfigDTO,
    ConnectionResultDTO, HealthStatusDTO, AutoCADObjectsDTO
)
from .components.geometry_and_entity_component import (
    GeometryAndEntityComponent, CircleCreationDTO, LineCreationDTO,
    ArcCreationDTO, PolylineCreationDTO, HelixCreationDTO, CylinderCreationDTO, EntityResultDTO,
    RegionCreationDTO, ExtrusionDTO, TextCreationDTO, DimensionDTO
)
from .components.mock_interface_component import (
    MockInterfaceComponent, MockConnectionDTO, MockEntityDTO, MockResultDTO
)
from .components.layer_management_component import (
    LayerManagementComponent, LayerCreationDTO, LayerActivationDTO,
    LayerSelectionDTO, CommandDTO, LayerResultDTO, SelectionResultDTO
)


class AutoCADInterface(ABC):
    """
    Abstract base class for AutoCAD interface implementations.
    
    Defines the complete interface contract that must be preserved for 
    100% backward compatibility with existing calling code.
    """

    @abstractmethod
    def connect(self) -> bool:
        """Connect to AutoCAD."""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Disconnect from AutoCAD."""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connected to AutoCAD."""
        pass

    @abstractmethod
    def create_circle(self, center: tuple, radius: float) -> Any:
        """Create a circle entity."""
        pass

    @abstractmethod
    def create_line(self, start_point: tuple, end_point: tuple) -> Any:
        """Create a line entity."""
        pass

    @abstractmethod
    def create_polyline(self, points: list) -> Any:
        """Create a polyline entity."""
        pass

    @abstractmethod
    def create_arc(
        self, center: tuple, radius: float, start_angle: float, end_angle: float
    ) -> Any:
        """Create an arc entity."""
        pass

    @abstractmethod
    def create_region(self, objects: list) -> Any:
        """Create a region from a list of objects."""
        pass

    @abstractmethod
    def create_extruded_solid(self, profile: Any, height: float, taper_angle: float = 0) -> Any:
        """Create an extruded solid from a profile."""
        pass

    @abstractmethod
    def create_cylinder(self, center: tuple, radius: float, height: float) -> Any:
        """Create a cylinder solid."""
        pass

    @abstractmethod
    def create_helix(
        self,
        center: tuple,
        base_radius: float,
        top_radius: float,
        height: float,
        turns: float,
        axis_vector: tuple = (0, 0, 1)
    ) -> Any:
        """Create a helix entity."""
        pass

    @abstractmethod
    def add_text(self, text: str, position: tuple, height: float = 0.125) -> Any:
        """Add text annotation to the drawing."""
        pass

    @abstractmethod
    def add_dimension(self, point1: tuple, point2: tuple, dimension_line_point: tuple, text: Optional[str] = None) -> Any:
        """Add linear dimension between two points."""
        pass

    @abstractmethod
    def create_layer(self, layer_name: str, color: int = 7) -> Any:
        """Create a new layer with the specified name and color."""
        pass

    @abstractmethod
    def set_active_layer(self, layer_name: str) -> None:
        """Set the active layer by name."""
        pass

    @abstractmethod
    def select_entities_by_layer(self, layer_name: str) -> Any:
        """Select all entities on the specified layer."""
        pass

    @abstractmethod
    def send_command(self, command: str) -> None:
        """Send a command string to AutoCAD."""
        pass

    @abstractmethod
    def create_variant_array(self, data: list) -> Any:
        """Create a VARIANT array for COM interface."""
        pass

    @abstractmethod
    def new_drawing(self) -> None:
        """Create a new default AutoCAD drawing."""
        pass


class RealAutoCADInterface(AutoCADInterface):
    """
    Real AutoCAD implementation using coordinated components.
    
    Coordinates 4 independent components for Real mode operations:
    - ConnectionManagementComponent: Connection lifecycle
    - GeometryCreationComponent: Basic geometry creation
    - EntityOperationsComponent: Complex entity operations
    - LayerManagementComponent: Layer operations
    
    Maintains 100% backward compatibility with existing interface.
    """

    def __init__(self, max_retries: int = 3, retry_delay: float = 1.0):
        """
        Initialize real AutoCAD interface with coordinated components.
        
        Args:
            max_retries: Maximum connection retry attempts
            retry_delay: Delay between retry attempts in seconds
        """
        self.logger = get_logger(__name__ + '.RealAutoCAD')
        
        # Initialize Real mode components only
        self.connection_component = ConnectionManagementComponent(self)
        self.geometry_entity_component = GeometryAndEntityComponent(self)
        self.layer_component = LayerManagementComponent(autocad_interface=self)
        self.mock_component = None  # Not used in Real mode
        
        # Connection configuration
        self.connection_config = ConnectionConfigDTO(
            max_retries=max_retries,
            retry_delay=retry_delay
        )
        
        # State tracking for backward compatibility
        self._autocad_objects: Optional[AutoCADObjectsDTO] = None
        self._is_connected = False
        
        self.logger.info(f"RealAutoCADInterface initialized with coordinated components "
                         f"(max_retries={max_retries}, retry_delay={retry_delay}s)")

    def _to_3d_point(self, point: tuple) -> tuple:
        """Convert 2D/3D point to standardized 3D tuple."""
        return (point[0], point[1], point[2] if len(point) > 2 else 0.0)

    def _handle_creation(self, dto: Any, component_method: callable, geometry_type: str, operation: str = "create") -> Any:
        """Helper to handle entity creation, validation, and errors."""
        try:
            result = component_method(dto)
            if result.success:
                return result.entity_handle if hasattr(result, 'entity_handle') else result.layer_handle
            else:
                raise GenerationError(
                    result.error_message or f"{geometry_type.capitalize()} {operation} failed",
                    geometry_type=geometry_type,
                    operation=operation
                )
        except GenerationError:
            raise
        except Exception as e:
            error_msg = f"Failed to {operation} {geometry_type}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg, geometry_type=geometry_type, operation=operation)

    def _handle_operation(self, dto: Any, component_method: callable, geometry_type: str, operation: str) -> None:
        """Helper to handle operations without return values, with validation and errors."""
        try:
            result = component_method(dto)
            if not result.success:
                raise GenerationError(
                    result.error_message or f"{geometry_type.capitalize()} {operation} failed",
                    geometry_type=geometry_type,
                    operation=operation
                )
        except GenerationError:
            raise
        except Exception as e:
            error_msg = f"Failed to {operation} {geometry_type}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg, geometry_type=geometry_type, operation=operation)

    def _handle_selection(self, dto: Any, component_method: callable, geometry_type: str, operation: str) -> Any:
        """Helper to handle selection operations, with validation and errors."""
        try:
            result = component_method(dto)
            if result.success:
                return result.selected_entities
            else:
                raise GenerationError(
                    result.error_message or f"{geometry_type.capitalize()} {operation} failed",
                    geometry_type=geometry_type,
                    operation=operation
                )
        except GenerationError:
            raise
        except Exception as e:
            error_msg = f"Failed to {operation} {geometry_type}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg, geometry_type=geometry_type, operation=operation)

    @property
    def model_space(self):
        """Provide access to model space for backward compatibility."""
        if self._autocad_objects and self._autocad_objects.model_space:
            return self._autocad_objects.model_space
        return None

    @property
    def acad_app(self):
        """Provide access to AutoCAD application for backward compatibility."""
        if self._autocad_objects and self._autocad_objects.application:
            return self._autocad_objects.application
        return None

    @property
    def application(self):
        """Provide access to AutoCAD application for layer management compatibility."""
        if self._autocad_objects and self._autocad_objects.application:
            return self._autocad_objects.application
        return None

    @property
    def acad_doc(self):
        """Provide access to AutoCAD document for backward compatibility."""
        if self._autocad_objects and self._autocad_objects.document:
            return self._autocad_objects.document
        return None
    
    def set_ucs_to_world(self) -> None:
        """Set UCS to World coordinate system for consistent geometry placement."""
        try:
            if self._autocad_objects and self._autocad_objects.document:
                doc = self._autocad_objects.document
                doc.SendCommand("UCS World\n")
                time.sleep(0.1)  # Allow command processing
                # Verify UCS was set
                current_ucs = doc.GetVariable("UCSNAME")
                if current_ucs and current_ucs.lower() != "world":
                    self.logger.warning(f"UCS verification failed: expected 'World' or empty, got '{current_ucs}'")
                self.logger.debug("UCS set to World coordinate system via SendCommand")
            else:
                self.logger.warning("Cannot set UCS to World - application or document not available")
        except Exception as e:
            error_msg = f"Failed to set UCS to World: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

    def connect(self) -> bool:
        """
        Connect to AutoCAD using connection management component.
        
        Returns:
            bool: True if connected successfully
        """
        try:
            self.logger.info("Establishing AutoCAD connection via ConnectionManagementComponent")
            
            # Delegate to connection component
            connection_result = self.connection_component.establish_connection(self.connection_config)
            
            if connection_result.success:
                # Update state and retrieve AutoCAD objects
                self._is_connected = True
                self._autocad_objects = self.connection_component.get_autocad_objects()
                self.logger.info(f"AutoCAD connection established successfully "
                                 f"(ID: {connection_result.connection_id}, "
                                 f"version: {connection_result.autocad_version})")
                return True
            else:
                self._is_connected = False
                error_msg = f"Connection failed: {connection_result.error_message}"
                self.logger.error(error_msg)
                raise AutoCADConnectionError(error_msg, is_mock_mode=False)
                
        except AutoCADConnectionError:
            raise
        except Exception as e:
            self._is_connected = False
            error_msg = f"Connection establishment failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

    def mirror_all_entities_user_style(self) -> bool:
        """
        Mirror all entities using fully automated COM API calls (no user interaction required).

        Creates counter-clockwise spiral from clockwise by mirroring around YZ plane.
        This replaces the interactive SendCommand approach with direct COM manipulation.

        Process:
        1. Get all entities from ModelSpace programmatically
        2. Calculate mirror axis (YZ plane through origin: points (0,0,0) and (0,1,0))
        3. Mirror each entity using COM Mirror() method
        4. Delete original entities programmatically

        Returns:
            bool: True if mirror operation succeeded
        """
        try:
            self.logger.info("Starting automated COM API mirror operation")

            if not self._autocad_objects or not self._autocad_objects.document:
                raise AutoCADConnectionError("No AutoCAD connection available for mirror operation")

            doc = self._autocad_objects.document
            model_space = doc.ModelSpace

            # Step 1: Get all entities from ModelSpace
            self.logger.debug("Collecting all entities from ModelSpace")
            entities_to_mirror = []

            # Iterate through ModelSpace to collect all entities
            entity_count = model_space.Count
            self.logger.debug(f"Found {entity_count} entities in ModelSpace")

            for i in range(entity_count):
                try:
                    entity = model_space.Item(i)
                    entities_to_mirror.append(entity)
                except Exception as e:
                    self.logger.warning(f"Could not access entity {i}: {e}")
                    continue

            if not entities_to_mirror:
                self.logger.warning("No entities found to mirror")
                return True  # Not an error condition

            self.logger.info(f"Collected {len(entities_to_mirror)} entities for mirroring")

            # Step 2: Define mirror axis points (YZ plane through origin)
            # Mirror across YZ plane: first point at origin, second point on Y-axis
            import win32com.client
            import pythoncom

            # Create VARIANT arrays for mirror points
            mirror_point1 = win32com.client.VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8,
                [0.0, 0.0, 0.0]  # Origin point
            )
            mirror_point2 = win32com.client.VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8,
                [0.0, 1.0, 0.0]  # Point on Y-axis
            )

            # Step 3: Mirror each entity and collect originals for deletion
            mirrored_entities = []
            original_entities = []

            self.logger.debug("Mirroring entities using COM Mirror() method")

            for i, entity in enumerate(entities_to_mirror):
                try:
                    # Mirror the entity - this creates a new mirrored copy
                    mirrored_entity = entity.Mirror(mirror_point1, mirror_point2)
                    mirrored_entities.append(mirrored_entity)
                    original_entities.append(entity)

                    if i % 10 == 0:  # Log progress every 10 entities
                        self.logger.debug(f"Mirrored {i+1}/{len(entities_to_mirror)} entities")

                except Exception as e:
                    self.logger.warning(f"Failed to mirror entity {i}: {e}")
                    continue

            self.logger.info(f"Successfully mirrored {len(mirrored_entities)} entities")

            # Step 4: Delete original entities
            self.logger.debug("Deleting original entities")
            deleted_count = 0

            for i, entity in enumerate(original_entities):
                try:
                    entity.Delete()
                    deleted_count += 1
                except Exception as e:
                    self.logger.warning(f"Failed to delete original entity {i}: {e}")
                    continue

            self.logger.info(f"Deleted {deleted_count} original entities")

            # Step 5: Update display
            try:
                doc.Regen(0)  # Regenerate the display
            except Exception as e:
                self.logger.warning(f"Display regeneration failed: {e}")

            self.logger.info("Automated COM API mirror operation completed successfully")
            return True

        except Exception as e:
            error_msg = f"Automated COM API mirror operation failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return False

    def disconnect(self) -> None:
        """Disconnect from AutoCAD using connection management component."""
        try:
            self.logger.info("Disconnecting from AutoCAD via ConnectionManagementComponent")
            
            # Delegate to connection component
            disconnect_result = self.connection_component.disconnect_from_autocad()
            
            # Reset state regardless of result
            self._is_connected = False
            self._autocad_objects = None
            
            if not disconnect_result.success and disconnect_result.error_message:
                self.logger.warning(f"Disconnection had issues: {disconnect_result.error_message}")
            else:
                self.logger.info("AutoCAD disconnection completed successfully")
                
        except Exception as e:
            # Reset state even on exception
            self._is_connected = False
            self._autocad_objects = None
            self.logger.warning(f"Disconnection error (state reset): {str(e)}")

    def is_connected(self) -> bool:
        """
        Check if connected to AutoCAD using health status.
        
        Returns:
            bool: True if connected and responsive
        """
        try:
            if not self._is_connected:
                return False
            
            # Use connection component health check
            health_status = self.connection_component.check_health_status()
            return health_status.is_connected and health_status.is_responsive
            
        except Exception as e:
            self.logger.debug(f"Connection check failed: {str(e)}")
            return False

    def create_circle(self, center: tuple, radius: float) -> Any:
        circle_params = CircleCreationDTO(
            center=self._to_3d_point(center),
            radius=radius
        )
        return self._handle_creation(circle_params, self.geometry_entity_component.create_circle_entity, "circle")

    def create_line(self, start_point: tuple, end_point: tuple) -> Any:
        line_params = LineCreationDTO(
            start_point=self._to_3d_point(start_point),
            end_point=self._to_3d_point(end_point)
        )
        return self._handle_creation(line_params, self.geometry_entity_component.create_line_entity, "line")

    def create_polyline(self, points: list) -> Any:
        polyline_points = [self._to_3d_point(point) for point in points]
        polyline_params = PolylineCreationDTO(points=polyline_points)
        return self._handle_creation(polyline_params, self.geometry_entity_component.create_polyline_entity, "polyline")

    def create_arc(self, center: tuple, radius: float, start_angle: float, end_angle: float) -> Any:
        arc_params = ArcCreationDTO(
            center=self._to_3d_point(center),
            radius=radius,
            start_angle=start_angle,
            end_angle=end_angle
        )
        return self._handle_creation(arc_params, self.geometry_entity_component.create_arc_entity, "arc")

    def create_region(self, objects: list) -> Any:
        region_params = RegionCreationDTO(source_objects=objects)
        return self._handle_creation(region_params, self.geometry_entity_component.create_region_from_objects, "region")

    def create_extruded_solid(self, profile: Any, height: float, taper_angle: float = 0) -> Any:
        extrusion_params = ExtrusionDTO(
            profile_entity=profile,
            height=height,
            taper_angle=taper_angle
        )
        return self._handle_creation(extrusion_params, self.geometry_entity_component.create_extruded_solid, "solid")

    def create_cylinder(self, center: tuple, radius: float, height: float) -> Any:
        """
        Create cylinder in AutoCAD.
        
        Args:
            center: (x, y, z) center point
            radius: Cylinder radius
            height: Cylinder height
            
        Returns:
            AutoCAD cylinder entity
            
        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

        try:
            # Convert to VARIANT array for AutoCAD
            if hasattr(self, '_convert_to_variant_array'):
                # Use the helper method if available
                center_variant = self._convert_to_variant_array(center)
            else:
                # Manual conversion
                import win32com.client
                import pythoncom
                center_variant = win32com.client.VARIANT(
                    pythoncom.VT_ARRAY | pythoncom.VT_R8,
                    [float(center[0]), float(center[1]), float(center[2])]
                )
            
            # Create the cylinder using AutoCAD COM interface
            model_space = self._autocad_objects.document.ModelSpace
            cylinder = model_space.AddCylinder(center_variant, radius, height)
            
            self.logger.debug(f"Created AutoCAD cylinder at center={center}, radius={radius}, height={height}")
            return cylinder
            
        except Exception as e:
            error_msg = f"Failed to create AutoCAD cylinder: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(error_msg, input_values={"center": center, "radius": radius, "height": height})

    def create_helix(self, center: tuple, base_radius: float, top_radius: float, 
                     height: float, turns: float, axis_vector: tuple = (0, 0, 1)) -> Any:
        helix_params = HelixCreationDTO(
            center=self._to_3d_point(center),
            base_radius=base_radius,
            top_radius=top_radius,
            height=height,
            turns=turns,
            axis_vector=axis_vector
        )
        return self._handle_creation(helix_params, self.geometry_entity_component.create_helix_entity, "helix")

    def add_text(self, text: str, position: tuple, height: float = 0.125) -> Any:
        text_params = TextCreationDTO(
            text_content=text,
            position=self._to_3d_point(position),
            height=height
        )
        return self._handle_creation(text_params, self.geometry_entity_component.create_text_annotation, "text")

    def add_dimension(self, point1: tuple, point2: tuple, dimension_line_point: tuple, text: Optional[str] = None) -> Any:
        dimension_params = DimensionDTO(
            point1=self._to_3d_point(point1),
            point2=self._to_3d_point(point2),
            dimension_line_point=self._to_3d_point(dimension_line_point),
            text_override=text
        )
        return self._handle_creation(dimension_params, self.geometry_entity_component.create_linear_dimension, "dimension")

    def create_layer(self, layer_name: str, color: int = 7) -> Any:
        layer_params = LayerCreationDTO(
            layer_name=layer_name,
            color=color
        )
        return self._handle_creation(layer_params, self.layer_component.create_autocad_layer, "layer")

    def set_active_layer(self, layer_name: str) -> None:
        activation_params = LayerActivationDTO(
            layer_name=layer_name,
            create_if_missing=True
        )
        self._handle_operation(activation_params, self.layer_component.activate_layer, "layer", "activate")

    def select_entities_by_layer(self, layer_name: str) -> Any:
        selection_params = LayerSelectionDTO(layer_name=layer_name)
        return self._handle_selection(selection_params, self.layer_component.select_entities_by_layer, "selection", "select_by_layer")

    def send_command(self, command: str) -> None:
        command_params = CommandDTO(command_string=command)
        self._handle_operation(command_params, self.layer_component.send_autocad_command, "command", "send")

    def create_variant_array(self, data: list) -> Any:
        """
        Create a VARIANT array for COM interface.
 
        Args:
            data: List of data to convert to VARIANT array
 
        Returns:
            VARIANT array for AutoCAD COM operations
        """
        try:
            import win32com.client
            import win32com.client as win32
            import pythoncom
            
            if isinstance(data, (list, tuple)):
                if len(data) == 0:
                    return win32.VARIANT(pythoncom.VT_EMPTY, None)
                
                # Debug: Log what we're trying to convert
                self.logger.debug(f"Creating variant array for {len(data)} items")
                for i, item in enumerate(data):
                    self.logger.debug(f"  Item {i}: type={type(item)}, has_Handle={hasattr(item, 'Handle')}")
                
                # Check if data is numeric or objects
                if all(isinstance(item, (int, float)) for item in data):
                    # Numeric array (coordinates)
                    self.logger.debug("Creating numeric variant array (VT_R8)")
                    variant_data = win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)
                elif all(hasattr(item, 'Handle') or str(type(item)).find('CDispatch') >= 0 for item in data):
                    # Object array (entities) - check for Handle attribute or CDispatch type
                    self.logger.debug("Creating object variant array (VT_DISPATCH)")
                    variant_data = win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, data)
                else:
                    # Mixed or unknown - try object array first for AutoCAD entities
                    self.logger.debug("Unknown data type - trying object variant array (VT_DISPATCH)")
                    try:
                        variant_data = win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_DISPATCH, data)
                    except Exception as e:
                        self.logger.debug(f"VT_DISPATCH failed: {e}, falling back to VT_R8")
                        variant_data = win32.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, data)
                return variant_data
            else:
                # Single value - convert to appropriate type
                if isinstance(data, (int, float)):
                    return win32.VARIANT(pythoncom.VT_R8, data)
                else:
                    return win32.VARIANT(pythoncom.VT_DISPATCH, data)
                
        except Exception as e:
            error_msg = f"Failed to create variant array: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            # Return data as-is as fallback
            return data

    def new_drawing(self) -> None:
        """Create a new AutoCAD drawing."""
        try:
            self.logger.info("Creating new AutoCAD drawing")
            if hasattr(self, 'acad_doc') and self.acad_doc:
                # Use SendCommand to create new drawing
                self.send_command("._NEW ")
                self.logger.info("New AutoCAD drawing created successfully")
            else:
                raise AutoCADConnectionError("Not connected to AutoCAD")
        except Exception as e:
            error_msg = f"Failed to create new AutoCAD drawing: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg)


class MockAutoCADInterface(AutoCADInterface):
    """
    Mock AutoCAD implementation using mock interface component.
    
    Uses a single MockInterfaceComponent to handle all mock operations
    with comprehensive simulation and testing support.
    
    Maintains 100% backward compatibility with existing interface.
    """

    def __init__(self):
        """Initialize mock AutoCAD interface with mock component."""
        self.logger = get_logger(__name__ + '.MockAutoCAD')
        
        # Initialize Mock component only
        self.mock_component = MockInterfaceComponent()
        
        # All other components are None in Mock mode
        self.connection_component = None
        self.geometry_component = None
        self.entity_component = None
        self.layer_component = None
        
        # State tracking
        self._is_connected = False
        self._mock_entities = []
        
        self.logger.info("MockAutoCADInterface initialized with MockInterfaceComponent")

    @property
    def entities(self):
        """Return mock entities list for compatibility with center_pole_module detection."""
        return self._mock_entities

    def connect(self) -> bool:
        """Connect to mock AutoCAD (always succeeds)."""
        self._is_connected = True
        self.logger.info("Mock AutoCAD connected")
        return True

    def disconnect(self) -> None:
        """Disconnect from mock AutoCAD."""
        self._is_connected = False
        self.logger.info("Mock AutoCAD disconnected")

    def is_connected(self) -> bool:
        """Check if connected to mock AutoCAD."""
        return self._is_connected

    def _to_3d_point(self, point: tuple) -> tuple:
        """Convert 2D/3D point to standardized 3D tuple."""
        return (point[0], point[1], point[2] if len(point) > 2 else 0.0)

    def _simulate_creation(self, entity_type: str, parameters: dict, geometry_type: str, 
                           operation: str = "create", return_list: bool = False) -> Any:
        """Helper to simulate entity creation, validation, and errors."""
        try:
            entity_params = MockEntityDTO(
                entity_type=entity_type,
                parameters=parameters
            )
            
            result = self.mock_component.simulate_entity_creation(entity_params)
            
            if result.success:
                # Return the full mock entity data, not just mock_data
                # This ensures entity_type and other fields are available for testing
                full_entity = {
                    'entity_id': result.mock_entity_id,
                    'entity_type': entity_type,
                    'parameters': parameters,
                    'layer_name': 'Layer0',  # Default layer
                    'color': 256,  # ByLayer
                    'creation_time': time.time(),
                    'is_valid': True,
                    **result.mock_data  # Include the mock_data fields
                }
                self._mock_entities.append(full_entity)
                return [full_entity] if return_list else full_entity
            else:
                raise GenerationError(
                    result.error_message or f"Mock {geometry_type} {operation} failed",
                    geometry_type=geometry_type,
                    operation=operation
                )
                
        except GenerationError:
            raise
        except Exception as e:
            error_msg = f"Failed to {operation} mock {geometry_type}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg, geometry_type=geometry_type, operation=operation)

    def _simulate_operation(self, entity_type: str, parameters: dict, geometry_type: str, operation: str) -> None:
        """Helper to simulate operations without return values, with validation and errors."""
        try:
            entity_params = MockEntityDTO(
                entity_type=entity_type,
                parameters=parameters
            )
            
            result = self.mock_component.simulate_entity_creation(entity_params)
            
            if not result.success:
                raise GenerationError(
                    result.error_message or f"Mock {geometry_type} {operation} failed",
                    geometry_type=geometry_type,
                    operation=operation
                )
                
        except GenerationError:
            raise
        except Exception as e:
            error_msg = f"Failed to {operation} mock {geometry_type}: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg, geometry_type=geometry_type, operation=operation)

    @property
    def model_space(self):
        """Provide mock model space for backward compatibility."""
        return None  # Mock mode returns None for properties

    @property
    def acad_app(self):
        """Provide mock AutoCAD application for backward compatibility."""
        return None  # Mock mode returns None for properties

    @property
    def acad_doc(self):
        """Provide mock AutoCAD document for backward compatibility."""
        return None  # Mock mode returns None for properties

    def connect(self) -> bool:
        """Connect using mock interface component."""
        try:
            self.logger.info("Establishing mock AutoCAD connection")
            
            # Use mock component for connection
            connection_params = MockConnectionDTO()
            result = self.mock_component.simulate_connection(connection_params)
            
            if result.success:
                self._is_connected = True
                self.logger.info("Mock AutoCAD connection established successfully")
                return True
            else:
                self._is_connected = False
                error_msg = result.error_message or "Mock connection failed"
                self.logger.error(error_msg)
                raise AutoCADConnectionError(error_msg, is_mock_mode=True)
                
        except AutoCADConnectionError:
            raise
        except Exception as e:
            self._is_connected = False
            error_msg = f"Mock connection failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise AutoCADConnectionError(error_msg, is_mock_mode=True)

    def mirror_all_entities_user_style(self) -> bool:
        """
        Mirror all entities using the typical user approach:
        1. Select everything
        2. Mirror with delete original
        3. Move back to (0,0,0)
        """
        try:
            self.logger.info("Simulating user-style mirror operation (select all, mirror, move)")

            # Simulate selecting all entities
            all_entities = [e for e in self.entities if e.get('is_valid', True)]

            if not all_entities:
                self.logger.warning("No entities to mirror")
                return False

            # Simulate mirror operation - update coordinates for YZ plane mirror
            for entity in all_entities:
                if 'center' in entity:
                    x, y, z = entity['center']
                    entity['center'] = (-x, y, z)  # Mirror across YZ plane
                elif 'start_point' in entity and 'end_point' in entity:
                    # Mirror line endpoints
                    x1, y1, z1 = entity['start_point']
                    x2, y2, z2 = entity['end_point']
                    entity['start_point'] = (-x1, y1, z1)
                    entity['end_point'] = (-x2, y2, z2)
                elif 'points' in entity:
                    # Mirror polyline points
                    mirrored_points = []
                    for x, y, z in entity['points']:
                        mirrored_points.append((-x, y, z))
                    entity['points'] = mirrored_points

            # Add metadata to track the mirror operation
            for entity in all_entities:
                entity['mirrored'] = True
                entity['mirror_operation'] = 'user_style_yz_plane'

            self.logger.info(f"Mock mirror operation completed on {len(all_entities)} entities")
            return True

        except Exception as e:
            self.logger.error(f"Mock mirror operation failed: {e}")
            return False

    def disconnect(self) -> None:
        """Disconnect from mock AutoCAD."""
        try:
            self.logger.info("Disconnecting from mock AutoCAD")
            self._is_connected = False
            self._mock_entities.clear()
            self.logger.info("Mock AutoCAD disconnection completed")
        except Exception as e:
            self.logger.warning(f"Mock disconnection warning: {str(e)}")

    def is_connected(self) -> bool:
        """Check mock connection status."""
        return self._is_connected

    def create_circle(self, center: tuple, radius: float) -> Any:
        parameters = {"center": center, "radius": radius}
        return self._simulate_creation("circle", parameters, "circle")

    def create_line(self, start_point: tuple, end_point: tuple) -> Any:
        parameters = {"start_point": start_point, "end_point": end_point}
        return self._simulate_creation("line", parameters, "line")

    def create_polyline(self, points: list) -> Any:
        parameters = {"points": points}
        return self._simulate_creation("polyline", parameters, "polyline")

    def create_arc(self, center: tuple, radius: float, start_angle: float, end_angle: float) -> Any:
        parameters = {
            "center": center, "radius": radius,
            "start_angle": start_angle, "end_angle": end_angle
        }
        return self._simulate_creation("arc", parameters, "arc")

    def create_region(self, objects: list) -> Any:
        parameters = {"source_objects": objects}
        return self._simulate_creation("region", parameters, "region", return_list=True)

    def create_extruded_solid(self, profile: Any, height: float, taper_angle: float = 0) -> Any:
        parameters = {"profile_entity": profile, "height": height}
        return self._simulate_creation("solid", parameters, "solid")

    def create_cylinder(self, center: tuple, radius: float, height: float) -> Dict[str, Any]:
        """Simulate cylinder creation."""
        try:
            self.logger.debug(f"Creating mock cylinder: center={center}, radius={radius}, height={height}")
            
            # Validate inputs
            if radius <= 0 or height <= 0:
                raise GeometryError(
                    f"Invalid cylinder dimensions: radius={radius}, height={height}",
                    calculation="cylinder_validation",
                    input_values={"center": center, "radius": radius, "height": height}
                )
            
            entity = {
                "type": "cylinder",
                "center": center,
                "radius": radius,
                "height": height,
                "id": len(self._mock_entities),
                "created_at": time.time()
            }
            
            self._mock_entities.append(entity)
            self.logger.debug(f"Mock cylinder entity created: {entity}")
            return entity
            
        except Exception as e:
            error_msg = f"Failed to create mock cylinder: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(error_msg, input_values={"center": center, "radius": radius, "height": height})

    def create_helix(self, center: tuple, base_radius: float, top_radius: float, 
                     height: float, turns: float, axis_vector: tuple = (0, 0, 1)) -> Any:
        parameters = {
            "center": center, "base_radius": base_radius, "top_radius": top_radius,
            "height": height, "turns": turns, "axis_vector": axis_vector
        }
        return self._simulate_creation("helix", parameters, "helix")

    def add_text(self, text: str, position: tuple, height: float = 0.125) -> Any:
        parameters = {"text_string": text, "insertion_point": position, "height": height}
        return self._simulate_creation("text", parameters, "text")

    def add_dimension(self, point1: tuple, point2: tuple, dimension_line_point: tuple, text: Optional[str] = None) -> Any:
        parameters = {
            "point1": point1, "point2": point2, 
            "dimension_line_point": dimension_line_point,
            "text_override": text
        }
        return self._simulate_creation("dimension", parameters, "dimension")

    def create_layer(self, layer_name: str, color: int = 7) -> Any:
        parameters = {"layer_name": layer_name, "color": color}
        return self._simulate_creation("layer", parameters, "layer")

    def set_active_layer(self, layer_name: str) -> None:
        parameters = {"layer_name": layer_name}
        self._simulate_operation("layer_activation", parameters, "layer", "activate")

    def select_entities_by_layer(self, layer_name: str) -> Any:
        """Select mock entities by layer using mock interface component."""
        try:
            # Filter mock entities by layer name
            selected = [entity for entity in self._mock_entities 
                        if entity.get("layer") == layer_name]
            self.logger.debug(f"Selected {len(selected)} mock entities on layer '{layer_name}'")
            return selected
            
        except Exception as e:
            error_msg = f"Failed to select mock entities by layer: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GenerationError(error_msg, geometry_type="selection", operation="select_by_layer")

    def send_command(self, command: str) -> None:
        parameters = {"command": command}
        self._simulate_operation("command", parameters, "command", "send")

    def get_entities(self) -> List[Any]:
        """Get all mock entities for testing compatibility."""
        return self._mock_entities.copy()

    def create_variant_array(self, data: list) -> Any:
        """Create mock variant array - just return the data."""
        return data

    def new_drawing(self) -> None:
        """Create a new mock drawing."""
        try:
            self.logger.info("Creating new mock drawing")
            # Clear all mock entities to simulate new drawing
            self._mock_entities.clear()
            self.logger.info("New mock drawing created successfully")
        except Exception as e:
            self.logger.error(f"Failed to create new mock drawing: {e}")
            raise GenerationError(f"Failed to create new mock drawing: {str(e)}")


def create_autocad_interface() -> AutoCADInterface:
    """
    Factory function to create appropriate AutoCAD interface based on environment.
    Enhanced with Git Bash environment validation based on Original_UnAltered proven pattern.
    
    Detects Mock/Real mode from environment and creates the appropriate coordinated
    interface implementation with full backward compatibility.
    
    Returns:
        AutoCADInterface: Mock or Real coordinated interface
    """
    logger = get_logger(__name__)
    mock_mode = os.getenv("AUTOCAD_MOCK_MODE", "false").lower() == "true"

    if mock_mode:
        logger.info("Creating Coordinated Mock AutoCAD Interface")
        logger.info("Mock mode works in any shell environment")
        return MockAutoCADInterface()
    else:
        logger.info("Creating Coordinated Real AutoCAD Interface")
        
        # Validate Git Bash environment for real AutoCAD (based on Original_UnAltered success pattern)
        git_bash_indicators = ['MSYSTEM', 'MINGW_PREFIX', 'SHELL']
        detected_indicators = [var for var in git_bash_indicators if var in os.environ]
        in_git_bash = len(detected_indicators) > 0
        
        if not in_git_bash:
            logger.warning("⚠️  Real AutoCAD mode requested but not in Git Bash environment")
            logger.warning("   This may cause COM registration errors ('Invalid class string')")
            logger.warning("   Original_UnAltered achieved 82.6% success rate with Git Bash")
            logger.warning("   Recommend using launcher: core/UI/launch_ui_direct.bat")
        else:
            logger.info("✅ Git Bash environment detected - AutoCAD COM ready")
            logger.info(f"   Detected indicators: {detected_indicators}")
            logger.info("   Using proven environment that achieved 82.6% success rate")
        
        return RealAutoCADInterface()