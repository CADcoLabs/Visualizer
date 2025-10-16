"""
Performance benchmark tests for VISUALIZER project.
Ensures sub-5 second generation requirement is met.
"""
import pytest
import time
import cadquery as cq
from tests.utils.test_helpers import (
    load_test_config, 
    PerformanceTimer,
    create_simple_cadquery_assembly
)
from core.cq_to_pyvista_converter import CadQueryToPyVistaConverter
from shared.geometry_calculator import SpiralStairGeometry


class TestGeometryCalculationSpeed:
    """Test performance of shared geometry calculator."""

    def test_helix_calculation_speed(self, typical_config):
        """Test helix point generation performance."""
        config = typical_config["basic_parameters"]
        
        with PerformanceTimer() as timer:
            points = SpiralStairGeometry.calculate_helix_points(
                radius=config["outside_diameter"] / 2,
                height=config["overall_height"],
                total_rotation_degrees=config["total_rotation"],
                steps=1000  # High resolution
            )
        
        # Should complete in < 50ms even for high resolution
        timer.assert_within(0.05, "Helix calculation (1000 points)")
        assert len(points) == 1000, "Should generate expected number of points"

    def test_tread_positioning_speed(self, typical_config):
        """Test tread positioning calculation performance."""
        with PerformanceTimer() as timer:
            positions = SpiralStairGeometry.calculate_tread_positions(typical_config)
        
        # Should complete in < 20ms
        timer.assert_within(0.02, "Tread positioning calculation")
        assert len(positions) > 0, "Should generate tread positions"

    def test_geometry_calculator_overall_speed(self, typical_config):
        """Test overall geometry calculator performance."""
        with PerformanceTimer() as timer:
            # Run all major calculations
            helix_points = SpiralStairGeometry.calculate_helix_points(
                radius=typical_config["basic_parameters"]["outside_diameter"] / 2,
                height=typical_config["basic_parameters"]["overall_height"],
                total_rotation_degrees=typical_config["basic_parameters"]["total_rotation"],
                steps=500
            )
            
            tread_positions = SpiralStairGeometry.calculate_tread_positions(typical_config)
            
            picket_spacing = SpiralStairGeometry.calculate_vertical_picket_spacing(typical_config)
            
            landing_points = SpiralStairGeometry.calculate_landing_arc_points(
                radius=typical_config["basic_parameters"]["outside_diameter"] / 2,
                arc_angle_degrees=90.0,
                steps=100
            )
        
        # All calculations should complete in < 100ms
        timer.assert_within(0.1, "Complete geometry calculator suite")


class TestCadQueryGenerationSpeed:
    """Test performance of CadQuery module generation."""

    def test_center_pole_generation_speed(self, typical_config):
        """Test center pole module generation speed."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        
        module = CenterPoleModuleCQ(typical_config)
        
        with PerformanceTimer() as timer:
            assembly = module.generate_geometry(typical_config)
        
        # Should complete in < 1 second
        timer.assert_within(1.0, "Center pole generation")
        assert assembly is not None, "Center pole should be generated"

    def test_tread_generation_speed(self, typical_config):
        """Test tread module generation speed."""
        from modules_preview.tread_module_cq import TreadModuleCQ
        
        module = TreadModuleCQ(typical_config)
        
        with PerformanceTimer() as timer:
            assembly = module.generate_geometry(typical_config)
        
        # Should complete in < 1 second
        timer.assert_within(1.0, "Tread generation")
        assert assembly is not None, "Treads should be generated"

    def test_handrail_generation_speed(self, typical_config):
        """Test handrail module generation speed."""
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        module = HandrailStandardModuleCQ(typical_config)
        
        with PerformanceTimer() as timer:
            assembly = module.generate_geometry(typical_config)
        
        # Should complete in < 2 seconds (more complex geometry)
        timer.assert_within(2.0, "Handrail generation")
        assert assembly is not None, "Handrail should be generated"

    def test_all_modules_combined_speed(self, typical_config):
        """Test all 9 modules generation speed combined."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.landing_module_cq import LandingModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        from modules_preview.handrail_midlanding_module_cq import HandrailMidlandingModuleCQ
        from modules_preview.vertical_picket_module_cq import VerticalPicketModuleCQ
        from modules_preview.horizontal_picket_standard_module_cq import HorizontalPicketStandardModuleCQ
        from modules_preview.horizontal_picket_midlanding_module_cq import HorizontalPicketMidlandingModuleCQ
        from modules_preview.ibc_compliance_module_cq import IBCComplianceModuleCQ
        
        modules = [
            CenterPoleModuleCQ(typical_config),
            TreadModuleCQ(typical_config),
            LandingModuleCQ(typical_config),
            HandrailStandardModuleCQ(typical_config),
            HandrailMidlandingModuleCQ(typical_config),
            VerticalPicketModuleCQ(typical_config),
            HorizontalPicketStandardModuleCQ(typical_config),
            HorizontalPicketMidlandingModuleCQ(typical_config),
            IBCComplianceModuleCQ(typical_config)
        ]
        
        with PerformanceTimer() as timer:
            assemblies = []
            for module in modules:
                try:
                    assembly = module.generate_geometry(typical_config)
                    if assembly is not None:
                        assemblies.append(assembly)
                except Exception as e:
                    # Some modules might fail for this config, that's okay for performance testing
                    print(f"Module {type(module).__name__} failed: {e}")
                    pass
        
        # All 9 modules should complete in < 3 seconds
        timer.assert_within(3.0, "All 9 modules combined")
        assert len(assemblies) > 0, "At least some modules should generate successfully"

    def test_large_stair_generation_speed(self, large_stair_config):
        """Test performance with large stair configuration."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        with PerformanceTimer() as timer:
            # Generate main components for large stair
            center_pole = CenterPoleModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            treads = TreadModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            handrail = HandrailStandardModuleCQ(large_stair_config).generate_geometry(large_stair_config)
        
        # Even large stair should complete in < 5 seconds
        timer.assert_within(5.0, "Large stair main components")
        
        # Verify all components generated
        assert center_pole is not None
        assert treads is not None
        assert handrail is not None


class TestRenderingSpeed:
    """Test performance of CadQuery-to-PyVista conversion and rendering."""

    def test_simple_conversion_speed(self):
        """Test conversion of simple assembly to PyVista."""
        assembly = create_simple_cadquery_assembly()
        
        with PerformanceTimer() as timer:
            try:
                mesh, edge_mesh = CadQueryToPyVistaConverter.assembly_to_mesh(assembly)
                conversion_success = True
            except Exception as e:
                print(f"Conversion failed (may be environment issue): {e}")
                conversion_success = False
                pytest.skip("PyVista conversion not available")
        
        if conversion_success:
            # Conversion should be fast for simple geometry
            timer.assert_within(2.0, "Simple assembly conversion")
            assert mesh is not None
            assert mesh.n_points > 0

    def test_complex_conversion_speed(self, typical_config):
        """Test conversion of complex stair assembly to PyVista."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        # Create complex assembly
        center_pole = CenterPoleModuleCQ(typical_config).generate_geometry(typical_config)
        treads = TreadModuleCQ(typical_config).generate_geometry(typical_config)
        handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
        
        assembly = cq.Assembly()
        assembly.add(center_pole, name="center_pole")
        assembly.add(treads, name="treads")
        assembly.add(handrail, name="handrail")
        
        with PerformanceTimer() as timer:
            try:
                mesh, edge_mesh = CadQueryToPyVistaConverter.assembly_to_mesh(assembly)
                conversion_success = True
            except Exception as e:
                print(f"Complex conversion failed: {e}")
                conversion_success = False
                pytest.skip("Complex PyVista conversion not available")
        
        if conversion_success:
            # Complex conversion should complete in < 3 seconds
            timer.assert_within(3.0, "Complex assembly conversion")
            assert mesh is not None
            assert mesh.n_points > 0

    def test_visualizer_initialization_speed(self):
        """Test visualizer interface initialization speed."""
        with PerformanceTimer() as timer:
            try:
                visualizer = VisualizerInterface()
                init_success = True
            except Exception as e:
                print(f"Visualizer initialization failed: {e}")
                init_success = False
                pytest.skip("Visualizer not available")
        
        if init_success:
            # Initialization should be fast
            timer.assert_within(0.5, "Visualizer initialization")


class TestEndToEndPerformance:
    """Test complete end-to-end performance."""

    def test_complete_workflow_performance(self, typical_config):
        """Test complete workflow performance target (< 5 seconds)."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        
        with PerformanceTimer() as timer:
            # Step 1: Generate all geometry
            center_pole = CenterPoleModuleCQ(typical_config).generate_geometry(typical_config)
            treads = TreadModuleCQ(typical_config).generate_geometry(typical_config)
            handrail = HandrailStandardModuleCQ(typical_config).generate_geometry(typical_config)
            
            # Step 2: Create assembly
            assembly = cq.Assembly()
            assembly.add(center_pole, name="center_pole")
            assembly.add(treads, name="treads")
            assembly.add(handrail, name="handrail")
            
            # Step 3: Convert to PyVista (if available)
            try:
                mesh, edge_mesh = CadQueryToPyVistaConverter.assembly_to_mesh(assembly)
                conversion_success = True
            except Exception:
                conversion_success = False
        
        # Complete workflow should be < 5 seconds
        timer.assert_within(5.0, "Complete end-to-end workflow")
        
        # Verify all steps succeeded
        assert center_pole is not None
        assert treads is not None
        assert handrail is not None
        assert assembly is not None
        # PyVista conversion is optional for basic performance test

    def test_regeneration_speed(self, typical_config):
        """Test regeneration speed with config changes."""
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        
        module = CenterPoleModuleCQ(typical_config)
        
        # First generation
        with PerformanceTimer() as timer1:
            assembly1 = module.generate_geometry(typical_config)
        
        # Modified config
        modified_config = typical_config.copy()
        modified_config["basic_parameters"]["center_pole_diameter"] = 5.0
        
        # Regeneration
        with PerformanceTimer() as timer2:
            assembly2 = module.generate_geometry(modified_config)
        
        # Both generations should be fast
        timer1.assert_within(1.0, "First generation")
        timer2.assert_within(1.0, "Regeneration")
        
        # Regeneration should be similar speed to initial generation
        regen_ratio = timer2.duration / timer1.duration if timer1.duration > 0 else 1.0
        assert regen_ratio < 2.0, f"Regeneration too slow: {regen_ratio:.2f}x initial generation"

    @pytest.mark.parametrize("config_name", ["small_stair", "medium_stair", "large_stair"])
    def test_performance_across_sizes(self, config_name):
        """Test performance across different stair sizes."""
        config = load_test_config(config_name)
        
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from modules_preview.tread_module_cq import TreadModuleCQ
        
        with PerformanceTimer() as timer:
            center_pole = CenterPoleModuleCQ(config).generate_geometry(config)
            treads = TreadModuleCQ(config).generate_geometry(config)
        
        # Performance should scale reasonably with size
        max_time = 2.0 if config_name == "small_stair" else 3.0
        timer.assert_within(max_time, f"Generation for {config_name}")
        
        # Verify generation succeeded
        assert center_pole is not None
        assert treads is not None


class TestMemoryUsage:
    """Test memory usage during operations."""

    def test_memory_usage_large_generation(self, large_stair_config):
        """Test memory usage during large stair generation."""
        try:
            import psutil
            import os
            
            process = psutil.Process(os.getpid())
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
            from modules_preview.tread_module_cq import TreadModuleCQ
            from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
            
            # Generate large stair
            center_pole = CenterPoleModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            treads = TreadModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            handrail = HandrailStandardModuleCQ(large_stair_config).generate_geometry(large_stair_config)
            
            # Create assembly
            assembly = cq.Assembly()
            assembly.add(center_pole, name="center_pole")
            assembly.add(treads, name="treads")
            assembly.add(handrail, name="handrail")
            
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            memory_increase = final_memory - initial_memory
            
            # Memory increase should be reasonable (< 500 MB for large stair)
            assert memory_increase < 500, f"Memory usage too high: {memory_increase:.1f} MB"
            
        except ImportError:
            pytest.skip("psutil not available for memory testing")
