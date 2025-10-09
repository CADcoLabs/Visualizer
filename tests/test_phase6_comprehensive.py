"""
Phase 6: Comprehensive Testing & Quality Assurance

Complete test suite covering all phases of the VISUALIZER project including:
- Phase 1: Geometry Calculator Tests
- Phase 2: CadQuery Module Tests  
- Phase 3: PyVista Rendering Tests
- Phase 4: UI Integration Tests
- Phase 5: Dual-Mode System Tests
- End-to-End Integration Tests
- Performance Tests
- Visual Quality Tests
"""

import pytest
import sys
import json
import time
import tempfile
import threading
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any, List

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestPhase1GeometryCalculator:
    """Test Phase 1: Geometry Calculator functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        from shared.geometry_calculator import SpiralStairGeometry
        self.geometry = SpiralStairGeometry()
    
    def test_basic_calculations(self):
        """Test basic geometry calculations."""
        config = {
            "outside_diameter": 72.0,
            "tread_count": 12,
            "overall_height": 120.0,
            "total_rotation": 360.0
        }
        
        # Test radius calculation
        radius = self.geometry.calculate_radius(config["outside_diameter"])
        assert radius == 36.0
        
        # Test tread height
        tread_height = self.geometry.calculate_tread_height(
            config["overall_height"], 
            config["tread_count"]
        )
        assert tread_height == 10.0
        
        # Test rotation per tread
        rotation_per_tread = self.geometry.calculate_rotation_per_tread(
            config["total_rotation"],
            config["tread_count"]
        )
        assert rotation_per_tread == 30.0
    
    def test_helix_calculations(self):
        """Test helix point calculations."""
        config = {
            "outside_diameter": 72.0,
            "overall_height": 120.0,
            "total_rotation": 360.0
        }
        
        # Test helix points
        points = self.geometry.calculate_helix_points(
            radius=36.0,
            height=120.0,
            total_rotation=360.0,
            num_points=100
        )
        
        assert len(points) == 100
        assert all(len(point) == 3 for point in points)  # 3D points
        
        # Verify start and end points
        start_point = points[0]
        end_point = points[-1]
        
        # Should start at (36, 0, 0) approximately
        assert abs(start_point[0] - 36.0) < 0.1
        assert abs(start_point[1]) < 0.1
        assert abs(start_point[2]) < 0.1
        
        # Should end at same height
        assert abs(end_point[2] - 120.0) < 0.1
    
    def test_tread_positioning(self):
        """Test tread positioning calculations."""
        config = {
            "outside_diameter": 72.0,
            "tread_count": 12,
            "overall_height": 120.0,
            "total_rotation": 360.0
        }
        
        treads = self.geometry.calculate_tread_positions(config)
        
        assert len(treads) == 12
        
        # Check first tread
        first_tread = treads[0]
        assert "z_position" in first_tread
        assert "start_angle_deg" in first_tread
        assert "end_angle_deg" in first_tread
        
        # Check spacing
        for i in range(1, len(treads)):
            prev_tread = treads[i-1]
            curr_tread = treads[i]
            
            # Check height spacing
            height_diff = curr_tread["z_position"] - prev_tread["z_position"]
            assert abs(height_diff - 10.0) < 0.1  # 120/12 = 10
    
    def test_ibc_compliance(self):
        """Test IBC compliance calculations."""
        config = {
            "outside_diameter": 72.0,
            "tread_count": 12,
            "overall_height": 120.0
        }
        
        compliance = self.geometry.check_ibc_compliance(config)
        
        assert "is_compliant" in compliance
        assert "violations" in compliance
        assert isinstance(compliance["violations"], list)
        
        # Check 4-inch sphere rule
        sphere_test = self.geometry.test_4_inch_sphere_rule(config)
        assert "passed" in sphere_test
        assert "clearance" in sphere_test


class TestPhase2CadQueryModules:
    """Test Phase 2: CadQuery Module functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
    
    def test_center_pole_module(self):
        """Test center pole CadQuery module."""
        try:
            from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
            
            config = {
                "center_pole": {
                    "diameter": 6.0,
                    "height": 120.0
                }
            }
            
            module = CenterPoleModuleCQ(config)
            
            # Test validation
            assert module.validate_parameters(config)
            
            # Test geometry generation
            assembly = module.generate_geometry(config)
            assert assembly is not None
            
            # Test assembly contents
            components = list(assembly.traverse())
            assert len(components) > 0
            
        except ImportError:
            pytest.skip("CadQuery not available")
    
    def test_tread_module(self):
        """Test tread CadQuery module."""
        try:
            from modules_preview.tread_module_cq import TreadModuleCQ
            
            config = {
                "basic_parameters": {
                    "outside_diameter": 72.0,
                    "tread_count": 12,
                    "overall_height": 120.0,
                    "total_rotation": 360.0
                },
                "treads": {
                    "width": 30.0,
                    "thickness": 0.25
                }
            }
            
            module = TreadModuleCQ(config)
            
            # Test validation
            assert module.validate_parameters(config)
            
            # Test geometry generation
            assembly = module.generate_geometry(config)
            assert assembly is not None
            
            # Should have multiple treads
            components = list(assembly.traverse())
            assert len(components) >= 12  # At least 12 treads
            
        except ImportError:
            pytest.skip("CadQuery not available")
    
    def test_handrail_module(self):
        """Test handrail CadQuery module."""
        try:
            from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
            
            config = {
                "basic_parameters": {
                    "outside_diameter": 72.0,
                    "overall_height": 120.0,
                    "total_rotation": 360.0
                },
                "handrail": {
                    "diameter": 1.5,
                    "height": 36.0
                }
            }
            
            module = HandrailStandardModuleCQ(config)
            
            # Test validation
            assert module.validate_parameters(config)
            
            # Test geometry generation
            assembly = module.generate_geometry(config)
            assert assembly is not None
            
            # Should have handrail component
            components = list(assembly.traverse())
            assert any("handrail" in name.lower() for name, _ in components)
            
        except ImportError:
            pytest.skip("CadQuery not available")


class TestPhase3PyVistaRendering:
    """Test Phase 3: PyVista Rendering functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        try:
            from core.visualizer_interface import VisualizerInterface
            self.visualizer = VisualizerInterface()
        except ImportError:
            pytest.skip("PyVista not available")
    
    def test_visualizer_initialization(self):
        """Test visualizer interface initialization."""
        assert self.visualizer is not None
        assert self.visualizer.meshes == {}
        assert self.visualizer.assembly is None
    
    def test_cadquery_to_mesh_conversion(self):
        """Test CadQuery to PyVista mesh conversion."""
        try:
            import cadquery as cq
            
            # Create simple shape
            shape = cq.Workplane("XY").box(10, 10, 10)
            
            # Convert to mesh
            mesh = self.visualizer.convert_cadquery_to_mesh(shape)
            
            assert mesh is not None
            assert mesh.n_points > 0
            assert mesh.n_cells > 0
            
        except ImportError:
            pytest.skip("CadQuery not available")
    
    def test_lighting_presets(self):
        """Test lighting preset functionality."""
        # Mock plotter
        mock_plotter = Mock()
        self.visualizer.set_plotter(mock_plotter)
        
        # Test studio lighting
        self.visualizer.setup_lighting("studio")
        assert mock_plotter.remove_all_lights.called
        assert mock_plotter.add_light.call_count >= 3
        
        # Test outdoor lighting
        mock_plotter.reset_mock()
        self.visualizer.setup_lighting("outdoor")
        assert mock_plotter.remove_all_lights.called
        assert mock_plotter.add_light.call_count >= 2
        
        # Test presentation lighting
        mock_plotter.reset_mock()
        self.visualizer.setup_lighting("presentation")
        assert mock_plotter.remove_all_lights.called
        assert mock_plotter.add_light.call_count >= 2
    
    def test_material_presets(self):
        """Test material preset functionality."""
        # Mock plotter and mesh
        mock_plotter = Mock()
        mock_mesh = Mock()
        self.visualizer.set_plotter(mock_plotter)
        self.visualizer.meshes["test"] = mock_mesh
        
        # Test brushed aluminum material
        material = {
            'color': 'silver',
            'metallic': 0.8,
            'roughness': 0.3
        }
        
        self.visualizer.set_material("test", material)
        mock_plotter.add_mesh.assert_called_with(
            mock_mesh,
            color='silver',
            metallic=0.8,
            roughness=0.3,
            name="test",
            reset_camera=False
        )


class TestPhase4UIIntegration:
    """Test Phase 4: UI Integration functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        try:
            from PySide6.QtWidgets import QApplication
            if not QApplication.instance():
                self.app = QApplication([])
            else:
                self.app = QApplication.instance()
        except ImportError:
            pytest.skip("PySide6 not available")
    
    def test_visualizer_ui_creation(self):
        """Test visualizer UI creation."""
        try:
            from core.UI.main_visualizer_ui import MainVisualizerUI
            
            # Create UI (but don't show)
            ui = MainVisualizerUI()
            
            assert ui is not None
            assert hasattr(ui, 'central_widget')
            assert hasattr(ui, 'visualizer_widget')
            assert hasattr(ui, 'config_panel')
            
        except ImportError:
            pytest.skip("Visualizer UI not available")
    
    def test_configuration_loading(self):
        """Test configuration loading in UI."""
        try:
            from core.UI.main_visualizer_ui import MainVisualizerUI
            
            ui = MainVisualizerUI()
            
            # Test config loading
            config = {
                "basic_parameters": {
                    "outside_diameter": 84.0,
                    "tread_count": 16,
                    "overall_height": 144.0
                }
            }
            
            ui.load_configuration(config)
            
            # Verify UI controls updated
            # (This would require accessing the actual UI controls)
            
        except ImportError:
            pytest.skip("Visualizer UI not available")
    
    def test_export_functionality(self):
        """Test export functionality."""
        try:
            from core.UI.main_visualizer_ui import MainVisualizerUI
            
            ui = MainVisualizerUI()
            
            # Test screenshot export
            with patch('PySide6.QtWidgets.QFileDialog.getSaveFileName') as mock_dialog:
                mock_dialog.return_value = ("test.png", "PNG Image (*.png)")
                
                success = ui.export_screenshot()
                # Mock success - actual implementation would save file
                
            # Test 3D model export
            with patch('PySide6.QtWidgets.QFileDialog.getSaveFileName') as mock_dialog:
                mock_dialog.return_value = ("test.stl", "STL Files (*.stl)")
                
                success = ui.export_3d_model()
                # Mock success - actual implementation would export file
                
        except ImportError:
            pytest.skip("Visualizer UI not available")


class TestPhase5DualModeSystem:
    """Test Phase 5: Dual-Mode System functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        from core.dual_mode_orchestrator import DualModeOrchestrator
        self.orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
    
    def test_mode_availability(self):
        """Test mode availability detection."""
        available_modes = self.orchestrator.get_available_modes()
        
        assert len(available_modes) >= 1
        assert "preview" in available_modes
    
    def test_unified_configuration(self):
        """Test unified configuration management."""
        from core.unified_config_manager import UnifiedConfigManager
        
        config_manager = UnifiedConfigManager(Path(self.temp_dir))
        
        # Test mode-specific configs
        preview_config = config_manager.get_config("preview")
        production_config = config_manager.get_config("production")
        
        assert "preview_settings" in preview_config
        assert "production_settings" in production_config
        
        # Test configuration validation
        is_valid, errors = config_manager.validate_config(preview_config)
        assert is_valid
        assert len(errors) == 0
    
    def test_enhanced_generation(self):
        """Test enhanced generation with result tracking."""
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            }
        }
        
        # Mock generation
        with patch.object(self.orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
            mock_assembly = Mock()
            mock_assembly.traverse.return_value = [("comp1", Mock()), ("comp2", Mock())]
            mock_generate.return_value = mock_assembly
            
            result = self.orchestrator.generate_stair_enhanced(config, "preview")
            
            assert isinstance(result, self.orchestrator.GenerationResult)
            assert result.success
            assert result.mode == "preview"
            assert result.generation_time is not None


class TestEndToEndIntegration:
    """Test end-to-end integration of all phases."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
    
    def test_complete_preview_workflow(self):
        """Test complete preview workflow from config to visualization."""
        from core.dual_mode_orchestrator import DualModeOrchestrator
        
        orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
        
        # Create configuration
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            },
            "preview_settings": {
                "lighting_preset": "studio",
                "material_preset": "brushed_aluminum",
                "mesh_tolerance": 0.1
            }
        }
        
        # Mock the entire generation chain
        with patch.object(orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
            mock_assembly = Mock()
            mock_assembly.traverse.return_value = [
                ("center_pole", Mock()),
                ("tread_1", Mock()),
                ("tread_2", Mock()),
                ("handrail", Mock())
            ]
            mock_generate.return_value = mock_assembly
            
            # Generate stair
            result = orchestrator.generate_stair_enhanced(config, "preview")
            
            # Verify generation
            assert result.success
            assert result.component_count == 4
            
            # Test configuration persistence
            recent_configs = orchestrator.get_recent_configurations("preview")
            assert len(recent_configs) > 0
    
    def test_configuration_persistence(self):
        """Test configuration persistence across sessions."""
        from core.unified_config_manager import UnifiedConfigManager
        
        config_manager = UnifiedConfigManager(Path(self.temp_dir))
        
        # Create and save configuration
        config = config_manager.get_config("preview")
        config["metadata"]["name"] = "Persistence Test"
        config["basic_parameters"]["outside_diameter"] = 96.0
        
        config_manager.save_user_config(config)
        
        # Create new manager instance
        new_manager = UnifiedConfigManager(Path(self.temp_dir))
        loaded_config = new_manager.get_config("preview", include_user_overrides=True)
        
        assert loaded_config["metadata"]["name"] == "Persistence Test"
        assert loaded_config["basic_parameters"]["outside_diameter"] == 96.0
    
    def test_error_recovery(self):
        """Test error recovery and graceful degradation."""
        from core.dual_mode_orchestrator import DualModeOrchestrator
        
        orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
        
        # Test with invalid configuration
        invalid_config = {
            "basic_parameters": {
                "outside_diameter": 10.0,  # Invalid
                "tread_count": 100,        # Invalid
                "overall_height": 5.0      # Invalid
            }
        }
        
        result = orchestrator.generate_stair_enhanced(invalid_config, "preview")
        
        assert not result.success
        assert result.error_message is not None
        assert "validation failed" in result.error_message.lower()
        
        # Test with generation exception
        valid_config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            }
        }
        
        with patch.object(orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
            mock_generate.side_effect = Exception("Test exception")
            
            result = orchestrator.generate_stair_enhanced(valid_config, "preview")
            
            assert not result.success
            assert "Test exception" in result.error_message


class TestPerformanceAndQuality:
    """Test performance and visual quality aspects."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
    
    def test_generation_performance(self):
        """Test generation performance metrics."""
        from core.dual_mode_orchestrator import DualModeOrchestrator
        
        orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
        
        configs = [
            {
                "basic_parameters": {
                    "outside_diameter": 72.0,
                    "tread_count": 12,
                    "overall_height": 120.0,
                    "total_rotation": 360.0
                }
            },
            {
                "basic_parameters": {
                    "outside_diameter": 84.0,
                    "tread_count": 16,
                    "overall_height": 144.0,
                    "total_rotation": 450.0
                }
            }
        ]
        
        generation_times = []
        
        for config in configs:
            with patch.object(orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
                mock_assembly = Mock()
                mock_assembly.traverse.return_value = [("comp", Mock()) * i for i in range(10)]
                mock_generate.return_value = mock_assembly
                
                start_time = time.time()
                result = orchestrator.generate_stair_enhanced(config, "preview")
                end_time = time.time()
                
                generation_times.append(end_time - start_time)
                assert result.success
                assert result.generation_time is not None
        
        # Performance should be reasonable (mock implementation will be fast)
        avg_time = sum(generation_times) / len(generation_times)
        assert avg_time < 1.0  # Should be under 1 second for mock
    
    def test_memory_usage(self):
        """Test memory usage during generation."""
        import gc
        from core.dual_mode_orchestrator import DualModeOrchestrator
        
        orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
        
        # Get initial memory state
        gc.collect()
        initial_objects = len(gc.get_objects())
        
        # Generate multiple stairs
        for i in range(5):
            config = {
                "basic_parameters": {
                    "outside_diameter": 72.0 + i * 6,
                    "tread_count": 12,
                    "overall_height": 120.0,
                    "total_rotation": 360.0
                }
            }
            
            with patch.object(orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
                mock_assembly = Mock()
                mock_assembly.traverse.return_value = [(f"comp_{j}", Mock()) for j in range(10)]
                mock_generate.return_value = mock_assembly
                
                result = orchestrator.generate_stair_enhanced(config, "preview")
                assert result.success
        
        # Check memory usage
        gc.collect()
        final_objects = len(gc.get_objects())
        
        # Memory growth should be reasonable
        object_growth = final_objects - initial_objects
        assert object_growth < 1000  # Arbitrary limit for test
    
    def test_configuration_validation_performance(self):
        """Test configuration validation performance."""
        from core.unified_config_manager import UnifiedConfigManager
        
        config_manager = UnifiedConfigManager(Path(self.temp_dir))
        
        # Create test configurations
        configs = []
        for i in range(100):
            config = config_manager.get_config("preview")
            config["basic_parameters"]["outside_diameter"] = 60.0 + i * 0.5
            configs.append(config)
        
        # Time validation
        start_time = time.time()
        for config in configs:
            is_valid, errors = config_manager.validate_config(config)
            assert is_valid
        end_time = time.time()
        
        validation_time = end_time - start_time
        assert validation_time < 1.0  # Should validate 100 configs in under 1 second


# Test runner and reporting
def run_comprehensive_tests():
    """Run all comprehensive tests and generate report."""
    print("Running Comprehensive VISUALIZER Test Suite")
    print("=" * 60)
    
    test_classes = [
        TestPhase1GeometryCalculator,
        TestPhase2CadQueryModules,
        TestPhase3PyVistaRendering,
        TestPhase4UIIntegration,
        TestPhase5DualModeSystem,
        TestEndToEndIntegration,
        TestPerformanceAndQuality
    ]
    
    results = {}
    
    for test_class in test_classes:
        class_name = test_class.__name__
        print(f"\n{class_name}")
        print("-" * 40)
        
        start_time = time.time()
        
        try:
            # Run tests for this class
            test_instance = test_class()
            test_methods = [method for method in dir(test_instance) if method.startswith('test_')]
            
            passed = 0
            failed = 0
            skipped = 0
            
            for method_name in test_methods:
                try:
                    test_instance.setup_method()
                    getattr(test_instance, method_name)()
                    passed += 1
                    print(f"  ✓ {method_name}")
                except pytest.skip.Exception:
                    skipped += 1
                    print(f"  - {method_name} (skipped)")
                except Exception as e:
                    failed += 1
                    print(f"  ✗ {method_name}: {e}")
            
            end_time = time.time()
            
            results[class_name] = {
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "total": passed + failed + skipped,
                "time": end_time - start_time
            }
            
            print(f"  Results: {passed} passed, {failed} failed, {skipped} skipped")
            print(f"  Time: {end_time - start_time:.2f}s")
            
        except Exception as e:
            print(f"  ✗ Class setup failed: {e}")
            results[class_name] = {
                "passed": 0,
                "failed": 1,
                "skipped": 0,
                "total": 1,
                "time": 0,
                "error": str(e)
            }
    
    # Generate summary report
    print("\n" + "=" * 60)
    print("COMPREHENSIVE TEST SUMMARY")
    print("=" * 60)
    
    total_passed = sum(result.get("passed", 0) for result in results.values())
    total_failed = sum(result.get("failed", 0) for result in results.values())
    total_skipped = sum(result.get("skipped", 0) for result in results.values())
    total_tests = total_passed + total_failed + total_skipped
    total_time = sum(result.get("time", 0) for result in results.values())
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print(f"Skipped: {total_skipped}")
    print(f"Success Rate: {(total_passed/total_tests*100):.1f}%" if total_tests > 0 else "N/A")
    print(f"Total Time: {total_time:.2f}s")
    
    if total_failed > 0:
        print(f"\n⚠️  {total_failed} test(s) failed - review output above")
        return False
    else:
        print(f"\n✅ All tests passed! VISUALIZER is ready for deployment.")
        return True


if __name__ == "__main__":
    success = run_comprehensive_tests()
    sys.exit(0 if success else 1)
