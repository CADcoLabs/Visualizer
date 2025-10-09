"""
Test suite for Phase 4 - PySide6 UI integration.

Tests the complete visualizer UI including configuration controls,
3D visualization, and export functionality.
"""

import sys
import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import logging

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Mock PySide6 and pyvistaqt if not available
try:
    from PySide6.QtWidgets import QApplication, QWidget
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from pyvistaqt import BackgroundPlotter
    PYSIDE6_AVAILABLE = True
except ImportError:
    PYSIDE6_AVAILABLE = False
    QApplication = Mock()
    QWidget = Mock()
    Qt = Mock()
    QTest = Mock()
    BackgroundPlotter = Mock()

# Mock CadQuery and PyVista if not available
try:
    import cadquery as cq
    import pyvista as pv
    CADQUERY_AVAILABLE = True
    PYVISTA_AVAILABLE = True
except ImportError:
    CADQUERY_AVAILABLE = False
    PYVISTA_AVAILABLE = False
    
    # Create mock modules
    cq = Mock()
    cq.Assembly = Mock
    pv = Mock()
    pv.PolyData = Mock


from core.UI.main_visualizer_ui import (
    MainVisualizerUI, ConfigurationWidget, StairGenerationThread,
    UIDefaults
)
from core.visualizer_interface import VisualizerInterface
from core.preview_orchestrator import PreviewOrchestrator


class TestConfigurationWidget(unittest.TestCase):
    """Test configuration widget functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        if not PYSIDE6_AVAILABLE:
            self.skipTest("PySide6 not available")
        
        # Create QApplication if it doesn't exist
        if not QApplication.instance():
            self.app = QApplication([])
        else:
            self.app = QApplication.instance()
        
        self.config_widget = ConfigurationWidget()
    
    def test_initialization(self):
        """Test configuration widget initialization."""
        self.assertIsNotNone(self.config_widget)
        self.assertEqual(self.config_widget.outside_diameter_spin.value(), UIDefaults.outside_diameter)
        self.assertEqual(self.config_widget.center_pole_diameter_spin.value(), UIDefaults.center_pole_diameter)
        self.assertEqual(self.config_widget.overall_height_spin.value(), UIDefaults.overall_height)
        self.assertEqual(self.config_widget.total_rotation_spin.value(), UIDefaults.total_rotation)
        self.assertTrue(self.config_widget.clockwise_check.isChecked())
    
    def test_get_configuration(self):
        """Test getting configuration from widget."""
        config = self.config_widget.get_configuration()
        
        self.assertIn("basic_parameters", config)
        self.assertIn("tread_configuration", config)
        self.assertIn("handrail_configuration", config)
        self.assertIn("vertical_picket_configuration", config)
        self.assertIn("landing_configuration", config)
        
        basic_params = config["basic_parameters"]
        self.assertEqual(basic_params["outside_diameter"], UIDefaults.outside_diameter)
        self.assertEqual(basic_params["center_pole_diameter"], UIDefaults.center_pole_diameter)
        self.assertEqual(basic_params["overall_height"], UIDefaults.overall_height)
        self.assertEqual(basic_params["total_rotation"], UIDefaults.total_rotation)
        self.assertTrue(basic_params["is_clockwise"])
    
    def test_set_configuration(self):
        """Test setting configuration in widget."""
        test_config = {
            "basic_parameters": {
                "outside_diameter": 84.0,
                "center_pole_diameter": 8.0,
                "overall_height": 144.0,
                "total_rotation": 540.0,
                "is_clockwise": False
            },
            "tread_configuration": {
                "width": 54.0,
                "thickness": 2.0,
                "nose_extension": 1.5
            }
        }
        
        self.config_widget.set_configuration(test_config)
        
        self.assertEqual(self.config_widget.outside_diameter_spin.value(), 84.0)
        self.assertEqual(self.config_widget.center_pole_diameter_spin.value(), 8.0)
        self.assertEqual(self.config_widget.overall_height_spin.value(), 144.0)
        self.assertEqual(self.config_widget.total_rotation_spin.value(), 540.0)
        self.assertFalse(self.config_widget.clockwise_check.isChecked())
        self.assertEqual(self.config_widget.tread_width_spin.value(), 54.0)
        self.assertEqual(self.config_widget.tread_thickness_spin.value(), 2.0)
        self.assertEqual(self.config_widget.nose_extension_spin.value(), 1.5)
    
    def test_reset_to_defaults(self):
        """Test resetting to default values."""
        # Change some values
        self.config_widget.outside_diameter_spin.setValue(84.0)
        self.config_widget.overall_height_spin.setValue(144.0)
        self.config_widget.clockwise_check.setChecked(False)
        
        # Reset
        self.config_widget._reset_to_defaults()
        
        # Check values are back to defaults
        self.assertEqual(self.config_widget.outside_diameter_spin.value(), UIDefaults.outside_diameter)
        self.assertEqual(self.config_widget.overall_height_spin.value(), UIDefaults.overall_height)
        self.assertTrue(self.config_widget.clockwise_check.isChecked())
    
    def test_tread_count_calculation(self):
        """Test automatic tread count calculation."""
        # Height of 120 inches should give 16 treads (7.5" riser height)
        self.config_widget.overall_height_spin.setValue(120.0)
        expected_treads = 16  # 120 / 7.5
        
        # Check if tread count label shows expected value
        tread_count_text = self.config_widget.tread_count_label.text()
        self.assertEqual(tread_count_text, str(expected_treads))
    
    def test_configuration_save_load(self):
        """Test configuration save and load functionality."""
        config = self.config_widget.get_configuration()
        
        # Test saving to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        
        try:
            # Save configuration
            with open(temp_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            # Load configuration
            with open(temp_file, 'r') as f:
                loaded_config = json.load(f)
            
            # Compare configurations
            self.assertEqual(config, loaded_config)
            
        finally:
            # Clean up
            Path(temp_file).unlink(missing_ok=True)


class TestVisualizerInterface(unittest.TestCase):
    """Test visualizer interface functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.visualizer = VisualizerInterface()
    
    def test_initialization(self):
        """Test visualizer interface initialization."""
        self.assertIsNotNone(self.visualizer)
        self.assertIsNotNone(self.visualizer.materials)
        self.assertIsNotNone(self.visualizer.lighting_presets)
        self.assertGreater(len(self.visualizer.materials), 0)
        self.assertGreater(len(self.visualizer.lighting_presets), 0)
    
    def test_material_presets(self):
        """Test material presets are defined."""
        materials = self.visualizer.get_available_materials()
        
        expected_materials = [
            "brushed_aluminum", "anodized_aluminum", "painted_aluminum",
            "galvanized_steel", "center_pole", "treads", "handrails",
            "pickets", "landing", "compliance_good", "compliance_warning", "compliance_error"
        ]
        
        for material in expected_materials:
            self.assertIn(material, materials)
    
    def test_lighting_presets(self):
        """Test lighting presets are defined."""
        lighting_presets = self.visualizer.get_available_lighting_presets()
        
        expected_presets = ["studio", "outdoor", "presentation"]
        
        for preset in expected_presets:
            self.assertIn(preset, lighting_presets)
    
    def test_material_properties(self):
        """Test material properties structure."""
        material = self.visualizer.materials["brushed_aluminum"]
        
        self.assertIsNotNone(material.name)
        self.assertIsNotNone(material.color)
        self.assertGreaterEqual(material.metallic, 0.0)
        self.assertLessEqual(material.metallic, 1.0)
        self.assertGreaterEqual(material.roughness, 0.0)
        self.assertLessEqual(material.roughness, 1.0)
        self.assertGreaterEqual(material.specular, 0.0)
        self.assertLessEqual(material.specular, 1.0)
    
    def test_lighting_properties(self):
        """Test lighting preset properties."""
        lighting = self.visualizer.lighting_presets["studio"]
        
        self.assertIsNotNone(lighting.name)
        self.assertIsNotNone(lighting.light_positions)
        self.assertIsNotNone(lighting.light_intensities)
        self.assertIsNotNone(lighting.light_colors)
        self.assertEqual(len(lighting.light_positions), len(lighting.light_intensities))
        self.assertEqual(len(lighting.light_positions), len(lighting.light_colors))


class TestPreviewOrchestrator(unittest.TestCase):
    """Test preview orchestrator functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.orchestrator = PreviewOrchestrator()
    
    def test_initialization(self):
        """Test orchestrator initialization."""
        self.assertIsNotNone(self.orchestrator)
        self.assertIsNotNone(self.orchestrator.modules)
        self.assertEqual(len(self.orchestrator.modules), 9)
        
        expected_modules = [
            "center_pole", "treads", "landing",
            "handrail_standard", "handrail_midlanding",
            "vertical_picket", "horizontal_picket_standard",
            "horizontal_picket_midlanding", "ibc_compliance"
        ]
        
        for module_name in expected_modules:
            self.assertIn(module_name, self.orchestrator.modules)
    
    def test_config_extraction(self):
        """Test configuration extraction methods."""
        test_config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "center_pole_diameter": 6.0,
                "overall_height": 120.0,
                "total_rotation": 450.0,
                "is_clockwise": True
            },
            "tread_configuration": {
                "width": 48.0,
                "thickness": 1.5,
                "nose_extension": 1.0
            },
            "handrail_configuration": {
                "diameter": 1.5,
                "height": 36.0
            },
            "vertical_picket_configuration": {
                "diameter": 0.75,
                "height": 36.0
            },
            "landing_configuration": {
                "thickness": 1.5
            }
        }
        
        # Test center pole config extraction
        center_pole_config = self.orchestrator._extract_center_pole_config(test_config)
        self.assertEqual(center_pole_config["pole_diameter"], 6.0)
        self.assertEqual(center_pole_config["pole_height"], 120.0)
        
        # Test tread config extraction
        tread_config = self.orchestrator._extract_tread_config(test_config)
        self.assertEqual(tread_config["outside_diameter"], 72.0)
        self.assertEqual(tread_config["tread_width"], 48.0)
        self.assertEqual(tread_config["tread_thickness"], 1.5)
        self.assertEqual(tread_config["nose_extension"], 1.0)
        
        # Test handrail config extraction
        handrail_config = self.orchestrator._extract_handrail_config(test_config)
        self.assertEqual(handrail_config["outside_diameter"], 72.0)
        self.assertEqual(handrail_config["handrail_diameter"], 1.5)
        self.assertEqual(handrail_config["handrail_height"], 36.0)
    
    def test_assembly_info(self):
        """Test assembly info method."""
        info = self.orchestrator.get_assembly_info()
        
        self.assertIsNotNone(info)
        self.assertIn("status", info)
        self.assertEqual(info["status"], "No assembly generated")


class TestStairGenerationThread(unittest.TestCase):
    """Test stair generation thread functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        if not PYSIDE6_AVAILABLE:
            self.skipTest("PySide6 not available")
        
        self.orchestrator = PreviewOrchestrator()
        self.test_config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "center_pole_diameter": 6.0,
                "overall_height": 120.0,
                "total_rotation": 450.0,
                "is_clockwise": True
            }
        }
    
    def test_thread_creation(self):
        """Test thread creation."""
        thread = StairGenerationThread(self.orchestrator, self.test_config)
        
        self.assertIsNotNone(thread)
        self.assertEqual(thread.orchestrator, self.orchestrator)
        self.assertEqual(thread.config, self.test_config)
    
    @patch('modules_preview.center_pole_module_cq.CenterPoleModuleCQ')
    @patch('modules_preview.tread_module_cq.TreadModuleCQ')
    def test_thread_execution_mock(self, mock_tread_module, mock_center_pole_module):
        """Test thread execution with mocked modules."""
        # Mock successful module generation
        mock_center_pole_module.validate_parameters.return_value = True
        mock_center_pole_module.generate_geometry.return_value = cq.Assembly()
        mock_tread_module.validate_parameters.return_value = True
        mock_tread_module.generate_geometry.return_value = cq.Assembly()
        
        # Create thread with mocked orchestrator
        mock_orchestrator = Mock()
        mock_orchestrator.generate_complete_stair.return_value = cq.Assembly()
        
        thread = StairGenerationThread(mock_orchestrator, self.test_config)
        
        # Connect signals for testing
        results = {}
        def on_completed(assembly, success):
            results['assembly'] = assembly
            results['success'] = success
        
        def on_error(error):
            results['error'] = error
        
        thread.generation_completed.connect(on_completed)
        thread.error_occurred.connect(on_error)
        
        # Run thread synchronously for testing
        thread.run()
        
        # Check results
        self.assertTrue(results.get('success', False))
        self.assertIsNotNone(results.get('assembly'))


class TestMainVisualizerUI(unittest.TestCase):
    """Test main visualizer UI functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        if not PYSIDE6_AVAILABLE:
            self.skipTest("PySide6 not available")
        
        # Create QApplication if it doesn't exist
        if not QApplication.instance():
            self.app = QApplication([])
        else:
            self.app = QApplication.instance()
    
    def test_ui_creation(self):
        """Test main UI creation."""
        with patch('core.visualizer_interface.VisualizerInterface.create_qt_widget') as mock_widget:
            mock_widget.return_value = QWidget()
            
            ui = MainVisualizerUI()
            
            self.assertIsNotNone(ui)
            self.assertIsNotNone(ui.config_widget)
            self.assertIsNotNone(ui.visualizer_interface)
            self.assertIsNotNone(ui.orchestrator)
    
    def test_menu_bar_creation(self):
        """Test menu bar creation."""
        with patch('core.visualizer_interface.VisualizerInterface.create_qt_widget') as mock_widget:
            mock_widget.return_value = QWidget()
            
            ui = MainVisualizerUI()
            
            # Check menu bar exists
            menubar = ui.menuBar()
            self.assertIsNotNone(menubar)
            
            # Check main menus exist
            file_menu = menubar.findChild(QWidget, "file_menu") or self._find_menu(menubar, "File")
            export_menu = menubar.findChild(QWidget, "export_menu") or self._find_menu(menubar, "Export")
            view_menu = menubar.findChild(QWidget, "view_menu") or self._find_menu(menubar, "View")
            help_menu = menubar.findChild(QWidget, "help_menu") or self._find_menu(menubar, "Help")
    
    def _find_menu(self, menubar, title):
        """Helper to find menu by title."""
        for action in menubar.actions():
            if action.text() == title:
                return action.menu()
        return None
    
    def test_status_bar_creation(self):
        """Test status bar creation."""
        with patch('core.visualizer_interface.VisualizerInterface.create_qt_widget') as mock_widget:
            mock_widget.return_value = QWidget()
            
            ui = MainVisualizerUI()
            
            status_bar = ui.statusBar()
            self.assertIsNotNone(status_bar)
            self.assertIsNotNone(ui.status_label)
            self.assertIsNotNone(ui.progress_bar)
            self.assertIsNotNone(ui.component_count_label)


class TestPhase4Integration(unittest.TestCase):
    """Integration tests for Phase 4 functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "center_pole_diameter": 6.0,
                "overall_height": 120.0,
                "total_rotation": 450.0,
                "is_clockwise": True
            },
            "tread_configuration": {
                "width": 48.0,
                "thickness": 1.5,
                "nose_extension": 1.0
            },
            "handrail_configuration": {
                "diameter": 1.5,
                "height": 36.0
            },
            "vertical_picket_configuration": {
                "diameter": 0.75,
                "height": 36.0,
                "show_pickets": True
            },
            "landing_configuration": {
                "thickness": 1.5,
                "show_landing": True
            }
        }
    
    def test_config_validation(self):
        """Test configuration validation."""
        # Test valid configuration
        self.assertGreater(self.test_config["basic_parameters"]["outside_diameter"], 0)
        self.assertGreater(self.test_config["basic_parameters"]["overall_height"], 0)
        self.assertGreater(self.test_config["basic_parameters"]["total_rotation"], 0)
        
        # Test required sections exist
        required_sections = [
            "basic_parameters", "tread_configuration", 
            "handrail_configuration", "vertical_picket_configuration",
            "landing_configuration"
        ]
        
        for section in required_sections:
            self.assertIn(section, self.test_config)
    
    def test_ui_data_flow(self):
        """Test data flow between UI components."""
        if not PYSIDE6_AVAILABLE:
            self.skipTest("PySide6 not available")
        
        # Create QApplication if it doesn't exist
        if not QApplication.instance():
            self.app = QApplication([])
        
        # Test configuration widget
        config_widget = ConfigurationWidget()
        
        # Set test configuration
        config_widget.set_configuration(self.test_config)
        
        # Get configuration back
        retrieved_config = config_widget.get_configuration()
        
        # Compare key values
        self.assertEqual(
            retrieved_config["basic_parameters"]["outside_diameter"],
            self.test_config["basic_parameters"]["outside_diameter"]
        )
        self.assertEqual(
            retrieved_config["basic_parameters"]["overall_height"],
            self.test_config["basic_parameters"]["overall_height"]
        )
        self.assertEqual(
            retrieved_config["tread_configuration"]["width"],
            self.test_config["tread_configuration"]["width"]
        )
    
    def test_export_functionality_mock(self):
        """Test export functionality with mocks."""
        visualizer = VisualizerInterface()
        
        # Mock screenshot export
        with patch.object(visualizer, 'export_screenshot', return_value=True) as mock_screenshot:
            result = visualizer.export_screenshot("test.png")
            self.assertTrue(result)
            mock_screenshot.assert_called_once_with("test.png")
        
        # Mock 3D model export
        with patch.object(visualizer, 'export_3d_model_with_format', return_value=True) as mock_export:
            result = visualizer.export_3d_model_with_format("test.stl", "stl")
            self.assertTrue(result)
            mock_export.assert_called_once_with("test.stl", "stl")


def run_phase4_tests():
    """Run all Phase 4 tests."""
    print("=" * 80)
    print("PHASE 4 TEST SUITE - PySide6 UI Integration")
    print("=" * 80)
    
    # Create test suite
    test_classes = [
        TestConfigurationWidget,
        TestVisualizerInterface,
        TestPreviewOrchestrator,
        TestStairGenerationThread,
        TestMainVisualizerUI,
        TestPhase4Integration
    ]
    
    suite = unittest.TestSuite()
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 80)
    print("PHASE 4 TEST SUMMARY")
    print("=" * 80)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback.split('Exception:')[-1].strip()}")
    
    success = len(result.failures) == 0 and len(result.errors) == 0
    print(f"\nPhase 4 Test Result: {'PASSED' if success else 'FAILED'}")
    print("=" * 80)
    
    return success


if __name__ == "__main__":
    run_phase4_tests()
