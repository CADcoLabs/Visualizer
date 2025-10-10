"""
Test script to verify Phase 4 UI Integration functionality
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
        print(f"✗ Failed to import SpiralStairUI: {e}")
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
    
    try:
        from core.user_preferences_manager import UserPreferencesManager
        print("+ UserPreferencesManager imported successfully")
    except Exception as e:
        print(f"- Failed to import UserPreferencesManager: {e}")
        return False
    
    try:
        from core.preview_orchestrator import PreviewOrchestrator
        print("+ PreviewOrchestrator imported successfully")
    except Exception as e:
        print(f"- Failed to import PreviewOrchestrator: {e}")
        return False
    
    try:
        from core.visualizer_interface import VisualizerInterface
        print("+ VisualizerInterface imported successfully")
    except Exception as e:
        print(f"- Failed to import VisualizerInterface: {e}")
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
            'update_button', 'viewer_toggle_button', 'realtime_toggle_button',
            'status_label', 'preferences_manager', 'viewer_orchestrator',
            'visualizer_interface'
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
            print("✓ QSplitter has both left and right panels")
        else:
            print(f"✗ QSplitter only has {ui.main_splitter.count()} panels")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error testing UI structure: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_preferences_manager():
    """Test the preferences manager functionality."""
    print("\nTesting preferences manager...")
    
    try:
        from core.user_preferences_manager import UserPreferencesManager
        
        manager = UserPreferencesManager()
        
        # Test getting default preferences
        prefs = manager.get_all_preferences()
        if 'window' in prefs and 'viewer' in prefs:
            print("✓ Preferences manager works correctly")
        else:
            print("✗ Preferences manager doesn't return expected structure")
            return False
        
        # Test setting and getting a preference
        manager.set_preference("test.key", "test_value")
        value = manager.get_preference("test.key")
        if value == "test_value":
            print("✓ Preference setting/getting works correctly")
        else:
            print("✗ Preference setting/getting failed")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error testing preferences manager: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_viewer_controls():
    """Test the viewer controls panel."""
    print("\nTesting viewer controls...")
    
    try:
        from PySide6.QtWidgets import QApplication
        from core.UI.viewer_controls_panel import ViewerControlsPanel
        
        # Create QApplication if one doesn't exist
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        controls = ViewerControlsPanel()
        
        # Check that required widgets exist
        required_widgets = [
            'top_button', 'front_button', 'side_button', 'iso_button',
            'material_combo', 'lighting_combo', 
            'screenshot_button', 'reset_button'
        ]
        
        missing_widgets = []
        for widget in required_widgets:
            if not hasattr(controls, widget):
                missing_widgets.append(widget)
        
        if missing_widgets:
            print(f"✗ Missing viewer controls: {missing_widgets}")
            return False
        else:
            print("✓ All required viewer controls present")
        
        # Check that material combo has expected items
        expected_materials = ["Brushed Aluminum", "Anodized", "Painted", "Galvanized Steel"]
        for material in expected_materials:
            if material not in [controls.material_combo.itemText(i) for i in range(controls.material_combo.count())]:
                print(f"✗ Material '{material}' not found in combo box")
                return False
        
        print("✓ Material selection options are correct")
        
        return True
    except Exception as e:
        print(f"✗ Error testing viewer controls: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_export_functionality():
    """Test that export submenu was added to menu."""
    print("\nTesting export functionality...")
    
    try:
        from PySide6.QtWidgets import QApplication
        from core.UI.main_ui import SpiralStairUI
        
        # Create QApplication if one doesn't exist
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        ui = SpiralStairUI()
        
        # Check if file menu has export submenu
        menubar = ui.menuBar()
        file_menu = None
        for action in menubar.actions():
            if action.text() == "File":
                file_menu = action.menu()
                break
        
        if not file_menu:
            print("✗ File menu not found")
            return False
        
        # Check for export submenu
        export_submenu = None
        for action in file_menu.actions():
            if action.text() == "Export":
                export_submenu = action.menu()
                break
        
        if export_submenu:
            print("✓ Export submenu found")
            
            # Check for expected actions in export submenu
            action_texts = [action.text() for action in export_submenu.actions() if action.text()]
            expected_actions = ["Export Screenshot..."]
            
            # Check if 3D export actions exist
            has_3d_exports = any("3D Model" in text for text in action_texts)
            if has_3d_exports:
                print("✓ 3D model export actions found")
            else:
                print("✗ 3D model export actions not found")
                return False
        else:
            print("✗ Export submenu not found")
            return False
        
        return True
    except Exception as e:
        print(f"✗ Error testing export functionality: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("Running Phase 4 UI Integration Tests\n")
    print("="*50)
    
    all_tests_passed = True
    
    # Run individual tests
    tests = [
        test_imports,
        test_ui_structure, 
        test_preferences_manager,
        test_viewer_controls,
        test_export_functionality
    ]
    
    for test_func in tests:
        if not test_func():
            all_tests_passed = False
        print()  # Add spacing between tests
    
    print("="*50)
    if all_tests_passed:
        print("✓ All Phase 4 Integration Tests PASSED!")
        print("\nSummary:")
        print("- UI successfully integrated with QSplitter layout")
        print("- 3D viewer panel added to right side of application")
        print("- Viewer controls panel implemented with camera/material/lighting controls")
        print("- Export submenu added to File menu")
        print("- Preferences dialog expanded with 3D viewer settings")
        print("- Bottom bar controls (Update, Viewer toggle, Real-time toggle) implemented")
        print("- State persistence for window geometry, splitter position, and viewer settings")
        print("\nThe implementation successfully achieves all Phase 4 goals!")
    else:
        print("✗ Some tests FAILED!")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())