# 2D Geometry Module Implementation Pattern

## Overview

This document describes the implementation pattern used for the 2D Geometry Module in the Spiral Staircase Generator. The pattern follows the Coordinated Component Architecture with specific adaptations for AutoCAD 2D geometry operations.

## Key Implementation Pattern

### 1. Coordinated Component Architecture for 2D Geometry

The 2D Geometry Module follows the same architectural pattern used throughout the project:

```
Geometry2DModule (Main Module)
├── GeometryManagementComponent (Coordination Layer)
│   ├── GeometryCalculationComponent (Calculations)
│   ├── GeometryComplianceComponent (Compliance Checking)
│   └── GeometryGeometryComponent (AutoCAD Creation)
```

### 2. Dual-Method Polyline Creation Pattern

Incorporating best practices from AUTOCAD_POLYLINE_COM_SOLUTION.md:

```python
def create_polyline_improved(self, autocad_interface, parameters):
    """
    Create polyline using dual-method approach for maximum compatibility.
    """
    points = parameters.get("points", [])
    
    # Method 1: Try AddLightWeightPolyline (modern method)
    if hasattr(model_space, 'AddLightWeightPolyline'):
        try:
            # Prepare 2D coordinates [x1, y1, x2, y2, ...]
            flattened_2d = []
            for point in points:
                flattened_2d.extend([float(point[0]), float(point[1])])
            
            # Convert to VARIANT array for 2D coordinates
            points_variant_2d = self._convert_to_variant_array_2d(flattened_2d)
            
            # Create lightweight polyline
            polyline = model_space.AddLightWeightPolyline(points_variant_2d)
            
            # Set elevation if provided
            if z_coordinate is not None:
                polyline.Elevation = z_coordinate
            
            return polyline
            
        except Exception as lw_error:
            # Fall through to legacy method
            pass
    
    # Method 2: Fallback to AddPolyline (legacy method)
    # Prepare 3D coordinates [x1, y1, z1, x2, y2, z2, ...]
    flattened_3d = []
    for point in points:
        x = float(point[0])
        y = float(point[1])
        z = float(point[2]) if len(point) >= 3 else (z_coordinate or 0.0)
        flattened_3d.extend([x, y, z])
    
    # Convert to VARIANT array for 3D coordinates
    points_variant_3d = self._convert_to_variant_array_3d(flattened_3d)
    
    # Create legacy polyline
    polyline = model_space.AddPolyline(points_variant_3d)
    
    return polyline
```

### 3. VARIANT Array Conversion Methods

Proper VARIANT array handling for AutoCAD COM compatibility:

```python
def _convert_to_variant_array_2d(self, coordinates):
    """Convert 2D coordinates to VARIANT array for AddLightWeightPolyline."""
    import win32com.client
    import pythoncom
    
    # Validate even number of elements (x,y pairs)
    if len(coordinates) % 2 != 0:
        raise ValueError("2D coordinates must have even number of elements")
    
    return win32com.client.VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8,
        coordinates
    )

def _convert_to_variant_array_3d(self, coordinates):
    """Convert 3D coordinates to VARIANT array for AddPolyline."""
    import win32com.client
    import pythoncom
    
    # Validate multiple of 3 elements (x,y,z triplets)
    if len(coordinates) % 3 != 0:
        raise ValueError("3D coordinates must have multiple of 3 elements")
    
    return win32com.client.VARIANT(
        pythoncom.VT_ARRAY | pythoncom.VT_R8,
        coordinates
    )
```

### 4. Data Transfer Objects (DTOs) for Clean Interfaces

Using DTOs to maintain clean component interfaces:

```python
@dataclass
class GeometryEntityData:
    """Data for created geometry entities."""
    entity_type: str
    entity_id: Optional[Any] = None
    parameters: Dict[str, Any] = None

@dataclass
class GeometryCreationData:
    """Data transfer object for geometry creation."""
    entities: List[GeometryEntityData]
    layer_name: str = "GEOMETRY"
```

### 5. Layer Management Pattern

Proper layer management following existing patterns:

```python
def create_2d_geometry(self, autocad_interface, entity_type, parameters, layer_name="GEOMETRY"):
    """Create 2D geometry with proper layer management."""
    # Set active layer before creating entity
    autocad_interface.set_active_layer(layer_name)
    
    # Create the entity
    entity_id = self._create_specific_entity(autocad_interface, entity_type, parameters)
    
    return entity_id
```

## Benefits of This Pattern

1. **Zero Cross-Dependencies**: Components operate independently
2. **AutoCAD Compatibility**: Dual-method approach ensures broad version support
3. **Error Handling**: Graceful fallback mechanisms
4. **Clean Interfaces**: DTOs provide structured data exchange
5. **Layer Management**: Consistent with existing module patterns
6. **Extensibility**: Easy to add new shape types and compliance checks

## Implementation Guidelines

1. **Always validate inputs** before processing
2. **Use proper VARIANT types** for coordinate arrays
3. **Implement dual-method approaches** for maximum compatibility
4. **Handle failures gracefully** with fallback mechanisms
5. **Maintain zero cross-dependencies** between components
6. **Follow existing architectural patterns** for consistency

This pattern ensures the 2D Geometry Module integrates seamlessly with the existing system while providing robust AutoCAD 2D geometry creation capabilities.