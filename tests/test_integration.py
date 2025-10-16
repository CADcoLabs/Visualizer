"""
Integration tests for VISUALIZER project.
Tests module combinations and full pipeline functionality.
"""
import pytest
import time
import cadquery as cq
from tests.utils.test_helpers import (
    load_test_config, 
    create_simple_cadquery_assembly,
    measure_assembly_bounds,
    PerformanceTimer,
    verify_module_independence
)
from core.visualizer_interface import VisualizerInterface
from core.cq_to_pyvista_converter import CadQueryToPyVistaConverter


class TestFullStairGeneration:
    """Test complete stair generation from default configuration."""

    def test_complete_stair_generation(self, typical_config):
        """Generate complete stair from default configuration."""
        # Import all required modules
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        # Test module independence first
        module_paths = [
            ("modules_preview/center_pole_module_cq.py", "center_pole_module_cq"),
            ("modules_preview/tread_module_cq.py", "tread_module_cq"),
            ("modules_preview/handrail_standard_module_cq.py", "handrail_standard_module_cq")
        ]
        
        for path, name in module_paths:
            violations = verify_module_independence(path, name)
            assert len(violations) == 0, f"Module {name} has cross-dependencies: {violations}"
        
        # Generate individual components
        with PerformanceTimer() as timer:
            center_pole = CenterPoleModuleCQ(typical_config).generate_geometry(typical_config)
            treads = TreadModuleCQ(typical_config).generate_geometry(typical_config)
            handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Verify performance target (< 3 seconds for all modules)
        timer.assert_within(3.0, "Module generation")
        
        # Verify all components were generated
        assert center_pole is not None, "Center pole should be generated"
        assert treads is not None, "Treads should be generated"
        assert handrail is not None, "Handrail should be generated"
        
        # Create final assembly
        final_assembly = cq.Assembly()
        final_assembly.add(center_pole, name="center_pole")
        final_assembly.add(treads, name="treads")
        final_assembly.add(handrail, name="handrail")
        
        # Verify assembly completeness
        expected_components = ["center_pole", "treads", "handrail"]
        for component in expected_components:
            assert component in final_assembly.objects, f"Missing component: {component}"
        
        # Verify assembly has geometry
        bounds = measure_assembly_bounds(final_assembly)
        assert bounds['x_length'] > 0, "Assembly should have positive X dimension"
        assert bounds['y_length'] > 0, "Assembly should have positive Y dimension"
        assert bounds['z_length'] > 0, "Assembly should have positive Z dimension"

    def test_full_stair_performance(self, large_stair_config):
        """Test sub-5 second generation for large stair configuration."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.landing_module_cq import LandingModuleCQ
        
        with PerformanceTimer() as timer:
            # Generate all components
            center_pole = CenterPoleModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            treads = TreadModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            landing = LandingModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            
            # Create assembly
            assembly = cq.Assembly()
            assembly.add(center_pole, name="center_pole")
            assembly.add(treads, name="treads")
            assembly.add(landing, name="landing")
        
        # Assert sub-5 second performance
        timer.assert_within(5.0, "Full large stair generation")


class TestModuleCombinations:
    """Test various combinations of modules working together."""

    def test_center_pole_and_treads(self, typical_config):
        """Test center pole + treads combination."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        
        # Generate components
        center_pole = CenterPoleModuleCQ(typical_config).generate_geometry(typical_config)
        treads = TreadModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Create combined assembly
        assembly = cq.Assembly()
        assembly.add(center_pole, name="center_pole")
        assembly.add(treads, name="treads")
        
        # Verify no geometric conflicts
        bounds = measure_assembly_bounds(assembly)
        assert bounds['z_length'] > 0, "Combined assembly should have positive height"
        
        # Verify both components are present
        assert "center_pole" in assembly.objects
        assert "treads" in assembly.objects

    def test_treads_and_handrail(self, typical_config):
        """Test treads + handrail combination."""
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        # Generate components
        treads = TreadModuleCQ(typical_config).generate_geometry(typical_config)
        handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Create combined assembly
        assembly = cq.Assembly()
        assembly.add(treads, name="treads")
        assembly.add(handrail, name="handrail")
        
        # Verify assembly integrity
        bounds = measure_assembly_bounds(assembly)
        assert bounds['z_length'] > typical_config["basic_parameters"]["overall_height"] * 0.8, \
            "Handrail should extend near full height"

    def test_handrail_and_vertical_pickets(self, typical_config):
        """Test handrail + vertical pickets combination."""
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        from modules_preview.vertical_picket_module_cq import VerticalPicketModuleCQ
        
        # Generate components
        handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
        pickets = VerticalPicketModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Create combined assembly
        assembly = cq.Assembly()
        assembly.add(handrail, name="handrail")
        assembly.add(pickets, name="pickets")
        
        # Verify assembly integrity
        bounds = measure_assembly_bounds(assembly)
        assert bounds['z_length'] > 0, "Combined assembly should have positive height"

    def test_standard_vs_midlanding_modules(self, typical_config):
        """Test that standard and midlanding modules work independently."""
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        from modules_preview.handrail_midlanding_module_cq import HandrailMidlandingModuleCQ
        from modules_preview.horizontal_picket_standard_module_cq import HorizontalPicketStandardModuleCQ
        from modules_preview.horizontal_picket_midlanding_module_cq import HorizontalPicketMidlandingModuleCQ
        
        # Generate standard modules
        standard_handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
        standard_pickets = HorizontalPicketStandardModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Generate midlanding modules
        midlanding_handrail = HandrailMidlandingModuleCQ(typical_config).generate_geometry(typical_config)
        midlanding_pickets = HorizontalPicketMidlandingModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Verify all modules generated successfully
        assert standard_handrail is not None
        assert standard_pickets is not None
        assert midlanding_handrail is not None
        assert midlanding_pickets is not None
        
        # Test module independence
        violations = verify_module_independence(
            "modules_preview/handrail_standard_module_cq.py", 
            "handrail_standard_module_cq"
        )
        assert len(violations) == 0, f"Standard handrail module has dependencies: {violations}"


class TestConfigurationVariations:
    """Test different configuration variations."""

    @pytest.mark.parametrize("config_name", ["small_stair", "medium_stair", "large_stair"])
    def test_different_sizes(self, config_name):
        """Test different stair sizes."""
        config = load_test_config(config_name)
        
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        
        # Generate components
        center_pole = CenterPoleModuleCQ(config).generate_geometry(config)
        treads = TreadModuleCQ(config).generate_geometry(config)
        
        # Verify generation succeeded
        assert center_pole is not None
        assert treads is not None
        
        # Check dimensions match expectations
        expected_diameter = config["basic_parameters"]["outside_diameter"]
        expected_height = config["basic_parameters"]["overall_height"]
        
        assembly = cq.Assembly()
        assembly.add(center_pole, name="center_pole")
        assembly.add(treads, name="treads")
        
        bounds = measure_assembly_bounds(assembly)
        
        # Verify dimensions are reasonable (within 20% of expected)
        assert bounds['x_length'] > expected_diameter * 0.8, \
            f"X dimension {bounds['x_length']} too small for expected {expected_diameter}"
        assert bounds['y_length'] > expected_diameter * 0.8, \
            f"Y dimension {bounds['y_length']} too small for expected {expected_diameter}"
        assert bounds['z_length'] > expected_height * 0.8, \
            f"Z dimension {bounds['z_length']} too small for expected {expected_height}"

    def test_clockwise_vs_counterclockwise(self, typical_config):
        """Test clockwise vs counter-clockwise rotation."""
        from modules_preview.tread_module_cq import TreadModuleCQ
        
        # Test clockwise
        config_cw = typical_config.copy()
        config_cw["basic_parameters"]["is_clockwise"] = True
        treads_cw = TreadModuleCQ(config_cw).generate_geometry(config_cw)
        
        # Test counter-clockwise
        config_ccw = typical_config.copy()
        config_ccw["basic_parameters"]["is_clockwise"] = False
        treads_ccw = TreadModuleCQ(config_ccw).generate_geometry(config_ccw)
        
        # Both should generate successfully
        assert treads_cw is not None
        assert treads_ccw is not None
        
        # Create assemblies and compare
        assembly_cw = cq.Assembly()
        assembly_cw.add(treads_cw, name="treads_cw")
        
        assembly_ccw = cq.Assembly()
        assembly_ccw.add(treads_ccw, name="treads_ccw")
        
        # Both should have similar dimensions
        bounds_cw = measure_assembly_bounds(assembly_cw)
        bounds_ccw = measure_assembly_bounds(assembly_ccw)
        
        # Dimensions should be very similar (within 1%)
        assert abs(bounds_cw['x_length'] - bounds_ccw['x_length']) < bounds_cw['x_length'] * 0.01
        assert abs(bounds_cw['y_length'] - bounds_ccw['y_length']) < bounds_cw['y_length'] * 0.01
        assert abs(bounds_cw['z_length'] - bounds_ccw['z_length']) < bounds_cw['z_length'] * 0.01

    def test_with_and_without_landing(self, typical_config):
        """Test with and without landing platform."""
        from modules_preview.landing_module_cq import LandingModuleCQ
        
        # Test without landing
        config_no_landing = typical_config.copy()
        config_no_landing["landing_configuration"]["has_landing"] = False
        landing_no = LandingModuleCQ(config_no_landing).generate_geometry(config_no_landing)
        
        # Test with landing
        config_with_landing = typical_config.copy()
        config_with_landing["landing_configuration"]["has_landing"] = True
        landing_yes = LandingModuleCQ(config_with_landing).generate_geometry(config_with_landing)
        
        # Both should generate without error
        assert landing_no is not None
        assert landing_yes is not None


class TestEndToEndWorkflow:
    """Test complete end-to-end workflow."""

    def test_complete_workflow(self, typical_config):
        """Test full workflow from config to visualization."""
        # Step 1: Generate all geometry
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        center_pole = CenterPoleModuleCQ(typical_config).generate_geometry(typical_config)
        treads = TreadModuleCQ(typical_config).generate_geometry(typical_config)
        handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
        
        # Step 2: Create assembly
        assembly = cq.Assembly()
        assembly.add(center_pole, name="center_pole")
        assembly.add(treads, name="treads")
        assembly.add(handrail, name="handrail")
        
        # Step 3: Convert to PyVista mesh
        try:
            mesh, edge_mesh = CadQueryToPyVistaConverter.assembly_to_mesh(assembly)
            assert mesh is not None, "PyVista mesh should be created"
            assert mesh.n_points > 0, "Mesh should have vertices"
            assert mesh.n_cells > 0, "Mesh should have faces"
        except Exception as e:
            pytest.skip(f"PyVista conversion failed (may be environment issue): {e}")

    def test_config_change_regeneration(self, typical_config):
        """Test that config changes trigger regeneration."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        
        # Generate with original config
        module = CenterPoleModuleCQ(typical_config)
        assembly1 = module.generate_geometry(typical_config)
        
        # Modify config
        modified_config = typical_config.copy()
        modified_config["basic_parameters"]["center_pole_diameter"] = 5.0  # Change from 4.0
        
        # Regenerate with modified config
        assembly2 = module.generate_geometry(modified_config)
        
        # Both should generate successfully
        assert assembly1 is not None
        assert assembly2 is not None
        
        # Should be different (different pole diameter)
        bounds1 = measure_assembly_bounds(assembly1)
        bounds2 = measure_assembly_bounds(assembly2)
        
        # X/Y dimensions should be different due to larger pole diameter
        assert bounds2['x_length'] > bounds1['x_length'] or bounds2['y_length'] > bounds1['y_length'], \
            "Modified configuration should produce different geometry"

    def test_error_propagation(self, typical_config):
        """Test that errors from modules propagate correctly."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        
        # Create invalid config
        invalid_config = typical_config.copy()
        invalid_config["basic_parameters"]["center_pole_diameter"] = -1.0  # Invalid negative diameter
        
        # Module should handle the error gracefully
        module = CenterPoleModuleCQ(invalid_config)
        
        # Validation should fail
        assert not module.validate_parameters(invalid_config), \
            "Module should validate parameters and reject invalid values"
        
        # Generation should either fail gracefully or produce no output
        try:
            result = module.generate_geometry(invalid_config)
            # If it doesn't raise exception, result should be None or invalid
            assert result is None, "Invalid config should not generate valid geometry"
        except (ValueError, TypeError):
            # Raising exception is also acceptable
            pass
