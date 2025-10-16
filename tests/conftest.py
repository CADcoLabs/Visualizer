"""Shared pytest fixtures for VISUALIZER testing."""
import pytest
import json
import os
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures"


@pytest.fixture
def basic_config():
    """Minimal valid stair configuration."""
    return {
        "basic_parameters": {
            "outside_diameter": 48.0,
            "overall_height": 84.0,
            "total_rotation": 180.0,
            "is_clockwise": True,
            "center_pole_diameter": 3.0
        },
        "handrail_configuration": {
            "diameter": 1.25,
            "height": 36.0
        },
        "vertical_picket_configuration": {
            "diameter": 0.5,
            "height": 36.0
        },
        "tread_configuration": {
            "thickness": 0.25,
            "width": 24.0
        },
        "landing_configuration": {
            "has_landing": False,
            "diameter": 48.0,
            "thickness": 0.25
        }
    }


@pytest.fixture
def typical_config():
    """Standard 12-tread stair configuration."""
    return {
        "basic_parameters": {
            "outside_diameter": 60.0,
            "overall_height": 120.0,
            "total_rotation": 360.0,
            "is_clockwise": True,
            "center_pole_diameter": 4.0
        },
        "handrail_configuration": {
            "diameter": 1.5,
            "height": 36.0
        },
        "vertical_picket_configuration": {
            "diameter": 0.75,
            "height": 36.0
        },
        "tread_configuration": {
            "thickness": 0.25,
            "width": 30.0
        },
        "landing_configuration": {
            "has_landing": False,
            "diameter": 60.0,
            "thickness": 0.25
        }
    }


@pytest.fixture
def geometry_calculator():
    """Shared geometry calculator instance."""
    from shared.geometry_calculator import SpiralStairGeometry
    return SpiralStairGeometry()


@pytest.fixture
def small_stair_config():
    """Load small stair configuration from fixture."""
    config_path = FIXTURES_DIR / "test_configs" / "small_stair.json"
    with open(config_path, 'r') as f:
        return json.load(f)


@pytest.fixture
def medium_stair_config():
    """Load medium stair configuration from fixture."""
    config_path = FIXTURES_DIR / "test_configs" / "medium_stair.json"
    with open(config_path, 'r') as f:
        return json.load(f)


@pytest.fixture
def large_stair_config():
    """Load large stair configuration from fixture."""
    config_path = FIXTURES_DIR / "test_configs" / "large_stair.json"
    with open(config_path, 'r') as f:
        return json.load(f)


@pytest.fixture
def mock_visualizer():
    """Mock visualizer for testing without full rendering."""
    class MockVisualizer:
        def __init__(self):
            self.current_assembly = None
            self.mesh_cache = {}
            self.current_lighting = "studio"
            self.current_material_mapping = {}
            
        def visualize_stair(self, assembly, **kwargs):
            self.current_assembly = assembly
            return True  # Mock success
            
        def export_screenshot(self, filename="test.png"):
            return True  # Mock success
            
        def export_3d_model_with_format(self, filename, format="stl"):
            return True  # Mock success
    
    return MockVisualizer()


# NO shared fixtures between modules - each module must be testable independently
# The following fixture demonstrates independence testing for a specific module
@pytest.fixture
def module_isolation_test():
    """Helper fixture to test module isolation."""
    def check_module_independence(module_path: str, allowed_imports: list):
        """Check that a module imports only allowed dependencies."""
        with open(module_path, 'r') as f:
            content = f.read()
        
        # Extract import statements
        import_lines = []
        for line in content.split('\n'):
            if line.strip().startswith(('import ', 'from ')):
                import_lines.append(line.strip())
        
        # Check for forbidden imports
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
        
        violations = []
        for imp in import_lines:
            for forbidden in forbidden_modules:
                if forbidden in imp and forbidden not in allowed_imports:
                    violations.append(f"Cross-module import detected: {imp}")
        
        return violations
    
    return check_module_independence
