# Working Patterns Reference

**Date**: September 4, 2025  
**Status**: Extracted from Original_Project Analysis  
**Purpose**: Detailed reference of working patterns to implement in refactored architecture

---

## Overview

This document provides specific working patterns identified in Original_Project that need to be implemented in the refactored modular architecture. Each pattern includes the original implementation reference and guidance for applying it to the refactored structure.

---

## AutoCAD Interface Patterns

### 1. Layer Management Pattern

**Original Location**: `Original_Project/core/autocad_interface.py`

**Working Pattern**:
```python
# Layer creation and activation pattern
def set_active_layer(self, layer_name: str) -> bool:
    """Set active layer, creating if necessary."""
    try:
        if not self._layer_exists(layer_name):
            self._create_layer(layer_name)
        
        # Set as active layer
        self.doc.ActiveLayer = self.doc.Layers.Item(layer_name)
        return True
    except Exception as e:
        self.last_error = e
        return False

def _create_layer(self, layer_name: str, color: int = None):
    """Create new layer with optional color."""
    layer = self.doc.Layers.Add(layer_name)
    if color:
        layer.color = color
    return layer
```

**Application to Refactored**:
- Implement in `src/core/components/layer_management_component.py`
- Ensure proper AutoCAD COM object handling
- Maintain error isolation pattern

### 2. Geometry Creation Pattern

**Original Location**: `Original_Project/modules/center_pole_module.py`

**Working Pattern**:
```python
# Circle → Region → Extrude pattern for solid creation
def generate_geometry(self, autocad_interface, config):
    try:
        # 1. Set layer first
        autocad_interface.set_active_layer("CENTERPOLE")
        
        # 2. Create base circle
        circle_center = (0.0, 0.0, 0.0)  
        circle = autocad_interface.create_circle(circle_center, radius)
        
        # 3. Create region from circle
        regions = autocad_interface.create_region([circle])
        if not regions or len(regions) == 0:
            raise GeometryError("Failed to create region")
            
        # 4. Extrude to create solid
        region_obj = regions[0]
        pole = autocad_interface.create_extruded_solid(region_obj, height, 0)
        
        # 5. Store for cleanup
        self._created_entities = [pole]
        return True
        
    except Exception as e:
        self.last_error = e
        self.cleanup(autocad_interface)
        return False
```

**Application to Refactored**:
- Apply in `src/modules/center_pole_module.py`
- Ensure proper AutoCAD interface delegation
- Maintain error handling and cleanup patterns

### 3. Model Space Access Pattern

**Original Location**: `Original_Project/core/autocad_interface.py`

**Working Pattern**:
```python
# Safe model space access
def get_model_space(self):
    """Get model space with error handling."""
    try:
        if not self.is_connected():
            raise AutoCADConnectionError("Not connected to AutoCAD")
            
        return self.doc.ModelSpace
    except Exception as e:
        self.last_error = e
        raise AutoCADConnectionError(f"Cannot access model space: {e}")

def create_circle(self, center: tuple, radius: float):
    """Create circle in model space."""
    try:
        model_space = self.get_model_space()
        center_array = self.create_variant_array(center)
        return model_space.AddCircle(center_array, radius)
    except Exception as e:
        raise GeometryError(f"Failed to create circle: {e}")
```

**Application to Refactored**:
- Implement in `src/core/components/geometry_creation_component.py`
- Ensure proper COM object handling
- Apply to all geometry creation methods

---

## UI Interface Patterns

### 1. Parameter Validation Pattern

**Original Location**: `Original_Project/ui/main_ui.py` (lines 1252-1307)

**Working Pattern**:
```python
def _sanitize_numeric_input(self, value, field_name):
    """Comprehensive input validation and sanitization."""
    if not value:
        raise ValueError(f"{field_name} cannot be empty")
    
    # Convert and strip
    value_str = str(value).strip()
    
    # Security checks
    dangerous_patterns = [
        ';', '--', '/*', '*/', 'script', 'javascript', 
        '<', '>', '"', "'", '\\', '\n', '\r', '\t'
    ]
    
    value_lower = value_str.lower()
    for pattern in dangerous_patterns:
        if pattern in value_lower:
            raise ValueError(f"{field_name} contains potentially malicious content")
    
    # Length check
    if len(value_str) > 10:
        raise ValueError(f"{field_name} value is too long")
    
    try:
        numeric_value = float(value_str)
        
        # Special value checks
        if not (numeric_value == numeric_value):  # NaN check
            raise ValueError(f"{field_name} cannot be NaN")
        if numeric_value in (float('inf'), float('-inf')):
            raise ValueError(f"{field_name} cannot be infinite")
        if abs(numeric_value) > 1e10:
            raise ValueError(f"{field_name} value is too large")
            
        return numeric_value
    except (ValueError, OverflowError):
        raise ValueError(f"{field_name} must be a valid number")
```

**Application to Refactored**:
- Implement in `src/ui/panels/configuration_panel.py`
- Apply to all numeric input validation
- Integrate with IBC compliance checking

### 2. Progress Bar Integration Pattern

**Original Location**: `Original_Project/ui/main_ui.py` (lines 1100-1182)

**Working Pattern**:
```python
def setup_tab_progress_bars(self):
    """Create sophisticated progress bars on all tabs."""
    for tab_name, tab_frame in self.tab_frames.items():
        # Create progress frame
        progress_frame = ttk.Frame(tab_frame)
        
        # Progress bar with custom styling
        progress_bar = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            length=400,
            style="Sophisticated.Horizontal.TProgressbar"
        )
        
        # Status labels
        progress_label = ttk.Label(progress_frame, text="Ready...")
        progress_percent = ttk.Label(progress_frame, text="0%")
        
        # Store references
        self.tab_progress_bars[tab_name] = progress_bar
        self.tab_progress_labels[tab_name] = {
            'main': progress_label,
            'percent': progress_percent
        }
        
        # Grid layout
        progress_frame.grid(row=3, column=0, sticky=(tk.W, tk.E))

def update_tab_progress_bars(self, progress, status="Processing..."):
    """Update all progress bars synchronously."""
    for tab_name, bar in self.tab_progress_bars.items():
        bar['value'] = progress
        self.tab_progress_labels[tab_name]['percent'].config(text=f"{int(progress)}%")
        self.tab_progress_labels[tab_name]['main'].config(text=status)
```

**Application to Refactored**:
- Implement in `src/ui/panels/progress_manager.py`
- Coordinate across multiple UI panels
- Apply sophisticated styling patterns

### 3. Generate Workflow Pattern

**Original Location**: `Original_Project/ui/main_ui.py` (lines 1651-1699)

**Working Pattern**:
```python
def generate_stair(self):
    """Main generate workflow with validation and threading."""
    if self.is_generating:
        messagebox.showwarning("Generation In Progress", 
                             "Stair generation is already in progress.")
        return
    
    # Update configuration from UI
    self.update_config_from_ui()
    
    # Validate configuration  
    is_valid, errors = self.config_manager.validate_config(self.current_config)
    if not is_valid:
        error_text = "\n".join([f"{field}: {error}" for field, error in errors.items()])
        messagebox.showerror("Configuration Error", 
                           f"Configuration validation failed:\n\n{error_text}")
        return
    
    # Start generation
    self.is_generating = True
    self.generate_button.config(state='disabled', text="Generating...")
    
    # Start thread
    generation_thread = threading.Thread(target=self._generate_stair_thread)
    generation_thread.daemon = True
    generation_thread.start()

def _generate_stair_thread(self):
    """Thread function for safe generation."""
    try:
        # Set up orchestrator callbacks
        self.orchestrator.set_callbacks(
            progress_callback=self._update_progress,
            status_callback=self._update_status, 
            log_callback=self._log_build_message
        )
        
        # Generate
        success = self.orchestrator.generate_stair(self.current_config)
        
        # Handle completion
        self.root.after(0, self._generation_complete, success, 
                       "Stair generation completed successfully!" if success 
                       else "Generation failed")
    except Exception as e:
        self.root.after(0, self._generation_complete, False, f"Generation failed: {str(e)}")
```

**Application to Refactored**:
- Implement in `src/ui/panels/main_shell.py`
- Ensure proper thread safety with `root.after()`
- Apply comprehensive error handling

### 4. Specification Review Pattern

**Original Location**: `Original_Project/ui/main_ui.py` (lines 845-949)

**Working Pattern**:
```python
def update_specification_review(self, actual_specs=None):
    """Update specification display with color coding."""
    self.review_text.config(state=tk.NORMAL)
    self.review_text.delete(1.0, tk.END)
    
    # Configure color tags
    self.review_text.tag_configure("preliminary", foreground="#cc0000")  # Red
    self.review_text.tag_configure("actual", foreground="#000000")       # Black
    self.review_text.tag_configure("header", foreground="#0066cc", 
                                   font=("TkDefaultFont", 10, "bold"))
    
    is_actual = actual_specs is not None
    value_tag = "actual" if is_actual else "preliminary"
    
    # Header
    header_text = "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    header_text += "ACTUAL SPECIFICATIONS - POST GENERATION\n" if is_actual else "PRELIMINARY SPECIFICATIONS - PRE GENERATION\n"
    header_text += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    self.review_text.insert(tk.END, header_text, "header")
    
    # Specifications with color coding
    measurements = [
        f"Center Pole Diameter: {center_pole_diameter:.3f}\"\n",
        f"Overall Height: {overall_height:.3f}\"\n",
        f"Outside Diameter: {outside_diameter:.3f}\"\n",
        # ... more measurements
    ]
    
    for measurement in measurements:
        self.review_text.insert(tk.END, measurement, value_tag)
    
    self.review_text.config(state=tk.DISABLED)
```

**Application to Refactored**:
- Implement in `src/ui/panels/results_display.py`
- Apply color coding system
- Integrate with actual measurement feedback

---

## Orchestrator Patterns

### 1. Component Registration Pattern

**Original Location**: `Original_Project/core/orchestrator.py`

**Working Pattern**:
```python
def __init__(self, config_manager: ConfigManager):
    """Initialize orchestrator with component registration."""
    self.config_manager = config_manager
    self.logger = get_logger(__name__)
    
    # Component registry
    self.components = {
        "center_pole": ComponentInfo(
            name="Center Pole",
            component_class=CenterPoleModule,
            dependencies=[],
            config_key="basic_parameters.center_pole_enabled",
            required=True
        ),
        "treads": ComponentInfo(
            name="Treads", 
            component_class=TreadModule,
            dependencies=["center_pole"],
            config_key="basic_parameters.treads_enabled",
            required=True
        ),
        # ... more components
    }
    
    # Callbacks
    self.progress_callback = None
    self.status_callback = None
    self.log_callback = None

def set_callbacks(self, progress_callback=None, status_callback=None, log_callback=None):
    """Register UI callbacks."""
    self.progress_callback = progress_callback
    self.status_callback = status_callback  
    self.log_callback = log_callback
```

**Application to Refactored**:
- Implement in `src/core/orchestrator.py`
- Ensure proper component dependency resolution
- Apply callback registration pattern

### 2. Generation Coordination Pattern

**Original Location**: `Original_Project/core/orchestrator.py`

**Working Pattern**:
```python
def generate_stair(self, config: Dict[str, Any]) -> bool:
    """Coordinate component generation with progress tracking."""
    try:
        # Initialize AutoCAD interface
        self.autocad_interface = create_autocad_interface()
        if not self.autocad_interface.connect():
            raise AutoCADConnectionError("Failed to connect to AutoCAD")
        
        # Get enabled components in dependency order
        enabled_components = self._resolve_component_dependencies(config)
        
        total_components = len(enabled_components)
        
        for i, component_info in enumerate(enabled_components):
            # Update status
            if self.status_callback:
                self.status_callback(f"Generating {component_info.name}...")
            
            # Instantiate component
            component = component_info.component_class()
            
            # Validate parameters
            if not component.validate_parameters(config):
                raise GenerationError(f"{component_info.name} parameter validation failed")
            
            # Generate geometry
            success = component.generate_geometry(self.autocad_interface, config)
            if not success:
                raise GenerationError(f"{component_info.name} generation failed: {component.last_error}")
            
            # Update progress
            progress = ((i + 1) / total_components) * 100
            if self.progress_callback:
                self.progress_callback(progress)
            
            # Log success
            if self.log_callback:
                self.log_callback(f"{component_info.name} generated successfully")
        
        return True
        
    except Exception as e:
        self.logger.error(f"Generation failed: {e}")
        if self.log_callback:
            self.log_callback(f"ERROR: {str(e)}")
        return False
    finally:
        if hasattr(self, 'autocad_interface'):
            self.autocad_interface.disconnect()
```

**Application to Refactored**:
- Implement in `src/core/orchestrator.py`
- Apply proper error isolation between components
- Ensure progress reporting accuracy

---

## Configuration Patterns

### 1. Schema Validation Pattern

**Original Location**: `Original_Project/core/config_manager.py`

**Working Pattern**:
```python
def validate_config(self, config: Dict[str, Any]) -> Tuple[bool, Dict[str, str]]:
    """Comprehensive configuration validation."""
    errors = {}
    
    # Basic parameters validation
    basic_params = config.get("basic_parameters", {})
    
    # Center pole validation
    center_pole = basic_params.get("center_pole_diameter")
    if not center_pole or not isinstance(center_pole, (int, float)):
        errors["basic_parameters.center_pole_diameter"] = "Must be a positive number"
    elif center_pole <= 0 or center_pole > 24:
        errors["basic_parameters.center_pole_diameter"] = "Must be between 0 and 24 inches"
    
    # Height validation  
    height = basic_params.get("overall_height")
    if not height or not isinstance(height, (int, float)):
        errors["basic_parameters.overall_height"] = "Must be a positive number"
    elif height <= 0 or height > 240:
        errors["basic_parameters.overall_height"] = "Must be between 0 and 240 inches"
    
    # Relationship validation
    outside_diameter = basic_params.get("outside_diameter")
    if center_pole and outside_diameter and center_pole >= outside_diameter:
        errors["basic_parameters.center_pole_diameter"] = "Must be smaller than outside diameter"
    
    return len(errors) == 0, errors
```

**Application to Refactored**:
- Implement in `src/core/config_manager.py`
- Apply comprehensive validation rules
- Ensure security constraints are enforced

### 2. Default Configuration Pattern

**Original Location**: `Original_Project/core/config_manager.py`

**Working Pattern**:
```python
def get_default_config(self) -> Dict[str, Any]:
    """Return validated default configuration."""
    return {
        "basic_parameters": {
            "center_pole_diameter": 5.56,
            "overall_height": 144.0,
            "outside_diameter": 72.0,
            "total_rotation": 450.0,
            "direction_clockwise": True,
            "center_pole_enabled": True,
            "treads_enabled": True,
            "landings_enabled": True
        },
        "compliance_settings": {
            "ibc_compliance_enabled": True,
            "educational_mode": False,
            "max_riser_height": 9.5,
            "min_tread_width": 7.5,
            "max_picket_spacing": 4.0
        },
        "advanced_settings": {
            "mock_mode": False,
            "generation_timeout": 300
        }
    }
```

**Application to Refactored**:
- Implement in `src/core/config_manager.py`  
- Ensure IBC compliance defaults
- Apply security-conscious settings

---

## Error Handling Patterns

### 1. Exception Hierarchy Pattern

**Original Location**: `Original_Project/core/exceptions.py`

**Working Pattern**:
```python
class SpiralStairException(Exception):
    """Base exception for spiral stair system."""
    pass

class AutoCADConnectionError(SpiralStairException):
    """AutoCAD connection or COM interface errors."""
    pass

class GeometryError(SpiralStairException):
    """Geometry creation or manipulation errors."""
    def __init__(self, message, calculation=None, input_values=None):
        super().__init__(message)
        self.calculation = calculation
        self.input_values = input_values

class GenerationError(SpiralStairException):
    """Component generation errors."""
    pass

def handle_exception_chain(exception: Exception) -> str:
    """Get full exception chain for debugging."""
    messages = [str(exception)]
    current = exception
    while hasattr(current, '__cause__') and current.__cause__:
        current = current.__cause__
        messages.append(f"Caused by: {str(current)}")
    return " -> ".join(messages)
```

**Application to Refactored**:
- Implement in `src/core/exceptions.py`
- Apply throughout all components for consistent error handling
- Ensure proper exception chaining for debugging

### 2. Component Cleanup Pattern

**Original Location**: `Original_Project/modules/center_pole_module.py`

**Working Pattern**:
```python
def cleanup(self, autocad_interface) -> None:
    """Clean up created entities on failure."""
    if hasattr(self, '_created_entities'):
        for entity in self._created_entities:
            try:
                if hasattr(entity, 'Delete'):
                    entity.Delete()
                elif hasattr(autocad_interface, 'delete_entity'):
                    autocad_interface.delete_entity(entity)
            except:
                pass  # Ignore cleanup errors
        self._created_entities = []
    
    self.is_generated = False
    if hasattr(self, 'logger'):
        self.logger.info(f"{self.component_name} cleanup completed")
```

**Application to Refactored**:
- Implement in all component modules
- Ensure proper entity tracking for cleanup
- Apply graceful error handling in cleanup

---

## Summary

These working patterns provide the foundation for implementing proven functionality within the refactored modular architecture. Each pattern has been tested in the original codebase and should be applied while maintaining the benefits of the refactored structure:

1. **Preserve modular independence** while applying working coordination patterns
2. **Maintain manageable file sizes** through proper component delegation  
3. **Apply proven error handling** throughout the refactored structure
4. **Implement working UI patterns** in the appropriate refactored panels
5. **Ensure AutoCAD integration** follows working COM interface patterns

The key to success is understanding **why** these patterns work in the original and implementing the **same logic** within the **refactored architecture** rather than simply copying code.