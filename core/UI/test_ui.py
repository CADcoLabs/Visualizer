#!/usr/bin/env python3
"""
Test script to verify the PySide6 UI loads without display issues.
This creates the UI object and verifies all components are created properly.
"""
import sys
import os

# Add the core/UI directory to the path so we can import the UI
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core', 'UI'))

def test_ui_creation():
    """Test that the UI can be created without errors"""
    try:
        # Set to offscreen for testing
        os.environ['QT_QPA_PLATFORM'] = 'offscreen'
        
        from PySide6.QtWidgets import QApplication
        from main_ui import SpiralStairUI
        
        app = QApplication(sys.argv)
        
        print("Creating SpiralStairUI instance...")
        window = SpiralStairUI()
        
        # Verify the window was created
        print(f"✓ Window title: {window.windowTitle()}")
        print(f"✓ Window size: {window.size().width()}x{window.size().height()}")
        print(f"✓ Number of tabs: {window.tabs.count()}")
        
        # Verify tabs were created
        tab_names = []
        for i in range(window.tabs.count()):
            tab_names.append(window.tabs.tabText(i).strip())
        
        print(f"✓ Tab names: {tab_names}")
        
        # Test specific UI elements exist
        print("✓ Basic Parameters tab elements:")
        print(f"  - Center pole input: {window.center_pole_edit.text()}")
        print(f"  - Height input: {window.height_edit.text()}")
        print(f"  - Outside diameter: {window.outside_diameter_edit.text()}")
        
        print("✓ Generate tab elements:")
        print(f"  - Progress bar maximum: {window.generate_progress_bar.maximum()}")
        print(f"  - Current progress: {window.generate_progress_bar.value()}%")
        
        print("\n🎉 UI creation test PASSED!")
        print("All components created successfully.")
        
        app.quit()
        return True
        
    except Exception as e:
        print(f"❌ UI creation test FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing PySide6 UI creation...")
    print("=" * 50)
    success = test_ui_creation()
    sys.exit(0 if success else 1)