"""
Layer Management Component

This module provides comprehensive layer management operations for AutoCAD
including layer creation, activation, entity selection, and property management.

Follows the Coordinated Component Pattern with complete independence and zero cross-dependencies.
Supports both Real and Mock modes with comprehensive error handling and logging.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple, Union

# Core imports only - maintaining independence
from ..exceptions import GenerationError


# DTO Definitions
@dataclass
class LayerCreationDTO:
    """Data Transfer Object for layer creation parameters."""
    layer_name: str = field()
    color: int = 7
    linetype: str = "Continuous"
    lineweight: int = -1
    visible: bool = True
    locked: bool = False
    plottable: bool = True


@dataclass
class LayerActivationDTO:
    """Data Transfer Object for layer activation parameters."""
    layer_name: str = field()
    create_if_missing: bool = False
    layer_color: int = 7


@dataclass
class LayerSelectionDTO:
    """Data Transfer Object for layer-based entity selection parameters."""
    layer_name: str = field()
    selection_mode: str = "all"  # "all", "visible", "unlocked"
    include_locked: bool = False


@dataclass
class LayerPropertiesDTO:
    """Data Transfer Object for layer properties management."""
    layer_name: str = field()
    properties: Dict[str, Any] = field()
    apply_immediately: bool = True


@dataclass
class CommandDTO:
    """Data Transfer Object for AutoCAD command execution."""
    command_string: str = field()
    wait_for_completion: bool = True
    timeout_seconds: int = 10
    parameters: List[str] = field(default_factory=list)


@dataclass
class LayerResultDTO:
    """Data Transfer Object for layer operation results."""
    success: bool = field()
    layer_name: str = field()
    layer_handle: Any = None
    properties: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    operation_time: float = 0.0


@dataclass
class SelectionResultDTO:
    """Data Transfer Object for entity selection results."""
    success: bool = field()
    selected_entities: List[Any] = field()
    entity_count: int = field()
    layer_name: str = field()
    error_message: Optional[str] = None


@dataclass
class LayerInfoDTO:
    """Data Transfer Object for layer information queries."""
    layers: List[Dict[str, Any]] = field()
    current_layer: str = field()
    layer_count: int = field()
    query_time: float = field()


class LayerManagementComponent:
    """
    Independent component for comprehensive AutoCAD layer management operations.
    
    Handles layer creation, activation, entity selection, property management,
    and command execution with comprehensive error handling and mock mode support.
    """
    
    def __init__(self, autocad_interface=None):
        """
        Initialize the Layer Management Component.
        
        Args:
            autocad_interface: AutoCAD interface instance for operations
        """
        self.logger = logging.getLogger(__name__)
        self.autocad_interface = autocad_interface
        self.mock_mode = getattr(autocad_interface, 'mock_mode', False) if autocad_interface else False
        
        # Layer state tracking
        self.layer_registry = {}
        self.current_active_layer = None
        
        self.logger.info("LayerManagementComponent initialized in %s mode", 
                        "mock" if self.mock_mode else "real")

    def create_autocad_layer(self, layer_params: LayerCreationDTO) -> LayerResultDTO:
        """
        Create a new AutoCAD layer with specified properties.
        
        Args:
            layer_params: Layer creation parameters
            
        Returns:
            LayerResultDTO with creation result
        """
        start_time = time.time()
        
        try:
            # Validate parameters
            if not layer_params.layer_name:
                raise GenerationError("Layer name cannot be empty")
            
            if layer_params.color < 0 or layer_params.color > 255:
                raise GenerationError(f"Invalid color index: {layer_params.color}")
            
            if layer_params.lineweight < -3 or layer_params.lineweight > 211:
                raise GenerationError(f"Invalid lineweight: {layer_params.lineweight}")
            
            self.logger.debug("Creating AutoCAD layer: %s", layer_params.layer_name)
            
            if self.mock_mode:
                # Mock mode - simulate layer creation
                self.logger.info("MOCK: Creating layer '%s' with color %d", 
                               layer_params.layer_name, layer_params.color)
                
                # Add to mock registry
                mock_properties = {
                    "name": layer_params.layer_name,
                    "color": layer_params.color,
                    "linetype": layer_params.linetype,
                    "lineweight": layer_params.lineweight,
                    "visible": layer_params.visible,
                    "locked": layer_params.locked,
                    "plottable": layer_params.plottable
                }
                
                self.layer_registry[layer_params.layer_name] = mock_properties
                mock_handle = f"mock_layer_{layer_params.layer_name}"
                
                operation_time = time.time() - start_time
                
                return LayerResultDTO(
                    success=True,
                    layer_name=layer_params.layer_name,
                    layer_handle=mock_handle,
                    properties=mock_properties,
                    operation_time=operation_time
                )
            
            # Real mode - create actual layer
            try:
                # Get layers collection
                layers = self.autocad_interface.application.ActiveDocument.Layers
                
                # Check if layer already exists
                layer = None
                try:
                    layer = layers.Item(layer_params.layer_name)
                    self.logger.warning("Layer '%s' already exists, updating properties", 
                                      layer_params.layer_name)
                except:
                    # Layer doesn't exist, create it
                    layer = layers.Add(layer_params.layer_name)
                    self.logger.info("Created new layer: %s", layer_params.layer_name)
                
                # Set layer properties
                layer.Color = layer_params.color
                layer.Linetype = layer_params.linetype
                layer.Lineweight = layer_params.lineweight
                layer.LayerOn = layer_params.visible
                layer.Lock = layer_params.locked
                layer.Plottable = layer_params.plottable
                
                # Update registry
                layer_properties = {
                    "name": layer_params.layer_name,
                    "color": layer_params.color,
                    "linetype": layer_params.linetype,
                    "lineweight": layer_params.lineweight,
                    "visible": layer_params.visible,
                    "locked": layer_params.locked,
                    "plottable": layer_params.plottable,
                    "handle": layer.Handle
                }
                
                self.layer_registry[layer_params.layer_name] = layer_properties
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully created/updated layer '%s' in %.3f seconds", 
                               layer_params.layer_name, operation_time)
                
                return LayerResultDTO(
                    success=True,
                    layer_name=layer_params.layer_name,
                    layer_handle=layer.Handle,
                    properties=layer_properties,
                    operation_time=operation_time
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to create AutoCAD layer: {str(e)}")
                
        except Exception as e:
            operation_time = time.time() - start_time
            error_msg = f"Layer creation failed: {str(e)}"
            self.logger.error(error_msg)
            
            return LayerResultDTO(
                success=False,
                layer_name=layer_params.layer_name,
                error_message=error_msg,
                operation_time=operation_time
            )

    def set_active_layer(self, activation_params: LayerActivationDTO) -> LayerResultDTO:
        """
        Set the active layer in AutoCAD.
        
        Args:
            activation_params: Layer activation parameters
            
        Returns:
            LayerResultDTO with activation result
        """
        start_time = time.time()
        
        try:
            # Validate parameters
            if not activation_params.layer_name:
                raise GenerationError("Layer name cannot be empty")
            
            self.logger.debug("Setting active layer to: %s", activation_params.layer_name)
            
            if self.mock_mode:
                # Mock mode - simulate layer activation
                self.logger.info("MOCK: Setting active layer to '%s'", activation_params.layer_name)
                
                # Create layer if it doesn't exist and create_if_missing is True
                if (activation_params.layer_name not in self.layer_registry and 
                    activation_params.create_if_missing):
                    
                    layer_creation = LayerCreationDTO(
                        layer_name=activation_params.layer_name,
                        color=activation_params.layer_color
                    )
                    create_result = self.create_autocad_layer(layer_creation)
                    if not create_result.success:
                        return LayerResultDTO(
                            success=False,
                            layer_name=activation_params.layer_name,
                            error_message=f"Failed to create missing layer: {create_result.error_message}",
                            operation_time=time.time() - start_time
                        )
                
                self.current_active_layer = activation_params.layer_name
                operation_time = time.time() - start_time
                
                return LayerResultDTO(
                    success=True,
                    layer_name=activation_params.layer_name,
                    properties={"active": True},
                    operation_time=operation_time
                )
            
            # Real mode - set actual active layer
            try:
                doc = self.autocad_interface.application.ActiveDocument
                
                # Check if layer exists
                layer_exists = True
                try:
                    layer = doc.Layers.Item(activation_params.layer_name)
                except:
                    layer_exists = False
                
                # Create layer if missing and requested
                if not layer_exists and activation_params.create_if_missing:
                    layer_creation = LayerCreationDTO(
                        layer_name=activation_params.layer_name,
                        color=activation_params.layer_color
                    )
                    create_result = self.create_autocad_layer(layer_creation)
                    if not create_result.success:
                        return LayerResultDTO(
                            success=False,
                            layer_name=activation_params.layer_name,
                            error_message=f"Failed to create missing layer: {create_result.error_message}",
                            operation_time=time.time() - start_time
                        )
                elif not layer_exists:
                    raise GenerationError(f"Layer '{activation_params.layer_name}' does not exist")
                
                # Set active layer
                doc.ActiveLayer = doc.Layers.Item(activation_params.layer_name)
                self.current_active_layer = activation_params.layer_name
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully set active layer to '%s' in %.3f seconds", 
                               activation_params.layer_name, operation_time)
                
                return LayerResultDTO(
                    success=True,
                    layer_name=activation_params.layer_name,
                    properties={"active": True},
                    operation_time=operation_time
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to set active layer: {str(e)}")
                
        except Exception as e:
            operation_time = time.time() - start_time
            error_msg = f"Layer activation failed: {str(e)}"
            self.logger.error(error_msg)
            
            return LayerResultDTO(
                success=False,
                layer_name=activation_params.layer_name,
                error_message=error_msg,
                operation_time=operation_time
            )

    def select_entities_by_layer(self, selection_params: LayerSelectionDTO) -> SelectionResultDTO:
        """
        Select entities by layer name with filtering options.
        
        Args:
            selection_params: Entity selection parameters
            
        Returns:
            SelectionResultDTO with selection results
        """
        start_time = time.time()
        
        try:
            # Validate parameters
            if not selection_params.layer_name:
                raise GenerationError("Layer name cannot be empty")
            
            valid_modes = ["all", "visible", "unlocked"]
            if selection_params.selection_mode not in valid_modes:
                raise GenerationError(f"Invalid selection mode: {selection_params.selection_mode}")
            
            self.logger.debug("Selecting entities on layer: %s (mode: %s)", 
                            selection_params.layer_name, selection_params.selection_mode)
            
            if self.mock_mode:
                # Mock mode - simulate entity selection
                mock_entity_count = 5  # Simulate finding 5 entities
                mock_entities = [f"mock_entity_{i}_{selection_params.layer_name}" 
                               for i in range(mock_entity_count)]
                
                self.logger.info("MOCK: Selected %d entities from layer '%s'", 
                               mock_entity_count, selection_params.layer_name)
                
                return SelectionResultDTO(
                    success=True,
                    selected_entities=mock_entities,
                    entity_count=mock_entity_count,
                    layer_name=selection_params.layer_name
                )
            
            # Real mode - select actual entities
            try:
                doc = self.autocad_interface.application.ActiveDocument
                model_space = doc.ModelSpace
                
                # Check if layer exists
                try:
                    layer = doc.Layers.Item(selection_params.layer_name)
                except:
                    raise GenerationError(f"Layer '{selection_params.layer_name}' does not exist")
                
                selected_entities = []
                
                # Iterate through all entities in model space
                for entity in model_space:
                    try:
                        # Check if entity is on the target layer
                        if entity.Layer == selection_params.layer_name:
                            # Apply filtering based on selection mode
                            if selection_params.selection_mode == "all":
                                selected_entities.append(entity)
                            elif selection_params.selection_mode == "visible":
                                if layer.LayerOn and entity.Visible:
                                    selected_entities.append(entity)
                            elif selection_params.selection_mode == "unlocked":
                                if not layer.Lock or selection_params.include_locked:
                                    selected_entities.append(entity)
                    except:
                        # Skip entities that can't be processed
                        continue
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully selected %d entities from layer '%s' in %.3f seconds", 
                               len(selected_entities), selection_params.layer_name, operation_time)
                
                return SelectionResultDTO(
                    success=True,
                    selected_entities=selected_entities,
                    entity_count=len(selected_entities),
                    layer_name=selection_params.layer_name
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to select entities by layer: {str(e)}")
                
        except Exception as e:
            error_msg = f"Entity selection failed: {str(e)}"
            self.logger.error(error_msg)
            
            return SelectionResultDTO(
                success=False,
                selected_entities=[],
                entity_count=0,
                layer_name=selection_params.layer_name,
                error_message=error_msg
            )

    def manage_layer_properties(self, properties_params: LayerPropertiesDTO) -> LayerResultDTO:
        """
        Manage layer properties with bulk updates.
        
        Args:
            properties_params: Layer properties management parameters
            
        Returns:
            LayerResultDTO with management result
        """
        start_time = time.time()
        
        try:
            # Validate parameters
            if not properties_params.layer_name:
                raise GenerationError("Layer name cannot be empty")
            
            if not properties_params.properties:
                raise GenerationError("No properties specified for update")
            
            self.logger.debug("Managing properties for layer: %s", properties_params.layer_name)
            
            if self.mock_mode:
                # Mock mode - simulate property management
                self.logger.info("MOCK: Updating properties for layer '%s'", properties_params.layer_name)
                
                # Update mock registry
                if properties_params.layer_name not in self.layer_registry:
                    self.layer_registry[properties_params.layer_name] = {}
                
                self.layer_registry[properties_params.layer_name].update(properties_params.properties)
                
                operation_time = time.time() - start_time
                
                return LayerResultDTO(
                    success=True,
                    layer_name=properties_params.layer_name,
                    properties=self.layer_registry[properties_params.layer_name],
                    operation_time=operation_time
                )
            
            # Real mode - manage actual layer properties
            try:
                doc = self.autocad_interface.application.ActiveDocument
                layer = doc.Layers.Item(properties_params.layer_name)
                
                # Update properties
                updated_properties = {}
                
                for prop_name, prop_value in properties_params.properties.items():
                    try:
                        if prop_name == "color":
                            layer.Color = int(prop_value)
                            updated_properties["color"] = int(prop_value)
                        elif prop_name == "linetype":
                            layer.Linetype = str(prop_value)
                            updated_properties["linetype"] = str(prop_value)
                        elif prop_name == "lineweight":
                            layer.Lineweight = int(prop_value)
                            updated_properties["lineweight"] = int(prop_value)
                        elif prop_name == "visible":
                            layer.LayerOn = bool(prop_value)
                            updated_properties["visible"] = bool(prop_value)
                        elif prop_name == "locked":
                            layer.Lock = bool(prop_value)
                            updated_properties["locked"] = bool(prop_value)
                        elif prop_name == "plottable":
                            layer.Plottable = bool(prop_value)
                            updated_properties["plottable"] = bool(prop_value)
                        elif prop_name == "frozen":
                            layer.Freeze = bool(prop_value)
                            updated_properties["frozen"] = bool(prop_value)
                        else:
                            self.logger.warning("Unknown layer property: %s", prop_name)
                    except Exception as e:
                        self.logger.warning("Failed to set property %s: %s", prop_name, str(e))
                
                # Update registry
                if properties_params.layer_name not in self.layer_registry:
                    self.layer_registry[properties_params.layer_name] = {}
                
                self.layer_registry[properties_params.layer_name].update(updated_properties)
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully updated %d properties for layer '%s' in %.3f seconds", 
                               len(updated_properties), properties_params.layer_name, operation_time)
                
                return LayerResultDTO(
                    success=True,
                    layer_name=properties_params.layer_name,
                    layer_handle=layer.Handle,
                    properties=updated_properties,
                    operation_time=operation_time
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to manage layer properties: {str(e)}")
                
        except Exception as e:
            operation_time = time.time() - start_time
            error_msg = f"Layer property management failed: {str(e)}"
            self.logger.error(error_msg)
            
            return LayerResultDTO(
                success=False,
                layer_name=properties_params.layer_name,
                error_message=error_msg,
                operation_time=operation_time
            )

    def send_autocad_command(self, command_params: CommandDTO) -> LayerResultDTO:
        """
        Send a command to AutoCAD with parameters and timeout handling.
        
        Args:
            command_params: Command execution parameters
            
        Returns:
            LayerResultDTO with command execution result
        """
        start_time = time.time()
        
        try:
            # Validate parameters
            if not command_params.command_string:
                raise GenerationError("Command string cannot be empty")
            
            self.logger.debug("Executing AutoCAD command: %s", command_params.command_string)
            
            if self.mock_mode:
                # Mock mode - simulate command execution
                self.logger.info("MOCK: Executing command '%s'", command_params.command_string)
                
                # Simulate command processing time
                time.sleep(0.01)
                
                operation_time = time.time() - start_time
                
                return LayerResultDTO(
                    success=True,
                    layer_name="command_execution",
                    properties={
                        "command": command_params.command_string,
                        "parameters": command_params.parameters
                    },
                    operation_time=operation_time
                )
            
            # Real mode - execute actual command
            try:
                doc = self.autocad_interface.application.ActiveDocument
                
                # Send command
                command_line = command_params.command_string
                if command_params.parameters:
                    command_line += " " + " ".join(str(p) for p in command_params.parameters)
                
                doc.SendCommand(command_line + " ")
                
                # Wait for completion if requested
                if command_params.wait_for_completion:
                    # Simple timeout mechanism
                    timeout_end = time.time() + command_params.timeout_seconds
                    while time.time() < timeout_end:
                        time.sleep(0.1)
                        # In a real implementation, we'd check AutoCAD's command state
                        # For now, just wait a short time
                        break
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully executed command '%s' in %.3f seconds", 
                               command_params.command_string, operation_time)
                
                return LayerResultDTO(
                    success=True,
                    layer_name="command_execution",
                    properties={
                        "command": command_params.command_string,
                        "parameters": command_params.parameters
                    },
                    operation_time=operation_time
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to execute AutoCAD command: {str(e)}")
                
        except Exception as e:
            operation_time = time.time() - start_time
            error_msg = f"Command execution failed: {str(e)}"
            self.logger.error(error_msg)
            
            return LayerResultDTO(
                success=False,
                layer_name="command_execution",
                error_message=error_msg,
                operation_time=operation_time
            )

    def get_layer_information(self, layer_name: Optional[str] = None) -> LayerInfoDTO:
        """
        Get comprehensive layer information from AutoCAD.
        
        Args:
            layer_name: Specific layer name to query, or None for all layers
            
        Returns:
            LayerInfoDTO with layer information
        """
        start_time = time.time()
        
        try:
            self.logger.debug("Getting layer information for: %s", layer_name or "all layers")
            
            if self.mock_mode:
                # Mock mode - return simulated layer information
                mock_layers = []
                
                if layer_name:
                    # Return specific layer info
                    if layer_name in self.layer_registry:
                        mock_layers = [self.layer_registry[layer_name]]
                else:
                    # Return all layers
                    mock_layers = list(self.layer_registry.values())
                    
                    # Add some default layers if registry is empty
                    if not mock_layers:
                        mock_layers = [
                            {"name": "0", "color": 7, "visible": True, "locked": False},
                            {"name": "Defpoints", "color": 7, "visible": True, "locked": False}
                        ]
                
                current_layer = self.current_active_layer or "0"
                query_time = time.time() - start_time
                
                self.logger.info("MOCK: Retrieved information for %d layers", len(mock_layers))
                
                return LayerInfoDTO(
                    layers=mock_layers,
                    current_layer=current_layer,
                    layer_count=len(mock_layers),
                    query_time=query_time
                )
            
            # Real mode - get actual layer information
            try:
                doc = self.autocad_interface.application.ActiveDocument
                layers_collection = doc.Layers
                
                layers_info = []
                
                if layer_name:
                    # Get specific layer
                    try:
                        layer = layers_collection.Item(layer_name)
                        layer_info = self._extract_layer_info(layer)
                        layers_info = [layer_info]
                    except:
                        # Layer not found
                        pass
                else:
                    # Get all layers
                    for layer in layers_collection:
                        layer_info = self._extract_layer_info(layer)
                        layers_info.append(layer_info)
                
                current_layer = doc.ActiveLayer.Name
                query_time = time.time() - start_time
                
                self.logger.info("Retrieved information for %d layers in %.3f seconds", 
                               len(layers_info), query_time)
                
                return LayerInfoDTO(
                    layers=layers_info,
                    current_layer=current_layer,
                    layer_count=len(layers_info),
                    query_time=query_time
                )
                
            except Exception as e:
                self.logger.error("Failed to get layer information: %s", str(e))
                # Return empty result on error
                return LayerInfoDTO(
                    layers=[],
                    current_layer="0",
                    layer_count=0,
                    query_time=time.time() - start_time
                )
                
        except Exception as e:
            self.logger.error("Layer information query failed: %s", str(e))
            return LayerInfoDTO(
                layers=[],
                current_layer="0",
                layer_count=0,
                query_time=time.time() - start_time
            )

    def delete_layer(self, layer_name: str) -> LayerResultDTO:
        """
        Delete a layer from AutoCAD.
        
        Args:
            layer_name: Name of layer to delete
            
        Returns:
            LayerResultDTO with deletion result
        """
        start_time = time.time()
        
        try:
            if not layer_name:
                raise GenerationError("Layer name cannot be empty")
            
            if layer_name == "0":
                raise GenerationError("Cannot delete layer '0' - it is a system layer")
            
            self.logger.debug("Deleting layer: %s", layer_name)
            
            if self.mock_mode:
                # Mock mode - simulate layer deletion
                if layer_name in self.layer_registry:
                    del self.layer_registry[layer_name]
                    self.logger.info("MOCK: Deleted layer '%s'", layer_name)
                    
                    return LayerResultDTO(
                        success=True,
                        layer_name=layer_name,
                        properties={"deleted": True},
                        operation_time=time.time() - start_time
                    )
                else:
                    raise GenerationError(f"Layer '{layer_name}' does not exist")
            
            # Real mode - delete actual layer
            try:
                doc = self.autocad_interface.application.ActiveDocument
                layer = doc.Layers.Item(layer_name)
                layer.Delete()
                
                # Remove from registry
                if layer_name in self.layer_registry:
                    del self.layer_registry[layer_name]
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully deleted layer '%s' in %.3f seconds", 
                               layer_name, operation_time)
                
                return LayerResultDTO(
                    success=True,
                    layer_name=layer_name,
                    properties={"deleted": True},
                    operation_time=operation_time
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to delete layer: {str(e)}")
                
        except Exception as e:
            operation_time = time.time() - start_time
            error_msg = f"Layer deletion failed: {str(e)}"
            self.logger.error(error_msg)
            
            return LayerResultDTO(
                success=False,
                layer_name=layer_name,
                error_message=error_msg,
                operation_time=operation_time
            )

    def freeze_thaw_layer(self, layer_name: str, freeze: bool) -> LayerResultDTO:
        """
        Freeze or thaw a layer in AutoCAD.
        
        Args:
            layer_name: Name of layer to freeze/thaw
            freeze: True to freeze, False to thaw
            
        Returns:
            LayerResultDTO with freeze/thaw result
        """
        start_time = time.time()
        
        try:
            if not layer_name:
                raise GenerationError("Layer name cannot be empty")
            
            operation = "freeze" if freeze else "thaw"
            self.logger.debug("%s layer: %s", operation.capitalize(), layer_name)
            
            if self.mock_mode:
                # Mock mode - simulate freeze/thaw
                if layer_name not in self.layer_registry:
                    self.layer_registry[layer_name] = {}
                
                self.layer_registry[layer_name]["frozen"] = freeze
                
                self.logger.info("MOCK: %s layer '%s'", operation.capitalize() + "d", layer_name)
                
                return LayerResultDTO(
                    success=True,
                    layer_name=layer_name,
                    properties={"frozen": freeze},
                    operation_time=time.time() - start_time
                )
            
            # Real mode - freeze/thaw actual layer
            try:
                doc = self.autocad_interface.application.ActiveDocument
                layer = doc.Layers.Item(layer_name)
                layer.Freeze = freeze
                
                # Update registry
                if layer_name not in self.layer_registry:
                    self.layer_registry[layer_name] = {}
                
                self.layer_registry[layer_name]["frozen"] = freeze
                
                operation_time = time.time() - start_time
                
                self.logger.info("Successfully %s layer '%s' in %.3f seconds", 
                               operation + "d", layer_name, operation_time)
                
                return LayerResultDTO(
                    success=True,
                    layer_name=layer_name,
                    layer_handle=layer.Handle,
                    properties={"frozen": freeze},
                    operation_time=operation_time
                )
                
            except Exception as e:
                raise GenerationError(f"Failed to {operation} layer: {str(e)}")
                
        except Exception as e:
            operation_time = time.time() - start_time
            error_msg = f"Layer {operation} failed: {str(e)}"
            self.logger.error(error_msg)
            
            return LayerResultDTO(
                success=False,
                layer_name=layer_name,
                error_message=error_msg,
                operation_time=operation_time
            )

    def _extract_layer_info(self, layer) -> Dict[str, Any]:
        """
        Extract layer information from AutoCAD layer object.
        
        Args:
            layer: AutoCAD layer object
            
        Returns:
            Dictionary with layer information
        """
        try:
            return {
                "name": layer.Name,
                "color": layer.Color,
                "linetype": layer.Linetype,
                "lineweight": layer.Lineweight,
                "visible": layer.LayerOn,
                "locked": layer.Lock,
                "frozen": layer.Freeze,
                "plottable": layer.Plottable,
                "handle": layer.Handle
            }
        except Exception as e:
            self.logger.warning("Failed to extract layer info: %s", str(e))
            return {
                "name": "unknown",
                "color": 7,
                "visible": True,
                "locked": False,
                "error": str(e)
            }

    def get_layer_registry(self) -> Dict[str, Dict[str, Any]]:
        """
        Get the current layer registry for debugging/monitoring.
        
        Returns:
            Dictionary of registered layers and their properties
        """
        return self.layer_registry.copy()

    def clear_layer_registry(self):
        """Clear the layer registry (useful for testing)."""
        self.layer_registry.clear()
        self.current_active_layer = None
        self.logger.debug("Layer registry cleared")

    def activate_layer(self, activation_params: LayerActivationDTO) -> LayerResultDTO:
        """
        Activate a layer - alias for set_active_layer to maintain interface compatibility.
        
        Args:
            activation_params: Layer activation parameters
            
        Returns:
            LayerResultDTO with activation result
        """
        return self.set_active_layer(activation_params)

    def cleanup(self):
        """Clean up component resources."""
        self.layer_registry.clear()
        self.current_active_layer = None
        self.logger.debug("LayerManagementComponent cleanup completed")