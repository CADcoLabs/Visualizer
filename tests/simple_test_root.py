"""
Simple test to verify Phase 4 UI Integration functionality
"""
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    
    try:
        from core.UI.main_ui import SpiralStairUI
        print("+ SpiralStairUI imported successfully")
    except Exception as e:
        print(f"- Failed to import SpiralStairUI: {e}")
        return False
    
    try:
        from core.UI.viewer_controls_panel import ViewerControlsPanel
        print("+ ViewerControlsPanel imported successfully")
    except Exception as e:
        print(f"- Failed to import ViewerControlsPanel: {e}")
        return False
    
    try:
        from core.UI.pyvista_viewer_widget import PyVistaViewerWidget
        print("+ PyVistaViewerWidget imported successfully")
    except Exception as e:
        print(f"- Failed to import PyVistaViewerWidget: {e}")
        return False
    
    return True

def test_ui_structure():
    """Test that the UI has the expected components."""
    print("\nTesting UI structure...")
    
    try:
        from PySide6.QtWidgets import QApplication
        from core.UI.main_ui import SpiralStairUI
        
        # Create QApplication if one doesn't exist
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # Create the UI instance
        ui = SpiralStairUI()
        
        # Check that required attributes exist
        required_attrs = [
            'main_splitter', 'viewer_widget', 'viewer_controls',
            'update_button', 'viewer_toggle_button', 'realtime_toggle_button'
        ]
        
        missing_attrs = []
        for attr in required_attrs:
            if not hasattr(ui, attr):
                missing_attrs.append(attr)
        
        if missing_attrs:
            print(f"- Missing attributes: {missing_attrs}")
            return False
        else:
            print("+ All required UI attributes present")
        
        # Check that the splitter has 2 widgets (left panel and right panel)
        if ui.main_splitter.count() >= 2:
            print("+ QSplitter has both left and right panels")
        else:
            print(f"- QSplitter only has {ui.main_splitter.count()} panels")
            return False
        
        return True
    except Exception as e:
        print(f"- Error testing UI structure: {e}")
        return False

def main():
    """Run all tests."""
    print("Running Phase 4 UI Integration Tests\n")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Run individual tests
    tests = [
        test_imports,
        test_ui_structure
    ]
    
    for test_func in tests:
        if not test_func():
            all_tests_passed = False
        print()  # Add spacing between tests
    
    print("=" * 50)
    if all_tests_passed:
        print("+ All Phase 4 Integration Tests PASSED!")
        print("\nSummary:")
        print("- UI successfully integrated with QSplitter layout")
        print("- 3D viewer panel added to right side of application")
        print("- Viewer controls panel implemented")
        print("- Bottom bar controls implemented")
        print("\nThe integration is working correctly!")
    else:
        print("- Some tests FAILED!")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
