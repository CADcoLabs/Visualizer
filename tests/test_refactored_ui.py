#!/usr/bin/env python
"""
Test script to verify that the refactored UI can be imported without errors.
"""

def test_imports():
    print("Testing imports...")
    
    try:
        from core.UI.managers.viewer_manager import ViewerManager
        print("[OK] ViewerManager imported successfully")
    except Exception as e:
        print(f"[ERROR] ViewerManager import failed: {e}")
        return False
    
    try:
        from core.UI.managers.export_manager import ExportManager
        print("[OK] ExportManager imported successfully")
    except Exception as e:
        print(f"[ERROR] ExportManager import failed: {e}")
        return False
    
    try:
        from core.UI.managers.preferences_ui_manager import PreferencesUIManager
        print("[OK] PreferencesUIManager imported successfully")
    except Exception as e:
        print(f"[ERROR] PreferencesUIManager import failed: {e}")
        return False
    
    try:
        from core.UI.managers.config_builder import ConfigBuilder
        print("[OK] ConfigBuilder imported successfully")
    except Exception as e:
        print(f"[ERROR] ConfigBuilder import failed: {e}")
        return False
    
    try:
        from core.UI.main_ui import SpiralStairUI
        print("[OK] SpiralStairUI imported successfully")
    except Exception as e:
        print(f"[ERROR] SpiralStairUI import failed: {e}")
        return False

    print("All imports successful!")
    return True


if __name__ == "__main__":
    success = test_imports()
    
    if success:
        print("\nRefactoring verification: PASSED")
        print("All modules imported successfully without errors.")
    else:
        print("\nRefactoring verification: FAILED")
        print("Some modules failed to import.")
        exit(1)