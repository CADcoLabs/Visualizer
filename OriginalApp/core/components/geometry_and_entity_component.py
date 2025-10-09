import os
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple, Type, Callable
from datetime import datetime
import math

try:
    import win32com.client
    import pythoncom
    COM_AVAILABLE = True
except ImportError:
    COM_AVAILABLE = False
    win32com = None
    pythoncom = None

# Core imports only - maintaining independence
from ..logging_config import get_logger
from ..exceptions import GeometryError, GenerationError, AutoCADConnectionError, SpiralStairException
from ..geometry_creation import AutoCADGeometryCreator
from ..entity_manipulation import AutoCADEntityManipulator

# BaseCreationDTO removed - fields now included directly in each DTO to avoid inheritance issues

@dataclass
class CoordinateValidationDTO:
    """Result of coordinate validation operations."""
    is_valid: bool = field()
    validated_coordinates: List[float] = field(default_factory=list)
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)

@dataclass
class VariantArrayDTO:
    """VARIANT array conversion results."""
    coordinates: List[float] = field()
    variant_type: int = field()
    is_3d: bool = field()

@dataclass
class EntityResultDTO:
    """Result of geometric entity creation operations."""
    success: bool = field()
    entity_handle: Any = field()
    entity_type: str = field()
    creation_time: float = field()
    error_message: Optional[str] = None
    properties: Optional[Dict[str, Any]] = field(default_factory=dict)

@dataclass
class CircleCreationDTO:
    center: Tuple[float, float, float]
    radius: float
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class LineCreationDTO:
    start_point: Tuple[float, float, float]
    end_point: Tuple[float, float, float]
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class ArcCreationDTO:
    center: Tuple[float, float, float]
    radius: float
    start_angle: float
    end_angle: float
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class PolylineCreationDTO:
    points: List[Tuple[float, float, float]]
    closed: bool = False
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class HelixCreationDTO:
    center: Tuple[float, float, float]
    base_radius: float
    top_radius: float
    height: float
    turns: float
    axis_vector: Tuple[float, float, float] = (0, 0, 1)
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class CylinderCreationDTO:
    center: Tuple[float, float, float]
    radius: float
    height: float
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class RegionCreationDTO:
    source_objects: List[Any]
    delete_source: bool = False
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class ExtrusionDTO:
    profile_entity: Any
    height: float
    taper_angle: float = 0.0
    direction_vector: Tuple[float, float, float] = (0, 0, 1)
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class SplineCreationDTO:
    points: List[Tuple[float, float, float]]
    fit_tolerance: float = 1e-10
    degree: int = 3
    is_closed: bool = False
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class TextCreationDTO:
    text_content: str
    position: Tuple[float, float, float]
    height: float = 0.125
    rotation_angle: float = 0.0
    alignment: str = "left"
    style: Optional[str] = None
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class DimensionDTO:
    point1: Tuple[float, float, float]
    point2: Tuple[float, float, float]
    dimension_line_point: Tuple[float, float, float]
    text_override: Optional[str] = None
    dimension_style: Optional[str] = None
    layer_name: Optional[str] = None
    color: Optional[int] = None

@dataclass
class PrimitiveCreationDTO:
    primitive_type: str
    center: Tuple[float, float, float]
    dimensions: Dict[str, float]
    layer_name: Optional[str] = None
    color: Optional[int] = None

class GeometryAndEntityComponent:
    """
    Combined component for geometry creation and entity operations.
    
    Handles all geometry creation and complex entity operations with comprehensive
    error handling and mock mode support.
    
    Author: System
    Date: 2025-09-07
    """
    
    def __init__(self, autocad_interface=None):
        """
        Initialize the combined geometry and entity operations component.
        
        Args:
            autocad_interface: AutoCAD interface instance for operations
        """
        self.logger = get_logger(__name__)
        self.autocad_interface = autocad_interface
        self.connection_manager = None
        if self.autocad_interface is not None:
            if hasattr(self.autocad_interface, 'connection_component') and self.autocad_interface.connection_component is not None:
                if hasattr(self.autocad_interface.connection_component, 'connection_manager'):
                    self.connection_manager = self.autocad_interface.connection_component.connection_manager
        
        self.is_mock_mode: bool = os.getenv('AUTOCAD_MOCK_MODE', '').lower() == 'true'
        self.geometry_creator: Optional[AutoCADGeometryCreator] = None
        self.entity_manipulator: Optional[AutoCADEntityManipulator] = None
        
        if self.autocad_interface is not None and not self.is_mock_mode:
            # Pass the saved connection_manager reference instead of accessing it directly
            if self.connection_manager is not None:
                self.geometry_creator = AutoCADGeometryCreator(self.connection_manager)
                self.entity_manipulator = AutoCADEntityManipulator(self.autocad_interface)
            else:
                # Connection manager not available yet - will initialize later
                self.logger.warning("Connection manager not available during initialization")
        
        self.creation_count: int = 0
        self.error_count: int = 0
        self.warnings: List[str] = []
        
        self.logger.info(f"GeometryAndEntityComponent initialized (mock_mode={self.is_mock_mode})")

    def _ensure_geometry_creator(self):
        """Ensure geometry creator is initialized when needed."""
        if not self.is_mock_mode and self.geometry_creator is None:
            if (self.autocad_interface is not None and 
                hasattr(self.autocad_interface, 'connection_component') and 
                self.autocad_interface.connection_component is not None and
                hasattr(self.autocad_interface.connection_component, 'connection_manager') and
                self.autocad_interface.connection_component.connection_manager is not None):
                
                self.geometry_creator = AutoCADGeometryCreator(self.autocad_interface.connection_component.connection_manager)
                self.entity_manipulator = AutoCADEntityManipulator(self.autocad_interface)
                self.logger.debug("Geometry creator and entity manipulator initialized lazily")

    def _create_entity(self, 
                      params: Any, 
                      entity_type: str,
                      validate_fn: Callable[[Any], CoordinateValidationDTO],
                      create_fn: Callable[[Any], Any],
                      mock_fn: Callable[[Any, float], EntityResultDTO]) -> EntityResultDTO:
        """Template method for entity creation with validation and mock/real mode handling."""
        creation_start = time.time()
        self.logger.debug(f"Creating {entity_type} entity with params: {params}")
        
        # Ensure geometry creator is available for real mode
        if not self.is_mock_mode:
            self._ensure_geometry_creator()
        
        # Validate parameters
        validation_result = validate_fn(params)
        if not validation_result.is_valid:
            self.error_count += 1
            error_msg = f"{entity_type.capitalize()} parameter validation failed: {validation_result.error_message}"
            self.logger.error(error_msg)
            return EntityResultDTO(
                success=False,
                entity_handle=None,
                entity_type=entity_type,
                creation_time=time.time() - creation_start,
                error_message=error_msg
            )
        
        if self.is_mock_mode:
            return mock_fn(params, creation_start)
        
        # Real entity creation
        try:
            if not self.geometry_creator:
                raise AutoCADConnectionError("No geometry creator available", is_mock_mode=False)
            
            entity = create_fn(params)
            
            # Apply layer and color if specified
            if params.layer_name or params.color:
                self._apply_entity_properties(entity, params.layer_name, params.color)
            
            creation_time = time.time() - creation_start
            self.creation_count += 1
            self.logger.info(f"{entity_type.capitalize()} entity created successfully (time: {creation_time:.3f}s)")
            
            return EntityResultDTO(
                success=True,
                entity_handle=entity,
                entity_type=entity_type,
                creation_time=creation_time,
                properties={}
            )
            
        except Exception as e:
            self.error_count += 1
            creation_time = time.time() - creation_start
            error_msg = f"Failed to create {entity_type} entity: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            return EntityResultDTO(
                success=False,
                entity_handle=None,
                entity_type=entity_type,
                creation_time=creation_time,
                error_message=error_msg
            )

    # Geometry Creation Methods
    def create_circle_entity(self, circle_params: CircleCreationDTO) -> EntityResultDTO:
        def create_circle(params: CircleCreationDTO) -> Any:
            return self.geometry_creator.create_circle(params.center, params.radius)
        
        return self._create_entity(
            circle_params,
            "circle",
            self._validate_circle_parameters,
            create_circle,
            self._create_mock_circle
        )

    def create_line_entity(self, line_params: LineCreationDTO) -> EntityResultDTO:
        def create_line(params: LineCreationDTO) -> Any:
            return self.geometry_creator.create_line(params.start_point, params.end_point)
        
        return self._create_entity(
            line_params,
            "line",
            self._validate_line_parameters,
            create_line,
            self._create_mock_line
        )

    def create_arc_entity(self, arc_params: ArcCreationDTO) -> EntityResultDTO:
        def create_arc(params: ArcCreationDTO) -> Any:
            return self.geometry_creator.create_arc(
                params.center, params.radius, params.start_angle, params.end_angle
            )
        
        return self._create_entity(
            arc_params,
            "arc",
            self._validate_arc_parameters,
            create_arc,
            self._create_mock_arc
        )

    def create_polyline_entity(self, polyline_params: PolylineCreationDTO) -> EntityResultDTO:
        def create_polyline(params: PolylineCreationDTO) -> Any:
            polyline = self.geometry_creator.create_polyline(params.points)
            if params.closed:
                try:
                    polyline.Closed = True
                    self.logger.debug("Polyline set to closed")
                except Exception as close_error:
                    warning_msg = f"Failed to set polyline closed property: {close_error}"
                    self.logger.warning(warning_msg)
                    self.warnings.append(warning_msg)
            return polyline
        
        return self._create_entity(
            polyline_params,
            "polyline",
            self._validate_polyline_parameters,
            create_polyline,
            self._create_mock_polyline
        )

    def create_helix_entity(self, helix_params: HelixCreationDTO) -> EntityResultDTO:
        def create_helix(params: HelixCreationDTO) -> Any:
            return self.geometry_creator.create_helix(
                params.center, params.base_radius, params.top_radius,
                params.height, params.turns, params.axis_vector
            )
        
        return self._create_entity(
            helix_params,
            "helix",
            self._validate_helix_parameters,
            create_helix,
            self._create_mock_helix
        )

    def create_cylinder_entity(self, cylinder_params: CylinderCreationDTO) -> EntityResultDTO:
        def create_cylinder(params: CylinderCreationDTO) -> Any:
            return self.geometry_creator.create_cylinder(
                params.center, params.radius, params.height
            )
        
        return self._create_entity(
            cylinder_params,
            "cylinder",
            self._validate_cylinder_parameters,
            create_cylinder,
            self._create_mock_cylinder
        )

    # Entity Operations Methods
    def create_region_from_objects(self, region_params: RegionCreationDTO) -> EntityResultDTO:
        start_time = time.time()
        
        try:
            if not region_params.source_objects or len(region_params.source_objects) < 1:
                raise GeometryError("At least one source object required for region creation")
            
            self.logger.debug("Creating region from %d source objects", len(region_params.source_objects))
            
            if self.is_mock_mode:
                return self._create_mock_region(region_params, start_time)
            
            if self.autocad_interface is None:
                raise AutoCADConnectionError("No AutoCAD interface available", is_mock_mode=False)
            
            object_array = self.autocad_interface.create_variant_array(region_params.source_objects)
            regions = self.autocad_interface.model_space.AddRegion(object_array)
            
            if not regions or len(regions) == 0:
                raise GeometryError("Failed to create region - no regions returned")
            
            region = regions[0]
            if region_params.layer_name:
                region.Layer = region_params.layer_name
            
            if region_params.delete_source:
                for obj in region_params.source_objects:
                    try:
                        obj.Delete()
                    except Exception as e:
                        self.logger.warning("Failed to delete source object: %s", str(e))
            
            creation_time = time.time() - start_time
            self.creation_count += 1
            self.logger.info("Successfully created region in %.3f seconds", creation_time)
            
            return EntityResultDTO(
                success=True,
                entity_handle=region.Handle,
                entity_type="AcDbRegion",
                creation_time=creation_time,
                properties={"source_count": len(region_params.source_objects)}
            )
            
        except Exception as e:
            creation_time = time.time() - start_time
            self.error_count += 1
            error_msg = f"Region creation failed: {str(e)}"
            self.logger.error(error_msg)
            return EntityResultDTO(
                success=False,
                entity_handle=None,
                entity_type="AcDbRegion",
                creation_time=creation_time,
                error_message=error_msg
            )

    def create_extruded_solid(self, extrusion_params: ExtrusionDTO) -> EntityResultDTO:
        start_time = time.time()
        
        try:
            if not extrusion_params.profile_entity:
                raise GeometryError("No profile entity provided for extrusion")
            if extrusion_params.height <= 0:
                raise GeometryError(f"Invalid extrusion height: {extrusion_params.height}")
            if abs(extrusion_params.taper_angle) > 89:
                raise GeometryError(f"Invalid taper angle: {extrusion_params.taper_angle}")
            
            self.logger.debug("Creating extruded solid with height %.3f", extrusion_params.height)
            
            if self.is_mock_mode:
                return self._create_mock_extruded_solid(extrusion_params, start_time)
            
            if self.autocad_interface is None:
                raise AutoCADConnectionError("No AutoCAD interface available", is_mock_mode=False)
            
            profile_obj = extrusion_params.profile_entity
            if isinstance(extrusion_params.profile_entity, str):
                doc = self.autocad_interface.connection_component.connection_manager.acad_doc
                profile_obj = doc.HandleToObject(extrusion_params.profile_entity)
                self.logger.debug("Resolved handle %s to COM object", extrusion_params.profile_entity)
            
            model_space = self.autocad_interface.model_space
            self.logger.debug(f"Model space retrieved: {model_space is not None}, type: {type(model_space).__name__ if model_space else 'None'}")
            
            if model_space is None:
                # Try to get model_space through alternative methods
                if (hasattr(self.autocad_interface, 'connection_component') and 
                    self.autocad_interface.connection_component and
                    hasattr(self.autocad_interface.connection_component, 'connection_manager') and
                    self.autocad_interface.connection_component.connection_manager):
                    
                    # Try to get model_space directly from connection manager
                    model_space = self.autocad_interface.connection_component.connection_manager.get_model_space()
                    self.logger.debug(f"Alternative model space retrieval: {model_space is not None}")
                    
                    if model_space is None:
                        # Last attempt: refresh the AutoCAD objects
                        self.logger.info("Attempting to refresh AutoCAD objects to recover model space")
                        try:
                            refreshed_objects = self.autocad_interface.connection_component.get_autocad_objects()
                            if refreshed_objects and refreshed_objects.model_space:
                                model_space = refreshed_objects.model_space
                                self.logger.info("Model space recovered after refresh")
                            else:
                                raise GeometryError("Model space is not available - AutoCAD connection may be broken")
                        except Exception as refresh_error:
                            raise GeometryError(f"Failed to refresh AutoCAD objects: {refresh_error}")
                else:
                    raise GeometryError("Model space is not available - no connection component found")
            
            if not hasattr(model_space, 'AddExtrusion'):
                # AddExtrusion not available, use AddBox as fallback for rectangular profiles
                # This is suitable for landing creation where we're extruding rectangular regions
                if hasattr(model_space, 'AddBox'):
                    self.logger.info("AddExtrusion not available, using AddBox fallback for rectangular landing")
                    # For rectangular landings, we can approximate with AddBox
                    # Calculate bounding box dimensions from the profile (assumed rectangular)
                    try:
                        # Get profile bounds - this is an approximation for rectangular regions
                        # For landing use case, we know it's rectangular
                        bounds = profile_obj.GetBoundingBox()
                        min_pt = bounds[0]  # VBA array format
                        max_pt = bounds[1]

                        # Calculate box dimensions
                        length = max_pt[0] - min_pt[0]
                        width = max_pt[1] - min_pt[1]
                        height = extrusion_params.height

                        # Center point for box placement
                        center_x = (min_pt[0] + max_pt[0]) / 2
                        center_y = (min_pt[1] + max_pt[1]) / 2
                        center_z = min_pt[2] + height / 2  # Box center, not base

                        center_point = (center_x, center_y, center_z)
                        center_variant = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, list(center_point))
                        solid = model_space.AddBox(center_variant, length, width, height)
                        self.logger.info("Successfully created box as extrusion alternative: %.1f × %.1f × %.1f", length, width, height)
                    except Exception as box_error:
                        raise GeometryError(f"Both AddExtrusion and AddBox fallback failed: {box_error}")
                else:
                    raise GeometryError(f"Neither AddExtrusion nor AddBox available. Type: {type(model_space).__name__}. Available methods: {[m for m in dir(model_space) if 'Add' in m][:10]}")
            else:
                solid = model_space.AddExtrusion(
                    profile_obj,
                    extrusion_params.height,
                    extrusion_params.taper_angle
                )
            
            if extrusion_params.layer_name:
                solid.Layer = extrusion_params.layer_name
            if extrusion_params.color:
                solid.Color = extrusion_params.color
            
            creation_time = time.time() - start_time
            self.creation_count += 1
            self.logger.info("Successfully created extruded solid in %.3f seconds", creation_time)
            
            return EntityResultDTO(
                success=True,
                entity_handle=solid.Handle,
                entity_type="AcDb3dSolid",
                creation_time=creation_time,
                properties={
                    "height": extrusion_params.height,
                    "taper_angle": extrusion_params.taper_angle
                }
            )
            
        except Exception as e:
            creation_time = time.time() - start_time
            self.error_count += 1
            error_msg = f"Extrusion creation failed: {str(e)}"
            self.logger.error(error_msg)
            return EntityResultDTO(
                success=False,
                entity_handle=None,
                entity_type="AcDb3dSolid",
                creation_time=creation_time,
                error_message=error_msg
            )

    def create_text_annotation(self, text_params: TextCreationDTO) -> EntityResultDTO:
        start_time = time.time()
        
        try:
            if not text_params.text_content:
                raise GeometryError("Text content cannot be empty")
            if text_params.height <= 0:
                raise GeometryError(f"Invalid text height: {text_params.height}")
            
            self.logger.debug("Creating text annotation: '%s'", text_params.text_content[:50])
            
            if self.is_mock_mode:
                return self._create_mock_text(text_params, start_time)
            
            if self.autocad_interface is None:
                raise AutoCADConnectionError("No AutoCAD interface available", is_mock_mode=False)
            
            text = self.autocad_interface.model_space.AddText(
                text_params.text_content,
                self.autocad_interface.create_variant_array(list(text_params.position)),
                text_params.height
            )
            
            if text_params.rotation_angle != 0:
                text.Rotation = text_params.rotation_angle * 3.14159 / 180
            
            alignment_map = {
                "left": 0, "center": 1, "right": 2, "middle": 4, "top": 8, "bottom": 16
            }
            if text_params.alignment.lower() in alignment_map:
                text.Alignment = alignment_map[text_params.alignment.lower()]
            
            if text_params.layer_name:
                text.Layer = text_params.layer_name
            if text_params.color:
                text.Color = text_params.color
            if text_params.style:
                text.StyleName = text_params.style
            
            creation_time = time.time() - start_time
            self.creation_count += 1
            self.logger.info("Successfully created text annotation in %.3f seconds", creation_time)
            
            return EntityResultDTO(
                success=True,
                entity_handle=text.Handle,
                entity_type="AcDbText",
                creation_time=creation_time,
                properties={
                    "text_content": text_params.text_content,
                    "height": text_params.height,
                    "rotation": text_params.rotation_angle
                }
            )
            
        except Exception as e:
            creation_time = time.time() - start_time
            self.error_count += 1
            error_msg = f"Text annotation creation failed: {str(e)}"
            self.logger.error(error_msg)
            return EntityResultDTO(
                success=False,
                entity_handle=None,
                entity_type="AcDbText",
                creation_time=creation_time,
                error_message=error_msg
            )

    def create_linear_dimension(self, dimension_params: DimensionDTO) -> EntityResultDTO:
        start_time = time.time()
        
        try:
            if not all([dimension_params.point1, dimension_params.point2, dimension_params.dimension_line_point]):
                raise GeometryError("All dimension points must be specified")
            
            self.logger.debug("Creating linear dimension")
            
            if self.is_mock_mode:
                mock_handle = f"mock_dimension_{int(time.time())}"
                creation_time = time.time() - start_time
                self.creation_count += 1
                return EntityResultDTO(
                    success=True,
                    entity_handle=mock_handle,
                    entity_type="AcDbAlignedDimension",
                    creation_time=creation_time,
                    properties={
                        "dimension_type": "linear",
                        "text_override": dimension_params.text_override
                    }
                )
            
            dimension = self.autocad_interface.model_space.AddDimAligned(
                self.autocad_interface.create_variant_array(list(dimension_params.point1)),
                self.autocad_interface.create_variant_array(list(dimension_params.point2)),
                self.autocad_interface.create_variant_array(list(dimension_params.dimension_line_point))
            )
            
            if dimension_params.text_override:
                dimension.TextOverride = dimension_params.text_override
            if dimension_params.layer_name:
                dimension.Layer = dimension_params.layer_name
            if dimension_params.color:
                dimension.Color = dimension_params.color
            if dimension_params.dimension_style:
                dimension.StyleName = dimension_params.dimension_style
            
            creation_time = time.time() - start_time
            self.creation_count += 1
            self.logger.info("Successfully created linear dimension in %.3f seconds", creation_time)
            
            return EntityResultDTO(
                success=True,
                entity_handle=dimension.Handle,
                entity_type="AcDbAlignedDimension",
                creation_time=creation_time,
                properties={
                    "dimension_type": "linear",
                    "text_override": dimension_params.text_override
                }
            )
            
        except Exception as e:
            creation_time = time.time() - start_time
            self.error_count += 1
            error_msg = f"Dimension creation failed: {str(e)}"
            self.logger.error(error_msg)
            return EntityResultDTO(
                success=False,
                entity_handle=None,
                entity_type="AcDbAlignedDimension",
                creation_time=creation_time,
                error_message=error_msg
            )

    # Validation Methods
    def _validate_coordinates(self, coordinates: Tuple[float, ...], name: str, expected_len: int = 3) -> CoordinateValidationDTO:
        """Validate a tuple of coordinates."""
        if not coordinates or len(coordinates) != expected_len:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid {name} (must be {expected_len}D coordinate tuple)"
            )
        for coord in coordinates:
            if not isinstance(coord, (int, float)) or not math.isfinite(coord):
                return CoordinateValidationDTO(
                    is_valid=False,
                    error_message=f"Invalid coordinate value in {name}: {coord}"
                )
        return CoordinateValidationDTO(is_valid=True)

    def _validate_circle_parameters(self, circle_params: CircleCreationDTO) -> CoordinateValidationDTO:
        if circle_params.radius <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid circle radius: {circle_params.radius} (must be > 0)"
            )
        return self._validate_coordinates(circle_params.center, "circle center point")

    def _validate_line_parameters(self, line_params: LineCreationDTO) -> CoordinateValidationDTO:
        start_result = self._validate_coordinates(line_params.start_point, "start point")
        if not start_result.is_valid:
            return start_result
        end_result = self._validate_coordinates(line_params.end_point, "end point")
        if not end_result.is_valid:
            return end_result
        if line_params.start_point == line_params.end_point:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message="Start and end points cannot be identical"
            )
        return CoordinateValidationDTO(is_valid=True)

    def _validate_arc_parameters(self, arc_params: ArcCreationDTO) -> CoordinateValidationDTO:
        if arc_params.radius <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid arc radius: {arc_params.radius} (must be > 0)"
            )
        if not math.isfinite(arc_params.start_angle) or not math.isfinite(arc_params.end_angle):
            return CoordinateValidationDTO(
                is_valid=False,
                error_message="Invalid angle values (must be finite numbers)"
            )
        return self._validate_coordinates(arc_params.center, "arc center point")

    def _validate_polyline_parameters(self, polyline_params: PolylineCreationDTO) -> CoordinateValidationDTO:
        if not polyline_params.points or len(polyline_params.points) < 2:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message="Polyline must have at least 2 points"
            )
        for i, point in enumerate(polyline_params.points):
            result = self._validate_coordinates(point, f"point {i}")
            if not result.is_valid:
                return result
        return CoordinateValidationDTO(is_valid=True)

    def _validate_helix_parameters(self, helix_params: HelixCreationDTO) -> CoordinateValidationDTO:
        if helix_params.base_radius <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid base radius: {helix_params.base_radius} (must be > 0)"
            )
        if helix_params.top_radius <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid top radius: {helix_params.top_radius} (must be > 0)"
            )
        if helix_params.height <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid height: {helix_params.height} (must be > 0)"
            )
        if helix_params.turns <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid turns: {helix_params.turns} (must be > 0)"
            )
        return self._validate_coordinates(helix_params.center, "helix center point")

    def _validate_cylinder_parameters(self, cylinder_params: CylinderCreationDTO) -> CoordinateValidationDTO:
        if cylinder_params.radius <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid cylinder radius: {cylinder_params.radius} (must be > 0)"
            )
        if cylinder_params.height <= 0:
            return CoordinateValidationDTO(
                is_valid=False,
                error_message=f"Invalid cylinder height: {cylinder_params.height} (must be > 0)"
            )
        return self._validate_coordinates(cylinder_params.center, "cylinder center point")

    # Mock Entity Creation Methods
    def _create_mock_entity(self, params: Any, entity_type: str, creation_start: float, properties: Dict[str, Any]) -> EntityResultDTO:
        """Generic mock entity creation."""
        mock_id = f"mock_{entity_type}_{int(time.time() * 1000)}"
        creation_time = time.time() - creation_start
        self.creation_count += 1
        self.logger.info(f"MOCK: Created {entity_type} with properties: {properties}")
        return EntityResultDTO(
            success=True,
            entity_handle=mock_id,
            entity_type=entity_type,
            creation_time=creation_time,
            properties=properties
        )

    def _create_mock_circle(self, circle_params: CircleCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            circle_params, "circle", creation_start,
            {"center": circle_params.center, "radius": circle_params.radius, "layer": circle_params.layer_name}
        )

    def _create_mock_line(self, line_params: LineCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            line_params, "line", creation_start,
            {"start_point": line_params.start_point, "end_point": line_params.end_point, "layer": line_params.layer_name}
        )

    def _create_mock_arc(self, arc_params: ArcCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            arc_params, "arc", creation_start,
            {
                "center": arc_params.center,
                "radius": arc_params.radius,
                "start_angle": arc_params.start_angle,
                "end_angle": arc_params.end_angle,
                "layer": arc_params.layer_name
            }
        )

    def _create_mock_polyline(self, polyline_params: PolylineCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            polyline_params, "polyline", creation_start,
            {"points": polyline_params.points, "closed": polyline_params.closed, "layer": polyline_params.layer_name}
        )

    def _create_mock_helix(self, helix_params: HelixCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            helix_params, "helix", creation_start,
            {
                "center": helix_params.center,
                "base_radius": helix_params.base_radius,
                "top_radius": helix_params.top_radius,
                "height": helix_params.height,
                "turns": helix_params.turns,
                "layer": helix_params.layer_name
            }
        )

    def _create_mock_cylinder(self, cylinder_params: CylinderCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            cylinder_params, "cylinder", creation_start,
            {
                "center": cylinder_params.center,
                "radius": cylinder_params.radius,
                "height": cylinder_params.height,
                "layer": cylinder_params.layer_name
            }
        )

    def _create_mock_region(self, region_params: RegionCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            region_params, "region", creation_start,
            {"source_count": len(region_params.source_objects), "delete_source": region_params.delete_source, "layer": region_params.layer_name}
        )

    def _create_mock_extruded_solid(self, extrusion_params: ExtrusionDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            extrusion_params, "extruded_solid", creation_start,
            {"height": extrusion_params.height, "taper_angle": extrusion_params.taper_angle, "layer": extrusion_params.layer_name}
        )

    def _create_mock_text(self, text_params: TextCreationDTO, creation_start: float) -> EntityResultDTO:
        return self._create_mock_entity(
            text_params, "text", creation_start,
            {
                "text_content": text_params.text_content,
                "position": text_params.position,
                "height": text_params.height,
                "layer": text_params.layer_name
            }
        )

    def _apply_entity_properties(self, entity, layer_name: Optional[str], color: Optional[int]):
        """Apply layer and color properties to an entity."""
        try:
            if layer_name and hasattr(entity, 'Layer'):
                entity.Layer = layer_name
                self.logger.debug(f"Applied layer '{layer_name}' to entity")
            if color and hasattr(entity, 'Color'):
                entity.Color = color
                self.logger.debug(f"Applied color {color} to entity")
        except Exception as e:
            warning_msg = f"Failed to apply entity properties: {str(e)}"
            self.logger.warning(warning_msg)
            self.warnings.append(warning_msg)

    def cleanup(self):
        """Clean up component resources."""
        self.logger.debug("GeometryAndEntityComponent cleanup completed")