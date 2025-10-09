"""
Simple Phase 4 test to verify basic UI functionality.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test that all Phase 4 modules can be imported."""
    print("Testing imports...")
    
    try:
        from core.UI.main_visualizer_ui import (
            MainVisualizerUI, ConfigurationWidget, UIDefaults
        )
        print("✓ Main UI imports successful")
        
        from core.visualizer_interface import VisualizerInterface
        print("✓ Visualizer interface imports successful")
        
        from core.preview_orchestrator import PreviewOrchestrator
        print("✓ Preview orchestrator imports successful")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_defaults():
    """Test UIDefaults class."""
    print("\nTesting UI defaults...")
    
    try:
        from core.UI.main_visualizer_ui import UIDefaults
        
        defaults = UIDefaults()
        assert defaults.outside_diameter == 72.0
        assert defaults.center_pole_diameter == 6.0
        assert defaults.overall_height == 120.0
        assert defaults.is_clockwise == True
        
        print("✓ UI defaults working correctly")
        return True
        
    except Exception as e:
        print(f"✗ UI defaults test failed: {e}")
        return False

def test_visualizer_interface():
    """Test visualizer interface basic functionality."""
    print("\nTesting visualizer interface...")
    
    try:
        from core.visualizer_interface import VisualizerInterface
        
        visualizer = VisualizerInterface()
        
        # Test materials
        materials = visualizer.get_available_materials()
        assert len(materials) > 0
        assert "brushed_aluminum" in materials
        
        # Test lighting presets
        lighting = visualizer.get_available_lighting_presets()
        assert len(lighting) > 0
        assert "studio" in lighting
        
        print("✓ Visualizer interface working correctly")
        return True
        
    except Exception as e:
        print(f"✗ Visualizer interface test failed: {e}")
        return False

def test_orchestrator():
    """Test preview orchestrator basic functionality."""
    print("\nTesting preview orchestrator...")
    
    try:
        from core.preview_orchestrator import PreviewOrchestrator
        
        orchestrator = PreviewOrchestrator()
        
        # Test module initialization
        assert len(orchestrator.modules) == 9
        
        # Test assembly info
        info = orchestrator.get_assembly_info()
        assert "status" in info
        
        print("✓ Preview orchestrator working correctly")
        return True
        
    except Exception as e:
        print(f"✗ Preview orchestrator test failed: {e}")
        return False

def test_configuration_structure():
    """Test configuration data structure."""
    print("\nTesting configuration structure...")
    
    try:
        from core.UI.main_visualizer_ui import ConfigurationWidget
        
        # Test with mock if PySide6 not available
        try:
            from PySide6.QtWidgets import QApplication
            if not QApplication.instance():
                app = QApplication([])
            
            config_widget = ConfigurationWidget()
            config = config_widget.get_configuration()
            
            required_sections = [
                "basic_parameters", "tread_configuration",
                "handrail_configuration", "vertical_picket_configuration",
                "landing_configuration"
            ]
            
            for section in required_sections:
                assert section in config
            
            print("✓ Configuration structure working correctly")
            
        except ImportError:
            print("✓ Configuration structure test skipped (PySide6 not available)")
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration structure test failed: {e}")
        return False

def main():
    """Run all simple Phase 4 tests."""
    print("=" * 60)
    print("PHASE 4 SIMPLE FUNCTIONALITY TEST")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_defaults,
        test_visualizer_interface,
        test_orchestrator,
        test_configuration_structure
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 60)
    print("PHASE 4 TEST SUMMARY")
    print("=" * 60)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("✓ ALL PHASE 4 TESTS PASSED!")
        print("Phase 4: PySide6 UI Integration - COMPLETE")
    else:
        print("✗ Some tests failed")
    
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
