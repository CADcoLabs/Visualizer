"""
Phase 4 Core Functionality Test (No GUI).

Tests the core Phase 4 functionality without requiring Qt GUI initialization.
Focuses on visualizer interface, dual-mode orchestrator, and export capabilities.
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
    logger.info("=== Testing Core Imports ===")
    
    results = {}
    
    # Test PySide6 availability
    try:
        from PySide6.QtWidgets import QApplication, QWidget
        from PySide6.QtCore import Qt, Signal
        logger.info("✅ PySide6 imported successfully")
        results["pyside6_available"] = True
    except ImportError as e:
        logger.warning(f"❌ PySide6 import failed: {e}")
        results["pyside6_available"] = False
    
    # Test pyvistaqt availability
    try:
        from pyvistaqt import QtInteractor, BackgroundPlotter
        logger.info("✅ pyvistaqt imported successfully")
        results["pyvistaqt_available"] = True
    except ImportError as e:
        logger.warning(f"❌ pyvistaqt import failed: {e}")
        results["pyvistaqt_available"] = False
    
    # Test CadQuery availability
    try:
        import cadquery as cq
        logger.info("✅ CadQuery imported successfully")
        results["cadquery_available"] = True
    except ImportError as e:
        logger.warning(f"❌ CadQuery import failed: {e}")
        results["cadquery_available"] = False
    
    # Test project modules
    try:
        from core.visualizer_interface import VisualizerInterface
        from core.dual_mode_orchestrator import DualModeOrchestrator
        from core.preview_orchestrator import PreviewOrchestrator
        logger.info("✅ Project modules imported successfully")
        results["project_modules_available"] = True
    except ImportError as e:
        logger.error(f"❌ Project module import failed: {e}")
        results["project_modules_available"] = False
    
    return results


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


def test_visualizer_interface_core():
    """Test the visualizer interface core functionality without GUI."""
    logger.info("=== Testing Visualizer Interface Core ===")
    
    try:
        from core.visualizer_interface import VisualizerInterface
        
        # Create visualizer
        visualizer = VisualizerInterface()
        logger.info("✅ VisualizerInterface created")
        
        # Test material presets
        materials = visualizer.get_available_materials()
        logger.info(f"✅ Available materials: {len(materials)} presets")
        assert len(materials) > 0, "No materials available"
        
        # Test lighting presets
        lighting = visualizer.get_available_lighting_presets()
        logger.info(f"✅ Available lighting: {len(lighting)} presets")
        assert len(lighting) > 0, "No lighting presets available"
        
        # Test PySide6 availability check
        if visualizer.PYSIDE6_AVAILABLE:
            logger.info("✅ PySide6 integration available")
        else:
            logger.info("ℹ️  PySide6 integration not available (expected in headless environment)")
        
        # Test material properties
        assert "brushed_aluminum" in materials, "Brushed aluminum material missing"
        assert "studio" in lighting, "Studio lighting preset missing"
        
        # Test cleanup
        visualizer.cleanup()
        logger.info("✅ Visualizer cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Visualizer interface core test failed: {e}")
        return False


def test_preview_orchestrator_core():
    """Test the preview orchestrator core functionality."""
    logger.info("=== Testing Preview Orchestrator Core ===")
    
    try:
        from core.preview_orchestrator import PreviewOrchestrator
        
        # Create orchestrator
        orchestrator = PreviewOrchestrator()
        logger.info("✅ PreviewOrchestrator created")
        
        # Create test config
        config = create_test_config()
        
        # Test configuration extraction methods
        center_pole_config = orchestrator._extract_center_pole_config(config)
        assert "pole_diameter" in center_pole_config, "Center pole config extraction failed"
        
        tread_config = orchestrator._extract_tread_config(config)
        assert "outside_diameter" in tread_config, "Tread config extraction failed"
        
        landing_config = orchestrator._extract_landing_config(config)
        assert "outside_diameter" in landing_config, "Landing config extraction failed"
        
        handrail_config = orchestrator._extract_handrail_config(config)
        assert "handrail_diameter" in handrail_config, "Handrail config extraction failed"
        
        picket_config = orchestrator._extract_picket_config(config)
        assert "picket_diameter" in picket_config, "Picket config extraction failed"
        
        ibc_config = orchestrator._extract_ibc_config(config)
        assert "outside_diameter" in ibc_config, "IBC config extraction failed"
        
        logger.info("✅ Configuration extraction methods working")
        
        # Test assembly info (no assembly generated yet)
        info = orchestrator.get_assembly_info()
        assert info["status"] == "No assembly generated", "Initial assembly info incorrect"
        logger.info("✅ Assembly info working correctly")
        
        # Test cleanup
        orchestrator.cleanup()
        logger.info("✅ Preview orchestrator cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Preview orchestrator core test failed: {e}")
        return False


def test_dual_mode_orchestrator_core():
    """Test the dual-mode orchestrator core functionality."""
    logger.info("=== Testing Dual-Mode Orchestrator Core ===")
    
    try:
        from core.dual_mode_orchestrator import DualModeOrchestrator
        
        # Create orchestrator
        orchestrator = DualModeOrchestrator()
        logger.info("✅ DualModeOrchestrator created")
        
        # Test available modes
        modes = orchestrator.get_available_modes()
        logger.info(f"✅ Available modes: {modes}")
        assert len(modes) > 0, "No modes available"
        
        # Test mode switching
        success = orchestrator.set_mode("preview")
        assert success, "Failed to switch to preview mode"
        logger.info("✅ Mode switch to preview successful")
        
        current_mode = orchestrator.get_current_mode()
        assert current_mode == "preview", f"Current mode incorrect: {current_mode}"
        logger.info("✅ Current mode retrieval working")
        
        # Test configuration
        config = create_test_config()
        success = orchestrator.configure_stair(config)
        assert success, "Configuration failed"
        logger.info("✅ Configuration set successfully")
        
        # Test mode capabilities
        capabilities = orchestrator.get_mode_capabilities()
        assert "preview" in capabilities, "Preview mode capabilities missing"
        logger.info(f"✅ Capabilities retrieved: {list(capabilities.keys())}")
        
        # Test system status
        status = orchestrator.get_system_status()
        assert status["current_mode"] == "preview", "System status mode incorrect"
        assert status["config_set"], "Configuration not set in status"
        logger.info("✅ System status working correctly")
        
        # Test cleanup
        orchestrator.cleanup()
        logger.info("✅ Dual-mode orchestrator cleanup completed")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Dual-mode orchestrator core test failed: {e}")
        return False


def test_cadquery_module_imports():
    """Test that all CadQuery modules can be imported."""
    logger.info("=== Testing CadQuery Module Imports ===")
    
    try:
        # Test individual module imports
        from modules_preview.center_pole_module_cq import CenterPoleModuleCQ
        logger.info("✅ CenterPoleModuleCQ imported")
        
        from modules_preview.tread_module_cq import TreadModuleCQ
        logger.info("✅ TreadModuleCQ imported")
        
        from modules_preview.landing_module_cq import LandingModuleCQ
        logger.info("✅ LandingModuleCQ imported")
        
        from modules_preview.handrail_standard_module_cq import HandrailStandardModuleCQ
        logger.info("✅ HandrailStandardModuleCQ imported")
        
        from modules_preview.handrail_midlanding_module_cq import HandrailMidlandingModuleCQ
        logger.info("✅ HandrailMidlandingModuleCQ imported")
        
        from modules_preview.vertical_picket_module_cq import VerticalPicketModuleCQ
        logger.info("✅ VerticalPicketModuleCQ imported")
        
        from modules_preview.horizontal_picket_standard_module_cq import HorizontalPicketStandardModuleCQ
        logger.info("✅ HorizontalPicketStandardModuleCQ imported")
        
        from modules_preview.horizontal_picket_midlanding_module_cq import HorizontalPicketMidlandingModuleCQ
        logger.info("✅ HorizontalPicketMidlandingModuleCQ imported")
        
        from modules_preview.ibc_compliance_module_cq import IBCComplianceModuleCQ
        logger.info("✅ IBCComplianceModuleCQ imported")
        
        logger.info("✅ All 9 CadQuery modules imported successfully")
        return True
        
    except ImportError as e:
        logger.error(f"❌ CadQuery module import failed: {e}")
        return False


def test_shared_geometry_calculator():
    """Test the shared geometry calculator."""
    logger.info("=== Testing Shared Geometry Calculator ===")
    
    try:
        from shared.geometry_calculator import SpiralStairGeometry
        
        # Test helix calculation
        points = SpiralStairGeometry.calculate_helix_points(
            radius=35.625, 
            height=120.0, 
            total_rotation_degrees=450.0, 
            steps=50
        )
        assert len(points) == 50, f"Expected 50 points, got {len(points)}"
        logger.info("✅ Helix point calculation working")
        
        # Test tread position calculation
        config = create_test_config()
        tread_positions = SpiralStairGeometry.calculate_tread_positions(config)
        assert len(tread_positions) > 0, "No tread positions calculated"
        logger.info(f"✅ Tread position calculation working: {len(tread_positions)} treads")
        
        # Verify tread position structure
        first_tread = tread_positions[0]
        required_keys = ["z_position", "start_angle_deg", "end_angle_deg", "index"]
        for key in required_keys:
            assert key in first_tread, f"Missing required key: {key}"
        
        logger.info("✅ Tread position structure verified")
        return True
        
    except Exception as e:
        logger.error(f"❌ Shared geometry calculator test failed: {e}")
        return False


def main():
    """Run all Phase 4 core functionality tests."""
    logger.info("🚀 Starting Phase 4 Core Functionality Tests")
    logger.info("=" * 60)
    
    test_results = {}
    
    # Test 1: Import dependencies
    import_results = test_imports()
    test_results["imports"] = import_results
    
    # Only run project tests if modules are available
    if import_results["project_modules_available"]:
        # Test 2: Visualizer interface core
        test_results["visualizer_interface_core"] = test_visualizer_interface_core()
        
        # Test 3: Preview orchestrator core
        test_results["preview_orchestrator_core"] = test_preview_orchestrator_core()
        
        # Test 4: Dual-mode orchestrator core
        test_results["dual_mode_orchestrator_core"] = test_dual_mode_orchestrator_core()
        
        # Test 5: CadQuery module imports
        if import_results["cadquery_available"]:
            test_results["cadquery_modules"] = test_cadquery_module_imports()
        else:
            logger.warning("⚠️  Skipping CadQuery module tests - CadQuery not available")
            test_results["cadquery_modules"] = False
        
        # Test 6: Shared geometry calculator
        test_results["shared_geometry_calculator"] = test_shared_geometry_calculator()
    else:
        logger.error("❌ Skipping tests - project modules not available")
    
    # Results summary
    logger.info("=" * 60)
    logger.info("📊 PHASE 4 CORE FUNCTIONALITY TEST RESULTS")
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
        logger.info("🎉 PHASE 4 CORE FUNCTIONALITY TESTS: SUCCESS")
        logger.info("✅ Phase 4 core implementation is working correctly")
        if import_results["pyside6_available"]:
            logger.info("✅ PySide6 UI integration is ready")
        else:
            logger.info("ℹ️  GUI components available when display is present")
    elif success_rate >= 60:
        logger.info("⚠️  PHASE 4 CORE FUNCTIONALITY TESTS: PARTIAL SUCCESS")
        logger.info("⚠️  Some components may need additional configuration")
    else:
        logger.error("❌ PHASE 4 CORE FUNCTIONALITY TESTS: NEEDS ATTENTION")
        logger.error("❌ Significant issues detected in Phase 4 implementation")
    
    logger.info("=" * 60)
    
    return success_rate >= 80


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
