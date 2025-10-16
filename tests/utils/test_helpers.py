"""Common test utilities for VISUALIZER project."""
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple
import cadquery as cq


def load_test_config(config_name: str) -> Dict[str, Any]:
    """
    Load a test configuration from the fixtures directory.
    
    Args:
        config_name: Name of the config file (without .json extension)
        
    Returns:
        Configuration dictionary
    """
    fixtures_dir = Path(__file__).parent.parent / "fixtures" / "test_configs"
    config_path = fixtures_dir / f"{config_name}.json"
    
    if not config_path.exists():
        raise FileNotFoundError(f"Test configuration not found: {config_path}")
    
    with open(config_path, 'r') as f:
        return json.load(f)


def create_simple_cadquery_assembly() -> cq.Assembly:
    """
    Create a simple CadQuery assembly for testing purposes.
    
    Returns:
        Simple CadQuery Assembly with basic geometry
    """
    # Create a simple box as a test object
    box = cq.Workplane("XY").box(10, 10, 10)
    
    # Create assembly
    assembly = cq.Assembly()
    assembly.add(box, name="test_box")
    
    return assembly


def measure_assembly_bounds(assembly: cq.Assembly) -> Dict[str, float]:
    """
    Measure the bounding box of a CadQuery assembly.
    
    Args:
        assembly: CadQuery Assembly
        
    Returns:
        Dictionary with bounding box dimensions
    """
    # Export to temporary STL to get accurate bounds
    with tempfile.NamedTemporaryFile(suffix='.stl', delete=False) as tmp:
        temp_path = tmp.name
    
    try:
        assembly.save(temp_path, exportType='STL')
        mesh = cq.importers.importStl(temp_path)
        
        bb = mesh.BoundingBox()
        return {
            'x_length': bb.xlen,
            'y_length': bb.ylen,
            'z_length': bb.zlen,
            'x_min': bb.xmin,
            'x_max': bb.xmax,
            'y_min': bb.ymin,
            'y_max': bb.ymax,
            'z_min': bb.zmin,
            'z_max': bb.zmax
        }
    finally:
        os.unlink(temp_path)


def verify_module_independence(module_path: str, module_name: str) -> List[str]:
    """
    Verify that a module has no cross-module dependencies.
    
    Args:
        module_path: Path to the module file
        module_name: Name of the module being tested
        
    Returns:
        List of violations (empty if independent)
    """
    with open(module_path, 'r') as f:
        content = f.read()
    
    # Define forbidden modules (all other modules_preview modules)
    forbidden_modules = [
        'modules_preview.center_pole_module_cq',
        'modules_preview.tread_module_cq',
        'modules_preview.landing_module_cq',
        'modules_preview.handrail_standard_module_cq',
        'modules_preview.handrail_midlanding_module_cq',
        'modules_preview.vertical_picket_module_cq',
        'modules_preview.horizontal_picket_standard_module_cq',
        'modules_preview.horizontal_picket_midlanding_module_cq',
        'modules_preview.ibc_compliance_module_cq'
    ]
    
    # Remove current module from forbidden list
    current_module = f'modules_preview.{module_name}'
    forbidden_modules = [m for m in forbidden_modules if m != current_module]
    
    violations = []
    for line in content.split('\n'):
        line = line.strip()
        if line.startswith(('import ', 'from ')):
            for forbidden in forbidden_modules:
                if forbidden in line:
                    violations.append(f"Cross-module import in {module_name}: {line}")
    
    return violations


class PerformanceTimer:
    """Context manager for timing operations."""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.duration = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.time()
        self.duration = self.end_time - self.start_time
    
    def assert_within(self, max_duration: float, operation: str):
        """Assert that the operation completed within the maximum duration."""
        if self.duration is None:
            raise AssertionError("Timer was not stopped")
        
        if self.duration > max_duration:
            raise AssertionError(
                f"{operation} took {self.duration:.3f}s, "
                f"exceeding maximum of {max_duration:.3f}s"
            )


def create_invalid_configs() -> List[Dict[str, Any]]:
    """
    Create a list of invalid configurations for error testing.
    
    Returns:
        List of invalid configuration dictionaries
    """
    return [
        # Missing required parameters
        {"basic_parameters": {"outside_diameter": 60.0}},
        
        # Invalid types
        {
            "basic_parameters": {
                "outside_diameter": "invalid",  # String instead of float
                "overall_height": 120.0,
                "total_rotation": 360.0,
                "is_clockwise": True,
                "center_pole_diameter": 4.0
            }
        },
        
        # Out of range values
        {
            "basic_parameters": {
                "outside_diameter": -5.0,  # Negative diameter
                "overall_height": 120.0,
                "total_rotation": 360.0,
                "is_clockwise": True,
                "center_pole_diameter": 4.0
            }
        },
        
        # Zero values
        {
            "basic_parameters": {
                "outside_diameter": 0.0,  # Zero diameter
                "overall_height": 120.0,
                "total_rotation": 360.0,
                "is_clockwise": True,
                "center_pole_diameter": 4.0
            }
        },
        
        # Extremely large values
        {
            "basic_parameters": {
                "outside_diameter": 1000.0,  # Too large
                "overall_height": 120.0,
                "total_rotation": 360.0,
                "is_clockwise": True,
                "center_pole_diameter": 4.0
            }
        }
    ]


def compare_geometries_tolerance(geom1: Any, geom2: Any, tolerance: float = 0.01) -> bool:
    """
    Compare two geometries within a tolerance.
    
    Args:
        geom1: First geometry object
        geom2: Second geometry object
        tolerance: Tolerance for comparison
        
    Returns:
        True if geometries match within tolerance
    """
    try:
        # Get bounding boxes
        bb1 = geom1.BoundingBox()
        bb2 = geom2.BoundingBox()
        
        # Compare dimensions
        dimensions_match = (
            abs(bb1.xlen - bb2.xlen) < tolerance and
            abs(bb1.ylen - bb2.ylen) < tolerance and
            abs(bb1.zlen - bb2.zlen) < tolerance
        )
        
        # Compare centers
        center1 = geom1.val().Center()
        center2 = geom2.val().Center()
        centers_match = (
            abs(center1.x - center2.x) < tolerance and
            abs(center1.y - center2.y) < tolerance and
            abs(center1.z - center2.z) < tolerance
        )
        
        return dimensions_match and centers_match
    except Exception:
        # If comparison fails, return False
        return False
