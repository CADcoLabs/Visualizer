#!/usr/bin/env python
"""
Cross-platform launcher for the PySide6 UI wireframe
Follows project rule: NO Python files in root directory
"""
import sys
import os

def main():
    print("* New_UI - PySide6 Wireframe Launcher")
    print("=" * 50)
    
    # Add the project root to Python path (go up 3 levels: launchers -> UI -> core -> root)
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    
    try:
        print("Loading PySide6 UI wireframe...")
        print(f"Project root: {project_root}")
        
        # Import and run the main UI
        from core.UI.main_ui import main as ui_main
        ui_main()
        
    except ImportError as e:
        print(f"* Import error: {e}")
        print("Make sure PySide6 is installed: pip install PySide6")
        print("Or try: python -m pip install PySide6")
    except Exception as e:
        print(f"* Error launching UI: {e}")
        print("Make sure you're running this from the project root directory")

if __name__ == "__main__":
    main()