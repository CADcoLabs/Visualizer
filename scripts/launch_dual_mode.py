#!/usr/bin/env python3
"""
Dual-Mode Spiral Stair Application Launcher

Provides unified interface for launching both AutoCAD Production and Preview modes.
Supports standalone operation and integration with New_UI system.
"""

import sys
import os
import argparse
from pathlib import Path
from typing import Optional, Dict, Any
import json

# Qt imports for ModeSelectionDialog
try:
    from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
    from PySide6.QtCore import Qt
    QT_AVAILABLE = True
except ImportError:
    QT_AVAILABLE = False

# Add project root to path (parent of scripts directory)
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.dual_mode_orchestrator import DualModeOrchestrator, OperationMode
from core.logging_config import get_logger
from core.config_manager import ConfigManager


class DualModeLauncher:
    """Unified launcher for dual-mode spiral stair application."""
    
    def __init__(self):
        """Initialize the dual-mode launcher."""
        self.logger = get_logger("DualModeLauncher")
        self.config_manager = ConfigManager()
        self.orchestrator = None
        
    def check_dependencies(self, mode: OperationMode) -> bool:
        """
        Check if required dependencies are available for the specified mode.
        
        Args:
            mode: Operation mode to check dependencies for
            
        Returns:
            True if dependencies are available, False otherwise
        """
        if mode == OperationMode.PRODUCTION:
            # Check for AutoCAD availability
            try:
                import win32com.client
                autocad = win32com.client.Dispatch("AutoCAD.Application")
                return True
            except Exception as e:
                self.logger.error(f"AutoCAD not available: {e}")
                return False
                
        elif mode == OperationMode.PREVIEW:
            # Check for preview mode dependencies
            try:
                import cadquery as cq
                import pyvista as pv
                from pyvistaqt import BackgroundPlotter
                from PySide6.QtWidgets import QApplication
                return True
            except ImportError as e:
                self.logger.error(f"Preview mode dependencies missing: {e}")
                return False
                
        return False
    
    def get_available_modes(self) -> list[OperationMode]:
        """
        Get list of available operation modes based on dependencies.
        
        Returns:
            List of available operation modes
        """
        available_modes = []
        
        if self.check_dependencies(OperationMode.PREVIEW):
            available_modes.append(OperationMode.PREVIEW)
            
        if self.check_dependencies(OperationMode.PRODUCTION):
            available_modes.append(OperationMode.PRODUCTION)
            
        if len(available_modes) == 2:
            available_modes.append(OperationMode.DUAL)
            
        return available_modes
    
    def launch_mode(self, mode: OperationMode, config_file: Optional[str] = None) -> int:
        """
        Launch the application in the specified mode.
        
        Args:
            mode: Operation mode to launch
            config_file: Optional configuration file to load
            
        Returns:
            Exit code (0 for success, non-zero for error)
        """
        try:
            self.logger.info(f"Launching spiral stair application in {mode.value} mode")
            
            # Load configuration
            config = self.load_configuration(config_file)

            # Initialize orchestrator (convert enum to string)
            self.orchestrator = DualModeOrchestrator(mode=mode.value)
            
            # Launch appropriate UI
            if mode == OperationMode.PREVIEW:
                return self.launch_preview_ui(config)
            elif mode == OperationMode.PRODUCTION:
                return self.launch_production_ui(config)
            elif mode == OperationMode.DUAL:
                return self.launch_dual_ui(config)
            else:
                self.logger.error(f"Unknown mode: {mode}")
                return 1
                
        except Exception as e:
            self.logger.error(f"Failed to launch {mode.value} mode: {e}")
            return 1
    
    def launch_preview_ui(self, config: Dict[str, Any]) -> int:
        """
        Launch the preview mode UI.

        Args:
            config: Configuration dictionary

        Returns:
            Exit code
        """
        try:
            from PySide6.QtWidgets import QApplication
            from core.UI.main_ui import SpiralStairUI

            # Create Qt application
            app = QApplication(sys.argv)
            app.setApplicationName("Spiral Stair Visualizer - Preview Mode")
            app.setApplicationVersion("1.0")

            # Create and show main window (using simplified UI from OriginalApp)
            window = SpiralStairUI()
            window.show()

            # Note: Configuration loading handled by UI tabs directly
            # No 3D visualization - focus on input validation and IBC compliance only

            # Run the application
            return app.exec()

        except Exception as e:
            self.logger.error(f"Failed to launch preview UI: {e}")
            return 1
    
    def launch_production_ui(self, config: Dict[str, Any]) -> int:
        """
        Launch the production mode UI (New_UI).
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Exit code
        """
        try:
            # Check if OriginalApp exists
            original_app_path = project_root / "OriginalApp"
            if not original_app_path.exists():
                self.logger.error("OriginalApp not found - production mode unavailable")
                return 1
            
            # Add to path and launch
            sys.path.insert(0, str(original_app_path))
            from core.UI.main_ui import MainUI
            
            from PySide6.QtWidgets import QApplication
            
            # Create Qt application
            app = QApplication(sys.argv)
            app.setApplicationName("Spiral Stair - Production Mode")
            app.setApplicationVersion("1.0")
            
            # Create and show main window
            window = MainUI()
            window.show()
            
            # Set initial configuration
            if hasattr(window, 'load_configuration'):
                window.load_configuration(config)
            
            # Run the application
            return app.exec()
            
        except Exception as e:
            self.logger.error(f"Failed to launch production UI: {e}")
            return 1
    
    def launch_dual_ui(self, config: Dict[str, Any]) -> int:
        """
        Launch the dual-mode UI with mode selection.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Exit code
        """
        try:
            from PySide6.QtWidgets import QApplication, QMessageBox, QPushButton, QVBoxLayout, QWidget, QLabel
            from PySide6.QtCore import Qt
            
            # Create Qt application
            app = QApplication(sys.argv)
            app.setApplicationName("Spiral Stair - Dual Mode")
            app.setApplicationVersion("1.0")
            
            # Show mode selection dialog
            dialog = ModeSelectionDialog()
            
            if dialog.exec() == 1:  # Accepted
                selected_mode = dialog.get_selected_mode()
                
                if selected_mode == "preview":
                    return self.launch_preview_ui(config)
                elif selected_mode == "production":
                    return self.launch_production_ui(config)
                else:
                    return 0  # Cancelled
            else:
                return 0  # Cancelled
                
        except Exception as e:
            self.logger.error(f"Failed to launch dual UI: {e}")
            return 1
    
    def load_configuration(self, config_file: Optional[str]) -> Dict[str, Any]:
        """
        Load configuration from file or use defaults.
        
        Args:
            config_file: Optional configuration file path
            
        Returns:
            Configuration dictionary
        """
        if config_file and Path(config_file).exists():
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.warning(f"Failed to load config file {config_file}: {e}")
        
        # Use default configuration
        return self.config_manager._get_default_config()
    
    def show_help(self):
        """Show help information."""
        help_text = """
Spiral Stair Dual-Mode Application Launcher

USAGE:
    python launch_dual_mode.py [OPTIONS]

MODES:
    preview         Launch 3D visualization preview mode
    production      Launch AutoCAD production mode
    dual            Launch with mode selection dialog

OPTIONS:
    --config FILE   Load configuration from JSON file
    --help          Show this help message
    --list-modes    Show available modes based on dependencies

EXAMPLES:
    python launch_dual_mode.py preview
    python launch_dual_mode.py production --config my_config.json
    python launch_dual_mode.py dual
        """
        print(help_text)
    
    def list_available_modes(self):
        """List available operation modes."""
        available = self.get_available_modes()
        
        print("Available Operation Modes:")
        print("-" * 30)
        
        if OperationMode.PREVIEW in available:
            print("✓ preview     - 3D visualization with CadQuery + PyVista")
        else:
            print("✗ preview     - Missing dependencies (CadQuery, PyVista, PySide6)")
        
        if OperationMode.PRODUCTION in available:
            print("✓ production  - AutoCAD production mode")
        else:
            print("✗ production  - AutoCAD not available")
        
        if OperationMode.DUAL in available:
            print("✓ dual        - Mode selection dialog")
        
        print()


class ModeSelectionDialog(QWidget):
    """Mode selection dialog for dual-mode launch."""
    
    def __init__(self):
        super().__init__()
        self.selected_mode = None
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the mode selection UI."""
        self.setWindowTitle("Select Operation Mode")
        self.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Spiral Stair Application")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 20px;")
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Choose your operation mode:")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        # Mode buttons
        preview_btn = QPushButton("3D Preview Mode")
        preview_btn.setMinimumHeight(60)
        preview_btn.clicked.connect(lambda: self.select_mode("preview"))
        layout.addWidget(preview_btn)
        
        production_btn = QPushButton("AutoCAD Production Mode")
        production_btn.setMinimumHeight(60)
        production_btn.clicked.connect(lambda: self.select_mode("production"))
        layout.addWidget(production_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn)
        
        self.setLayout(layout)
    
    def select_mode(self, mode: str):
        """Handle mode selection."""
        self.selected_mode = mode
        self.accept()
    
    def get_selected_mode(self) -> str:
        """Get the selected mode."""
        return self.selected_mode


def main():
    """Main entry point for the dual-mode launcher."""
    parser = argparse.ArgumentParser(
        description="Spiral Stair Dual-Mode Application Launcher",
        add_help=False
    )
    
    parser.add_argument(
        "mode",
        nargs="?",
        choices=["preview", "production", "dual"],
        help="Operation mode (preview, production, or dual)"
    )
    
    parser.add_argument(
        "--config",
        type=str,
        help="Configuration file path (JSON)"
    )
    
    parser.add_argument(
        "--help",
        action="store_true",
        help="Show help information"
    )
    
    parser.add_argument(
        "--list-modes",
        action="store_true",
        help="List available operation modes"
    )
    
    args = parser.parse_args()
    
    # Create launcher
    launcher = DualModeLauncher()
    
    # Handle help
    if args.help:
        launcher.show_help()
        return 0
    
    # Handle list modes
    if args.list_modes:
        launcher.list_available_modes()
        return 0
    
    # Determine mode
    if args.mode:
        mode_str = args.mode
    else:
        # Default to dual mode if no mode specified
        available = launcher.get_available_modes()
        if OperationMode.DUAL in available:
            mode_str = "dual"
        elif OperationMode.PREVIEW in available:
            mode_str = "preview"
        elif OperationMode.PRODUCTION in available:
            mode_str = "production"
        else:
            print("No operation modes available - missing dependencies")
            return 1
    
    # Convert to enum
    try:
        mode = OperationMode(mode_str)
    except ValueError:
        print(f"Invalid mode: {mode_str}")
        launcher.show_help()
        return 1
    
    # Launch application
    return launcher.launch_mode(mode, args.config)


if __name__ == "__main__":
    sys.exit(main())
