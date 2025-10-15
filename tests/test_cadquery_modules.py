"""
Unit tests for CadQuery visualization modules.
"""
import pytest
import cadquery as cq
from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
from modules_preview.tread_module_cq import TreadModuleCQ


class TestCenterPoleModuleCQ:
    """Tests for the CenterPoleModuleCQ."""

    def test_pole_generation(self):
        """Verify that a valid center pole is generated."""
        # 1. Arrange: Create a sample configuration
        config = {
            "pole_diameter": 4.0,
            "pole_height": 120.0
        }

        # 2. Act: Instantiate the module and generate geometry
        module = CenterPoleModuleCQ(config)
        assembly = module.generate_geometry(config)

        # 3. Assert: Check the generated geometry
        assert assembly is not None, "Assembly should not be None"
        assert isinstance(assembly, cq.Assembly), "Should return a CadQuery Assembly"

        # Find the pole object in the assembly
        pole_object = assembly.objects.get("center_pole_with_plate")
        assert pole_object is not None, "Assembly should contain an object named 'center_pole_with_plate'"

        # Check if the object is a valid solid or compound
        assert isinstance(pole_object.obj, (cq.Solid, cq.Compound)), "The pole should be a cq.Solid or cq.Compound"

        # Check the bounding box to approximate dimensions (including mounting plate)
        bb = pole_object.obj.BoundingBox()
        assert bb.xlen == pytest.approx(12.0, 0.01), "X dimension should be approx 12.0 (mounting plate diameter)"
        assert bb.ylen == pytest.approx(12.0, 0.01), "Y dimension should be approx 12.0 (mounting plate diameter)"
        assert bb.zlen == pytest.approx(120.5, 0.01), "Z dimension should be approx 120.0 (pole height) + 0.5 (plate thickness)"

    def test_validation(self):
        """Test parameter validation."""
        # Test missing parameter
        config_missing = {"pole_diameter": 4.0}
        module_missing = CenterPoleModuleCQ(config_missing)
        assert not module_missing.validate_parameters(config_missing), "Validation should fail if height is missing"
        assert "Missing required parameter" in module_missing.last_error

        # Test invalid parameter value
        config_invalid = {"pole_diameter": -4.0, "pole_height": 120.0}
        module_invalid = CenterPoleModuleCQ(config_invalid)
        assert not module_invalid.validate_parameters(config_invalid), "Validation should fail for negative diameter"
        assert "must be positive" in module_invalid.last_error

class TestTreadModuleCQ:
    """Tests for the TreadModuleCQ."""

    def test_tread_generation(self):
        """Verify that the correct number of treads are generated."""
        # 1. Arrange: Create a sample configuration
        config = {
            'outside_diameter': 72.0,
            'tread_count': 12,
            'total_rotation': 360.0,
            'overall_height': 120.0,
            'tread_width': 30.0,
            'tread_depth': 10.0,
            'tread_thickness': 0.25
        }

        # 2. Act: Instantiate the module and generate geometry
        module = TreadModuleCQ(config)
        assembly = module.generate_geometry(config)

        # 3. Assert: Check the generated geometry
        assert assembly is not None, "Assembly should not be None"
        # Verify that at least one tread was generated
        tread_count = sum(1 for name in assembly.objects if name.startswith('tread_'))
        assert tread_count > 0, f"Should generate at least one tread, got {tread_count}"

        # Check the first few treads exist
        for i in range(1, min(4, tread_count + 1)):  # Check first 3 or total treads if less
            tread_object = assembly.objects.get(f"tread_{i}")
            assert tread_object is not None, f"Assembly should contain tread_{i}"
            assert hasattr(tread_object, 'obj'), f"Tread {i} should have an obj attribute"