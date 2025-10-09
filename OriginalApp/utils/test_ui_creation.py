#!/usr/bin/env python3
"""
Test UI component creation in headless mode
"""

import os
import sys

# Set mock mode and headless mode
os.environ['AUTOCAD_MOCK_MODE'] = 'true'
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

def test_ui_component_creation():
    """Test UI component creation without display"""
    try:
        # Test PySide6 import
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import QCoreApplication

        # Create minimal app
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)

        print("Testing UI component creation...")

        # Test individual components
        from core.UI.utils.ui_helpers import CenteredComboBox
        combo = CenteredComboBox()
        print("PASS: CenteredComboBox created")

        from core.UI.basic_parameters_tab import BasicParametersTab
        basic_tab = BasicParametersTab()
        print("PASS: BasicParametersTab created")

        from core.UI.generate_tab import GenerateTab
        generate_tab = GenerateTab()
        print("PASS: GenerateTab created")

        # Test main UI
        from core.UI.main_ui import SpiralStairUI
        ui = SpiralStairUI()
        print("PASS: SpiralStairUI created")

        # Verify attributes exist
        if hasattr(ui, 'center_pole_combo'):
            print("PASS: center_pole_combo attribute exists")
        else:
            print("FAIL: center_pole_combo attribute missing")

        if hasattr(ui, 'generate_progress_bar'):
            print("PASS: generate_progress_bar attribute exists")
        else:
            print("FAIL: generate_progress_bar attribute missing")

        if hasattr(ui, 'build_details_text'):
            print("PASS: build_details_text attribute exists")
        else:
            print("FAIL: build_details_text attribute missing")

        app.quit()
        return True

    except Exception as e:
        print(f"FAIL: UI creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== Testing UI Component Creation ===")

    success = test_ui_component_creation()

    if success:
        print("\nSUCCESS: UI components created successfully")
        sys.exit(0)
    else:
        print("\nFAILURE: UI component creation failed")
        sys.exit(1)