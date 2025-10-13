#!/usr/bin/env python
"""
Integration test to verify that the refactored UI components work together.
"""
import sys
from unittest.mock import Mock, MagicMock


def test_manager_functionality():
    print("Testing manager functionality...")
    
    # Create mock parent window
    mock_parent = Mock()
    mock_parent.viewer_widget = Mock()
    mock_parent.viewer_orchestrator = Mock()
    mock_parent.visualizer_interface = Mock()
    mock_parent.preferences_manager = Mock()
    mock_parent.viewer_controls = Mock()
    mock_parent.status_label = Mock()
    mock_parent.viewer_toggle_button = Mock()
    mock_parent.realtime_toggle_button = Mock()
    mock_parent.update_button = Mock()
    mock_parent.main_splitter = Mock()
    mock_parent.advanced_tab = Mock()
    mock_parent.basic_tab = Mock()
    mock_parent.pickets_tab = Mock()
    mock_parent.handrail_tab = Mock()
    mock_parent.generate_tab = Mock()
    
    # Mock the viewer_widget's attributes
    mock_parent.viewer_widget.wireframe_mode = True
    
    # Test ViewerManager
    try:
        from core.UI.managers.viewer_manager import ViewerManager
        viewer_manager = ViewerManager(mock_parent, mock_parent.viewer_orchestrator, mock_parent.visualizer_interface, mock_parent.preferences_manager)
        print("[OK] ViewerManager instantiated successfully")
        
        # Test a few methods
        viewer_manager.ensure_viewer_initialized()  # Should not raise
        viewer_manager.load_viewer_options()  # Should not raise
        print("[OK] ViewerManager methods work correctly")
    except Exception as e:
        print(f"[ERROR] ViewerManager functionality failed: {e}")
        return False
    
    # Test ExportManager
    try:
        from core.UI.managers.export_manager import ExportManager
        export_manager = ExportManager(mock_parent, viewer_manager, Mock())
        print("[OK] ExportManager instantiated successfully")
        
        # Check that it has the expected methods
        assert hasattr(export_manager, 'export_screenshot')
        assert hasattr(export_manager, 'export_3d_model')
        assert hasattr(export_manager, 'export_csv')
        print("[OK] ExportManager has expected methods")
    except Exception as e:
        print(f"[ERROR] ExportManager functionality failed: {e}")
        return False
    
    # Test PreferencesUIManager
    try:
        from core.UI.managers.preferences_ui_manager import PreferencesUIManager
        preferences_ui_manager = PreferencesUIManager(mock_parent, mock_parent.preferences_manager)
        print("[OK] PreferencesUIManager instantiated successfully")
        
        # Check that it has the expected methods
        assert hasattr(preferences_ui_manager, 'load_all_preferences')
        assert hasattr(preferences_ui_manager, 'save_all_preferences')
        assert hasattr(preferences_ui_manager, 'show_preferences_dialog')
        print("[OK] PreferencesUIManager has expected methods")
    except Exception as e:
        print(f"[ERROR] PreferencesUIManager functionality failed: {e}")
        return False
    
    # Test ConfigBuilder
    try:
        from core.UI.managers.config_builder import ConfigBuilder
        config_builder = ConfigBuilder(mock_parent)
        print("[OK] ConfigBuilder instantiated successfully")
        
        # Check that it has the expected methods
        assert hasattr(config_builder, 'get_full_configuration')
        assert hasattr(config_builder, 'apply_imported_configuration')
        print("[OK] ConfigBuilder has expected methods")
    except Exception as e:
        print(f"[ERROR] ConfigBuilder functionality failed: {e}")
        return False
    
    print("All manager functionality tests passed!")
    return True


def test_main_ui_integration():
    print("\nTesting main UI integration...")
    
    try:
        # Mock the necessary dependencies that the UI needs
        import sys
        from unittest.mock import patch
        
        # Patch the problematic imports
        with patch.dict('sys.modules', {
            'PySide6.QtWidgets': MagicMock(),
            'PySide6.QtCore': MagicMock(), 
            'PySide6.QtGui': MagicMock(),
            'core.user_preferences_manager': MagicMock(),
            'core.preview_orchestrator': MagicMock(),
            'core.visualizer_interface': MagicMock(),
            'core.orchestrator': MagicMock(),
            '.basic_parameters_tab': MagicMock(),
            '.pickets_tab': MagicMock(),
            '.generate_tab': MagicMock(),
            '.advanced_settings_tab': MagicMock(),
            '.theme_manager': MagicMock(),
            '.csv_export_dialog': MagicMock(),
            '.csv_import_dialog': MagicMock(),
            '.preferences_dialog': MagicMock(),
            '.status_bar_manager': MagicMock(),
            '.pyvista_viewer_widget': MagicMock(),
            '.viewer_controls_panel': MagicMock(),
            '.handrail_tab': MagicMock(),
            '.managers.viewer_manager': MagicMock(),
            '.managers.export_manager': MagicMock(),
            '.managers.preferences_ui_manager': MagicMock(),
            '.managers.config_builder': MagicMock(),
        }):
            # Try to create an instance of the main UI (without actually initializing it fully)
            from core.UI.main_ui import SpiralStairUI
            print("[OK] SpiralStairUI can be imported even with mocked dependencies")
    except Exception as e:
        print(f"[ERROR] Main UI integration test failed: {e}")
        return False
    
    print("Main UI integration test passed!")
    return True


if __name__ == "__main__":
    print("Running comprehensive refactoring tests...\n")
    
    success1 = test_manager_functionality()
    success2 = test_main_ui_integration()
    
    if success1 and success2:
        print("\n" + "="*50)
        print("REFATORING VERIFICATION: PASSED")
        print("All functionality tests passed successfully!")
        print("="*50)
    else:
        print("\n" + "="*50)
        print("REFATORING VERIFICATION: FAILED")
        print("Some tests failed.")
        print("="*50)
        sys.exit(1)