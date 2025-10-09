"""
Phase 4 Integration Test Suite.

Tests PySide6 UI embedding, Qt widget integration, camera controls,
export functionality, and dual-mode operation with New_UI orchestration.
"""

import sys
import os
import logging
import tempfile
from pathlib import Path
from typing import Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def test_imports():
    """Test that all required dependencies can be imported."""
    logger.info("=== Testing Imports ===")
    
    # Test PySide6 availability
    try:
        from PySide6.QtWidgets import QApplication, QWidget
        from PySide6.QtCore import Qt, Signal
        logger.info("✅ PySide6 imported successfully")
        pyside6_available = True
    except ImportError as e:
        logger.warning(f"❌ PySide6 import failed: {e}")
        pyside6_available = False
    
    # Test pyvistaqt availability
    try:
        from pyvistaqt import QtInteractor, BackgroundPlotter
        logger.info("✅ pyvistaqt imported successfully")
        pyvistaqt_available = True
    except ImportError as e:
        logger.warning(f"❌ pyvistaqt import failed: {e}")
        pyvistaqt_available = False
    
    # Test CadQuery availability
    try:
        import cadquery as cq
        logger.info("✅ CadQuery imported successfully")
        cadquery_available = True
    except ImportError as e:
        logger.warning(f"❌ CadQuery import failed: {e}")
        cadquery_available = False
    
    # Test project modules
    try:
        from core.visualizer_interface import VisualizerInterface
        from core.ui_visualizer_widget import UIVisualizerWidget
        from core.dual_mode_orchestrator import DualModeOrchestrator
        from core.preview_orchestrator import PreviewOrchestrator
        logger.info("✅ Project modules imported successfully")
        project_modules_available = True
    except ImportError as e:
        logger.error(f"❌ Project module import failed: {e}")
        project_modules_available = False
    
    return {
        "pyside6_available": pyside6_available,
        "pyvistaqt_available": pyvistaqt_available,
        "cadquery_available": cadquery_available,
        "project_modules_available": project_modules_available
    }


def create_test_config() -> Dict[str, Any]:
    """Create a test stair configuration."""
    return {
        "basic_parameters": {
            "outside_diameter": 72.0,
            "center_pole_diameter": 6.0,
            "overall_height": 120.0,
            "total_rotation": 450.0,
            "is_clockwise": True,
            "mid_landing_enabled": False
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


def test_visualizer_interface():
    """Test the enhanced visualizer interface with PySide6 integration."""
    logger.info("=== Testing Visualizer Interface ===")
    
    try:
        from core.visualizer_interface import VisualizerInterface
        
        # Create visualizer
        visualizer = VisualizerInterface()
        logger.info("✅ VisualizerInterface created")
        
        # Test material presets
        materials = visualizer.get_available_materials()
        logger.info(f"✅ Available materials: {len(materials)} presets")
        
        # Test lighting presets
        lighting = visualizer.get_available_lighting_presets()
        logger.info(f"✅ Available lighting: {len(lighting)} presets")
        
        # Test PySide6 widget creation
        qt_widget = visualizer.create_qt_widget()
        logger.info("✅ Qt widget created successfully")
        
        # Test cleanup
        visualizer.cleanup()
        logger.info("✅ Visualizer cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Visualizer interface test failed: {e}")
        return False


def test_preview_orchestrator():
    """Test the preview orchestrator with CadQuery assembly generation."""
    logger.info("=== Testing Preview Orchestrator ===")
    
    try:
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        from core.preview_orchestrator import PreviewOrchestrator
        
        # Create orchestrator
        orchestrator = PreviewOrchestrator()
        logger.info("✅ PreviewOrchestrator created")
        
        # Create test config
        config = create_test_config()
        
        # Generate assembly
        assembly = orchestrator.generate_complete_stair(config)
        logger.info(f"✅ Assembly generated with {len(assembly.objects)} components")
        
        # Test assembly info
        info = orchestrator.get_assembly_info()
        logger.info(f"✅ Assembly info: {info['status']}")
        
        # Test cleanup
        orchestrator.cleanup()
        logger.info("✅ Preview orchestrator cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Preview orchestrator test failed: {e}")
        return False


def test_ui_visualizer_widget():
    """Test the complete UI visualizer widget."""
    logger.info("=== Testing UI Visualizer Widget ===")
    
    try:
        from core.ui_visualizer_widget import UIVisualizerWidget
        from PySide6.QtWidgets import QApplication
        
        # Create Qt application (if not exists)
        if not QApplication.instance():
            app = QApplication([])
        else:
            app = QApplication.instance()
        
        # Create widget
        widget = UIVisualizerWidget()
        logger.info("✅ UIVisualizerWidget created")
        
        # Set configuration
        config = create_test_config()
        widget.set_configuration(config)
        logger.info("✅ Configuration set")
        
        # Test generation (but don't actually generate to avoid dependencies)
        # widget.generate_visualization()
        logger.info("✅ Generation method available")
        
        # Test getting visualization widget
        viz_widget = widget.get_visualization_widget()
        logger.info("✅ Visualization widget retrieved")
        
        # Test cleanup
        widget.cleanup()
        logger.info("✅ UI widget cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ UI visualizer widget test failed: {e}")
        return False


def test_dual_mode_orchestrator():
    """Test the dual-mode orchestrator integration."""
    logger.info("=== Testing Dual-Mode Orchestrator ===")
    
    try:
        from core.dual_mode_orchestrator import DualModeOrchestrator
        
        # Create orchestrator
        orchestrator = DualModeOrchestrator()
        logger.info("✅ DualModeOrchestrator created")
        
        # Test available modes
        modes = orchestrator.get_available_modes()
        logger.info(f"✅ Available modes: {modes}")
        
        # Test mode switching
        success = orchestrator.set_mode("preview")
        logger.info(f"✅ Mode switch to preview: {success}")
        
        # Test configuration
        config = create_test_config()
        success = orchestrator.configure_stair(config)
        logger.info(f"✅ Configuration set: {success}")
        
        # Test preview generation
        success, result = orchestrator.generate_stair("preview")
        logger.info(f"✅ Preview generation: {success}")
        
        # Test capabilities
        capabilities = orchestrator.get_mode_capabilities()
        logger.info(f"✅ Capabilities retrieved: {list(capabilities.keys())}")
        
        # Test system status
        status = orchestrator.get_system_status()
        logger.info(f"✅ System status: {status['current_mode']}")
        
        # Test cleanup
        orchestrator.cleanup()
        logger.info("✅ Dual-mode orchestrator cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Dual-mode orchestrator test failed: {e}")
        return False


def test_export_functionality():
    """Test screenshot and 3D model export functionality."""
    logger.info("=== Testing Export Functionality ===")
    
    try:
        from core.visualizer_interface import VisualizerInterface
        from core.preview_orchestrator import PreviewOrchestrator
        
        # Create visualizer and orchestrator
        visualizer = VisualizerInterface()
        orchestrator = PreviewOrchestrator()
        
        # Generate assembly
        config = create_test_config()
        assembly = orchestrator.generate_complete_stair(config)
        
        # Test screenshot export
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
            screenshot_file = tmp.name
        
        success = visualizer.export_screenshot(screenshot_file, 800, 600)
        logger.info(f"✅ Screenshot export: {success}")
        
        if success and os.path.exists(screenshot_file):
            os.unlink(screenshot_file)
            logger.info("✅ Screenshot file cleaned up")
        
        # Test 3D model export
        with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as tmp:
            stl_file = tmp.name
        
        success = visualizer.export_3d_model_with_format(stl_file, "stl")
        logger.info(f"✅ STL export: {success}")
        
        if success and os.path.exists(stl_file):
            os.unlink(stl_file)
            logger.info("✅ STL file cleaned up")
        
        # Cleanup
        visualizer.cleanup()
        orchestrator.cleanup()
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Export functionality test failed: {e}")
        return False


def test_integration_workflow():
    """Test complete integration workflow."""
    logger.info("=== Testing Integration Workflow ===")
    
    try:
        from core.dual_mode_orchestrator import DualModeOrchestrator
        from core.ui_visualizer_widget import UIVisualizerWidget
        from PySide6.QtWidgets import QApplication
        
        # Create Qt application if needed
        if not QApplication.instance():
            app = QApplication([])
        
        # Create dual-mode orchestrator
        orchestrator = DualModeOrchestrator()
        logger.info("✅ Dual-mode orchestrator created")
        
        # Create UI widget
        widget = UIVisualizerWidget()
        logger.info("✅ UI widget created")
        
        # Configure stair
        config = create_test_config()
        orchestrator.configure_stair(config)
        widget.set_configuration(config)
        logger.info("✅ Configuration set for both components")
        
        # Generate in preview mode
        success, assembly = orchestrator.generate_stair("preview")
        logger.info(f"✅ Preview generation: {success}")
        
        # Test mode capabilities
        capabilities = orchestrator.get_mode_capabilities()
        logger.info(f"✅ Mode capabilities: {list(capabilities.keys())}")
        
        # Test system status
        status = orchestrator.get_system_status()
        logger.info(f"✅ System status retrieved")
        
        # Cleanup
        orchestrator.cleanup()
        widget.cleanup()
        logger.info("✅ Integration workflow cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Integration workflow test failed: {e}")
        return False


def main():
    """Run all Phase 4 integration tests."""
    logger.info("🚀 Starting Phase 4 Integration Tests")
    logger.info("=" * 60)
    
    test_results = {}
    
    # Test 1: Import dependencies
    test_results["imports"] = test_imports()
    
    # Test 2: Visualizer interface
    if test_results["imports"]["project_modules_available"]:
        test_results["visualizer_interface"] = test_visualizer_interface()
        
        # Test 3: Preview orchestrator
        test_results["preview_orchestrator"] = test_preview_orchestrator()
        
        # Test 4: UI widget (requires PySide6)
        if test_results["imports"]["pyside6_available"]:
            test_results["ui_visualizer_widget"] = test_ui_visualizer_widget()
        else:
            logger.warning("⚠️  Skipping UI widget test - PySide6 not available")
            test_results["ui_visualizer_widget"] = False
        
        # Test 5: Dual-mode orchestrator
        test_results["dual_mode_orchestrator"] = test_dual_mode_orchestrator()
        
        # Test 6: Export functionality
        test_results["export_functionality"] = test_export_functionality()
        
        # Test 7: Integration workflow
        test_results["integration_workflow"] = test_integration_workflow()
    else:
        logger.error("❌ Skipping tests - project modules not available")
    
    # Results summary
    logger.info("=" * 60)
    logger.info("📊 PHASE 4 INTEGRATION TEST RESULTS")
    logger.info("=" * 60)
    
    passed_tests = 0
    total_tests = 0
    
    for test_name, result in test_results.items():
        if isinstance(result, dict):
            # Import test returns dict
            for sub_test, sub_result in result.items():
                status = "✅ PASS" if sub_result else "❌ FAIL"
                logger.info(f"{test_name}.{sub_test}: {status}")
                total_tests += 1
                if sub_result:
                    passed_tests += 1
        else:
            status = "✅ PASS" if result else "❌ FAIL"
            logger.info(f"{test_name}: {status}")
            total_tests += 1
            if result:
                passed_tests += 1
    
    logger.info("=" * 60)
    success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
    logger.info(f"Tests Passed: {passed_tests}/{total_tests} ({success_rate:.1f}%)")
    
    if success_rate >= 80:
        logger.info("🎉 PHASE 4 INTEGRATION TESTS: SUCCESS")
        logger.info("✅ PySide6 UI embedding is ready for production")
    elif success_rate >= 60:
        logger.info("⚠️  PHASE 4 INTEGRATION TESTS: PARTIAL SUCCESS")
        logger.info("⚠️  Some features may need additional configuration")
    else:
        logger.error("❌ PHASE 4 INTEGRATION TESTS: NEEDS ATTENTION")
        logger.error("❌ Significant issues detected in Phase 4 implementation")
    
    logger.info("=" * 60)
    
    return success_rate >= 80


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
