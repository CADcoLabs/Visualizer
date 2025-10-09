"""
Simple launcher for VISUALIZER UI - bypasses dual-mode complexity.
Just launches the basic UI for input validation and IBC compliance.
"""

import sys
import os
from pathlib import Path

# Add project root to path (parent of scripts directory)
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Set mock mode environment variable
os.environ['AUTOCAD_MOCK_MODE'] = 'true'

def main():
    """Launch the UI directly."""
    try:
        from PySide6.QtWidgets import QApplication
        from core.UI.main_ui import SpiralStairUI

        # Create Qt application
        app = QApplication(sys.argv)
        app.setApplicationName("Spiral Stair VISUALIZER")
        app.setApplicationVersion("1.0")

        # Create and show main window
        print("Launching VISUALIZER UI...")
        window = SpiralStairUI()
        window.show()

        # Run the application
        return app.exec()

    except Exception as e:
        print(f"ERROR: Failed to launch UI: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
