"""
Main Visualizer UI application for spiral staircase 3D visualization.

Provides complete PySide6 interface for interactive 3D stair visualization
with configuration controls, material/lighting presets, and export functionality.
"""

import sys
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass
import json

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QTabWidget, QGroupBox, QLabel, QLineEdit, QSpinBox,
    QDoubleSpinBox, QComboBox, QCheckBox, QPushButton, QProgressBar,
    QTextEdit, QFileDialog, QMessageBox, QFrame, QScrollArea,
    QGridLayout, QFormLayout, QSlider, QTableWidget, QTableWidgetItem,
    QHeaderView, QStatusBar, QMenuBar, QMenu
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, Signal, QThread, QTimer
from PySide6.QtGui import QFont, QPixmap, QIcon, QCloseEvent

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from core.visualizer_interface import VisualizerInterface
from core.preview_orchestrator import PreviewOrchestrator
from core.config_manager import ConfigManager
from shared.geometry_calculator import SpiralStairGeometry


@dataclass
class UIDefaults:
    """Default values for UI controls."""
    outside_diameter: float = 72.0
    center_pole_diameter: float = 6.0
    overall_height: float = 120.0
    total_rotation: float = 450.0
    tread_count: int = 16
    tread_width: float = 48.0
    tread_thickness: float = 1.5
    handrail_diameter: float = 1.5
    handrail_height: float = 36.0
    picket_diameter: float = 0.75
    picket_height: float = 36.0
    is_clockwise: bool = True


class StairGenerationThread(QThread):
    """Background thread for stair generation to keep UI responsive."""
    
    progress_updated = Signal(int)
    status_updated = Signal(str)
    generation_completed = Signal(object, bool)  # assembly, success
    error_occurred = Signal(str)
    
    def __init__(self, orchestrator: PreviewOrchestrator, config: Dict[str, Any]):
        super().__init__()
        self.orchestrator = orchestrator
        self.config = config
    
    def run(self):
        """Generate stair assembly in background thread."""
        try:
            self.progress_updated.emit(10)
            self.status_updated.emit("Initializing stair generation...")
            
            self.progress_updated.emit(30)
            self.status_updated.emit("Generating stair geometry...")
            
            assembly = self.orchestrator.generate_complete_stair(self.config)
            
            self.progress_updated.emit(90)
            self.status_updated.emit("Finalizing assembly...")
            
            self.progress_updated.emit(100)
            self.status_updated.emit("Stair generation complete!")
            
            self.generation_completed.emit(assembly, True)
            
        except Exception as e:
            self.error_occurred.emit(f"Stair generation failed: {str(e)}")
            self.generation_completed.emit(None, False)


class ConfigurationWidget(QWidget):
    """Widget for stair configuration input."""
    
    configuration_changed = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger("UI.configuration_widget")
        self.config_manager = ConfigManager()
        self.defaults = UIDefaults()
        self._setup_ui()
        self._connect_signals()
        
    def _setup_ui(self):
        """Setup the configuration UI layout."""
        layout = QVBoxLayout(self)
        
        # Create scroll area for configuration
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        
        # Basic Parameters Group
        basic_group = self._create_basic_parameters_group()
        scroll_layout.addWidget(basic_group)
        
        # Tread Configuration Group
        tread_group = self._create_tread_configuration_group()
        scroll_layout.addWidget(tread_group)
        
        # Handrail Configuration Group
        handrail_group = self._create_handrail_configuration_group()
        scroll_layout.addWidget(handrail_group)
        
        # Picket Configuration Group
        picket_group = self._create_picket_configuration_group()
        scroll_layout.addWidget(picket_group)
        
        # Landing Configuration Group
        landing_group = self._create_landing_configuration_group()
        scroll_layout.addWidget(landing_group)
        
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        layout.addWidget(scroll_area)
        
        # Action buttons
        button_layout = QHBoxLayout()
        
        self.reset_btn = QPushButton("Reset to Defaults")
        self.reset_btn.clicked.connect(self._reset_to_defaults)
        
        self.load_btn = QPushButton("Load Config")
        self.load_btn.clicked.connect(self._load_configuration)
        
        self.save_btn = QPushButton("Save Config")
        self.save_btn.clicked.connect(self._save_configuration)
        
        self.generate_btn = QPushButton("Generate 3D Stair")
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #2E86AB;
                color: white;
                font-weight: bold;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #4A9FD8;
            }
        """)
        
        button_layout.addWidget(self.reset_btn)
        button_layout.addWidget(self.load_btn)
        button_layout.addWidget(self.save_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.generate_btn)
        
        layout.addLayout(button_layout)
        
    def _create_basic_parameters_group(self) -> QGroupBox:
        """Create basic parameters configuration group."""
        group = QGroupBox("Basic Parameters")
        layout = QFormLayout(group)
        
        # Outside Diameter
        self.outside_diameter_spin = QDoubleSpinBox()
        self.outside_diameter_spin.setRange(24.0, 144.0)
        self.outside_diameter_spin.setSuffix(" in")
        self.outside_diameter_spin.setDecimals(1)
        self.outside_diameter_spin.setValue(self.defaults.outside_diameter)
        layout.addRow("Outside Diameter:", self.outside_diameter_spin)
        
        # Center Pole Diameter
        self.center_pole_diameter_spin = QDoubleSpinBox()
        self.center_pole_diameter_spin.setRange(2.0, 12.0)
        self.center_pole_diameter_spin.setSuffix(" in")
        self.center_pole_diameter_spin.setDecimals(1)
        self.center_pole_diameter_spin.setValue(self.defaults.center_pole_diameter)
        layout.addRow("Center Pole Diameter:", self.center_pole_diameter_spin)
        
        # Overall Height
        self.overall_height_spin = QDoubleSpinBox()
        self.overall_height_spin.setRange(60.0, 240.0)
        self.overall_height_spin.setSuffix(" in")
        self.overall_height_spin.setDecimals(1)
        self.overall_height_spin.setValue(self.defaults.overall_height)
        layout.addRow("Overall Height:", self.overall_height_spin)
        
        # Total Rotation
        self.total_rotation_spin = QDoubleSpinBox()
        self.total_rotation_spin.setRange(180.0, 720.0)
        self.total_rotation_spin.setSuffix("°")
        self.total_rotation_spin.setDecimals(0)
        self.total_rotation_spin.setValue(self.defaults.total_rotation)
        layout.addRow("Total Rotation:", self.total_rotation_spin)
        
        # Tread Count (calculated)
        self.tread_count_label = QLabel(str(self.defaults.tread_count))
        layout.addRow("Calculated Treads:", self.tread_count_label)
        
        # Clockwise Direction
        self.clockwise_check = QCheckBox("Clockwise Rotation")
        self.clockwise_check.setChecked(self.defaults.is_clockwise)
        layout.addRow("", self.clockwise_check)
        
        # Connect signals for tread count calculation
        self.overall_height_spin.valueChanged.connect(self._update_tread_count)
        self.outside_diameter_spin.valueChanged.connect(self._update_tread_count)
        
        return group
    
    def _create_tread_configuration_group(self) -> QGroupBox:
        """Create tread configuration group."""
        group = QGroupBox("Tread Configuration")
        layout = QFormLayout(group)
        
        # Tread Width
        self.tread_width_spin = QDoubleSpinBox()
        self.tread_width_spin.setRange(24.0, 72.0)
        self.tread_width_spin.setSuffix(" in")
        self.tread_width_spin.setDecimals(1)
        self.tread_width_spin.setValue(self.defaults.tread_width)
        layout.addRow("Tread Width:", self.tread_width_spin)
        
        # Tread Thickness
        self.tread_thickness_spin = QDoubleSpinBox()
        self.tread_thickness_spin.setRange(0.5, 4.0)
        self.tread_thickness_spin.setSuffix(" in")
        self.tread_thickness_spin.setDecimals(2)
        self.tread_thickness_spin.setValue(self.defaults.tread_thickness)
        layout.addRow("Tread Thickness:", self.tread_thickness_spin)
        
        # Nose Extension
        self.nose_extension_spin = QDoubleSpinBox()
        self.nose_extension_spin.setRange(0.0, 3.0)
        self.nose_extension_spin.setSuffix(" in")
        self.nose_extension_spin.setDecimals(2)
        self.nose_extension_spin.setValue(1.0)
        layout.addRow("Nose Extension:", self.nose_extension_spin)
        
        return group
    
    def _create_handrail_configuration_group(self) -> QGroupBox:
        """Create handrail configuration group."""
        group = QGroupBox("Handrail Configuration")
        layout = QFormLayout(group)
        
        # Handrail Diameter
        self.handrail_diameter_spin = QDoubleSpinBox()
        self.handrail_diameter_spin.setRange(1.0, 3.0)
        self.handrail_diameter_spin.setSuffix(" in")
        self.handrail_diameter_spin.setDecimals(2)
        self.handrail_diameter_spin.setValue(self.defaults.handrail_diameter)
        layout.addRow("Handrail Diameter:", self.handrail_diameter_spin)
        
        # Handrail Height
        self.handrail_height_spin = QDoubleSpinBox()
        self.handrail_height_spin.setRange(30.0, 48.0)
        self.handrail_height_spin.setSuffix(" in")
        self.handrail_height_spin.setDecimals(1)
        self.handrail_height_spin.setValue(self.defaults.handrail_height)
        layout.addRow("Handrail Height:", self.handrail_height_spin)
        
        return group
    
    def _create_picket_configuration_group(self) -> QGroupBox:
        """Create picket configuration group."""
        group = QGroupBox("Picket Configuration")
        layout = QFormLayout(group)
        
        # Picket Diameter
        self.picket_diameter_spin = QDoubleSpinBox()
        self.picket_diameter_spin.setRange(0.5, 2.0)
        self.picket_diameter_spin.setSuffix(" in")
        self.picket_diameter_spin.setDecimals(2)
        self.picket_diameter_spin.setValue(self.defaults.picket_diameter)
        layout.addRow("Picket Diameter:", self.picket_diameter_spin)
        
        # Picket Height
        self.picket_height_spin = QDoubleSpinBox()
        self.picket_height_spin.setRange(30.0, 48.0)
        self.picket_height_spin.setSuffix(" in")
        self.picket_height_spin.setDecimals(1)
        self.picket_height_spin.setValue(self.defaults.picket_height)
        layout.addRow("Picket Height:", self.picket_height_spin)
        
        # Show Pickets
        self.show_pickets_check = QCheckBox("Show Pickets")
        self.show_pickets_check.setChecked(True)
        layout.addRow("", self.show_pickets_check)
        
        return group
    
    def _create_landing_configuration_group(self) -> QGroupBox:
        """Create landing configuration group."""
        group = QGroupBox("Landing Configuration")
        layout = QFormLayout(group)
        
        # Landing Thickness
        self.landing_thickness_spin = QDoubleSpinBox()
        self.landing_thickness_spin.setRange(0.5, 4.0)
        self.landing_thickness_spin.setSuffix(" in")
        self.landing_thickness_spin.setDecimals(2)
        self.landing_thickness_spin.setValue(1.5)
        layout.addRow("Landing Thickness:", self.landing_thickness_spin)
        
        # Show Landing
        self.show_landing_check = QCheckBox("Show Landing")
        self.show_landing_check.setChecked(True)
        layout.addRow("", self.show_landing_check)
        
        return group
    
    def _connect_signals(self):
        """Connect UI signals to configuration updates."""
        # Basic parameters
        self.outside_diameter_spin.valueChanged.connect(self._emit_configuration_changed)
        self.center_pole_diameter_spin.valueChanged.connect(self._emit_configuration_changed)
        self.overall_height_spin.valueChanged.connect(self._emit_configuration_changed)
        self.total_rotation_spin.valueChanged.connect(self._emit_configuration_changed)
        self.clockwise_check.toggled.connect(self._emit_configuration_changed)
        
        # Tread parameters
        self.tread_width_spin.valueChanged.connect(self._emit_configuration_changed)
        self.tread_thickness_spin.valueChanged.connect(self._emit_configuration_changed)
        self.nose_extension_spin.valueChanged.connect(self._emit_configuration_changed)
        
        # Handrail parameters
        self.handrail_diameter_spin.valueChanged.connect(self._emit_configuration_changed)
        self.handrail_height_spin.valueChanged.connect(self._emit_configuration_changed)
        
        # Picket parameters
        self.picket_diameter_spin.valueChanged.connect(self._emit_configuration_changed)
        self.picket_height_spin.valueChanged.connect(self._emit_configuration_changed)
        self.show_pickets_check.toggled.connect(self._emit_configuration_changed)
        
        # Landing parameters
        self.landing_thickness_spin.valueChanged.connect(self._emit_configuration_changed)
        self.show_landing_check.toggled.connect(self._emit_configuration_changed)
    
    def _update_tread_count(self):
        """Update calculated tread count based on height."""
        height = self.overall_height_spin.value()
        tread_count = SpiralStairGeometry._calculate_num_treads(height)
        self.tread_count_label.setText(str(tread_count))
    
    def _emit_configuration_changed(self):
        """Emit configuration changed signal with current values."""
        config = self.get_configuration()
        self.configuration_changed.emit(config)
    
    def _reset_to_defaults(self):
        """Reset all values to defaults."""
        self.outside_diameter_spin.setValue(self.defaults.outside_diameter)
        self.center_pole_diameter_spin.setValue(self.defaults.center_pole_diameter)
        self.overall_height_spin.setValue(self.defaults.overall_height)
        self.total_rotation_spin.setValue(self.defaults.total_rotation)
        self.clockwise_check.setChecked(self.defaults.is_clockwise)
        
        self.tread_width_spin.setValue(self.defaults.tread_width)
        self.tread_thickness_spin.setValue(self.defaults.tread_thickness)
        self.nose_extension_spin.setValue(1.0)
        
        self.handrail_diameter_spin.setValue(self.defaults.handrail_diameter)
        self.handrail_height_spin.setValue(self.defaults.handrail_height)
        
        self.picket_diameter_spin.setValue(self.defaults.picket_diameter)
        self.picket_height_spin.setValue(self.defaults.picket_height)
        self.show_pickets_check.setChecked(True)
        
        self.landing_thickness_spin.setValue(1.5)
        self.show_landing_check.setChecked(True)
        
        self._emit_configuration_changed()
    
    def _load_configuration(self):
        """Load configuration from file."""
        filename, _ = QFileDialog.getOpenFileName(
            self, "Load Configuration", "", "JSON Files (*.json)"
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    config = json.load(f)
                
                self.set_configuration(config)
                self.logger.info(f"Configuration loaded from {filename}")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load configuration: {str(e)}")
    
    def _save_configuration(self):
        """Save current configuration to file."""
        filename, _ = QFileDialog.getSaveFileName(
            self, "Save Configuration", "", "JSON Files (*.json)"
        )
        
        if filename:
            try:
                config = self.get_configuration()
                with open(filename, 'w') as f:
                    json.dump(config, f, indent=2)
                
                self.logger.info(f"Configuration saved to {filename}")
                QMessageBox.information(self, "Success", f"Configuration saved to {filename}")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save configuration: {str(e)}")
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration as dictionary."""
        return {
            "basic_parameters": {
                "outside_diameter": self.outside_diameter_spin.value(),
                "center_pole_diameter": self.center_pole_diameter_spin.value(),
                "overall_height": self.overall_height_spin.value(),
                "total_rotation": self.total_rotation_spin.value(),
                "is_clockwise": self.clockwise_check.isChecked()
            },
            "tread_configuration": {
                "width": self.tread_width_spin.value(),
                "thickness": self.tread_thickness_spin.value(),
                "nose_extension": self.nose_extension_spin.value()
            },
            "handrail_configuration": {
                "diameter": self.handrail_diameter_spin.value(),
                "height": self.handrail_height_spin.value()
            },
            "vertical_picket_configuration": {
                "diameter": self.picket_diameter_spin.value(),
                "height": self.picket_height_spin.value(),
                "show_pickets": self.show_pickets_check.isChecked()
            },
            "landing_configuration": {
                "thickness": self.landing_thickness_spin.value(),
                "show_landing": self.show_landing_check.isChecked()
            }
        }
    
    def set_configuration(self, config: Dict[str, Any]):
        """Set UI values from configuration dictionary."""
        basic_params = config.get("basic_parameters", {})
        tread_config = config.get("tread_configuration", {})
        handrail_config = config.get("handrail_configuration", {})
        picket_config = config.get("vertical_picket_configuration", {})
        landing_config = config.get("landing_configuration", {})
        
        # Basic parameters
        self.outside_diameter_spin.setValue(basic_params.get("outside_diameter", self.defaults.outside_diameter))
        self.center_pole_diameter_spin.setValue(basic_params.get("center_pole_diameter", self.defaults.center_pole_diameter))
        self.overall_height_spin.setValue(basic_params.get("overall_height", self.defaults.overall_height))
        self.total_rotation_spin.setValue(basic_params.get("total_rotation", self.defaults.total_rotation))
        self.clockwise_check.setChecked(basic_params.get("is_clockwise", self.defaults.is_clockwise))
        
        # Tread parameters
        self.tread_width_spin.setValue(tread_config.get("width", self.defaults.tread_width))
        self.tread_thickness_spin.setValue(tread_config.get("thickness", self.defaults.tread_thickness))
        self.nose_extension_spin.setValue(tread_config.get("nose_extension", 1.0))
        
        # Handrail parameters
        self.handrail_diameter_spin.setValue(handrail_config.get("diameter", self.defaults.handrail_diameter))
        self.handrail_height_spin.setValue(handrail_config.get("height", self.defaults.handrail_height))
        
        # Picket parameters
        self.picket_diameter_spin.setValue(picket_config.get("diameter", self.defaults.picket_diameter))
        self.picket_height_spin.setValue(picket_config.get("height", self.defaults.picket_height))
        self.show_pickets_check.setChecked(picket_config.get("show_pickets", True))
        
        # Landing parameters
        self.landing_thickness_spin.setValue(landing_config.get("thickness", 1.5))
        self.show_landing_check.setChecked(landing_config.get("show_landing", True))
        
        self._emit_configuration_changed()


class MainVisualizerUI(QMainWindow):
    """Main application window for spiral stair visualizer."""
    
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger("UI.main_visualizer_ui")
        
        # Initialize core components
        self.visualizer_interface = VisualizerInterface()
        self.orchestrator = PreviewOrchestrator()
        self.config_manager = ConfigManager()
        
        # UI components
        self.config_widget = None
        self.visualization_widget = None
        self.generation_thread = None
        
        self._setup_ui()
        self._setup_menu_bar()
        self._setup_status_bar()
        self._connect_signals()
        
        self.logger.info("Main Visualizer UI initialized")
    
    def _setup_ui(self):
        """Setup the main UI layout."""
        self.setWindowTitle("Spiral Stair Visualizer - VISUALIZER")
        self.setGeometry(100, 100, 1600, 1000)
        
        # Create central widget with splitter
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        
        # Create horizontal splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - Configuration
        self.config_widget = ConfigurationWidget()
        self.config_widget.setMaximumWidth(400)
        splitter.addWidget(self.config_widget)
        
        # Right panel - Visualization
        self.visualization_widget = self.visualizer_interface.create_qt_widget()
        splitter.addWidget(self.visualization_widget)
        
        # Set splitter sizes (30% config, 70% visualization)
        splitter.setSizes([400, 1200])
    
    def _setup_menu_bar(self):
        """Setup application menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        # Load configuration action
        load_action = QAction("Load Configuration", self)
        load_action.setShortcut("Ctrl+O")
        load_action.triggered.connect(self.config_widget._load_configuration)
        file_menu.addAction(load_action)
        
        # Save configuration action
        save_action = QAction("Save Configuration", self)
        save_action.setShortcut("Ctrl+S")
        save_action.triggered.connect(self.config_widget._save_configuration)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        
        # Exit action
        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Export menu
        export_menu = menubar.addMenu("Export")
        
        # Screenshot action
        screenshot_action = QAction("Take Screenshot", self)
        screenshot_action.setShortcut("F12")
        screenshot_action.triggered.connect(self._take_screenshot)
        export_menu.addAction(screenshot_action)
        
        # Export 3D model action
        export_3d_action = QAction("Export 3D Model", self)
        export_3d_action.setShortcut("Ctrl+E")
        export_3d_action.triggered.connect(self._export_3d_model)
        export_menu.addAction(export_3d_action)
        
        # View menu
        view_menu = menubar.addMenu("View")
        
        # Reset camera action
        reset_camera_action = QAction("Reset Camera", self)
        reset_camera_action.setShortcut("R")
        reset_camera_action.triggered.connect(self._reset_camera)
        view_menu.addAction(reset_camera_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        # About action
        about_action = QAction("About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_status_bar(self):
        """Setup application status bar."""
        self.status_bar = self.statusBar()
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_bar.addWidget(self.status_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.status_bar.addPermanentWidget(self.progress_bar)
        
        # Component count label
        self.component_count_label = QLabel("")
        self.status_bar.addPermanentWidget(self.component_count_label)
    
    def _connect_signals(self):
        """Connect UI signals."""
        # Configuration changes
        self.config_widget.configuration_changed.connect(self._on_configuration_changed)
        self.config_widget.generate_btn.clicked.connect(self._generate_stair)
        
        # Visualizer interface signals
        self.visualizer_interface.status_updated.connect(self._update_status)
        self.visualizer_interface.rendering_started.connect(self._on_rendering_started)
        self.visualizer_interface.rendering_completed.connect(self._on_rendering_completed)
        self.visualizer_interface.screenshot_taken.connect(self._on_screenshot_taken)
        self.visualizer_interface.model_exported.connect(self._on_model_exported)
    
    def _on_configuration_changed(self, config: Dict[str, Any]):
        """Handle configuration changes."""
        self.logger.debug("Configuration changed")
        # Don't automatically regenerate - user must click Generate button
    
    def _generate_stair(self):
        """Generate stair with current configuration."""
        if self.generation_thread and self.generation_thread.isRunning():
            self.logger.warning("Generation already in progress")
            return
        
        config = self.config_widget.get_configuration()
        
        # Start generation thread
        self.generation_thread = StairGenerationThread(self.orchestrator, config)
        self.generation_thread.progress_updated.connect(self._on_generation_progress)
        self.generation_thread.status_updated.connect(self._update_status)
        self.generation_thread.generation_completed.connect(self._on_generation_completed)
        self.generation_thread.error_occurred.connect(self._on_generation_error)
        
        self.generation_thread.start()
        
        # Update UI
        self.config_widget.generate_btn.setEnabled(False)
        self.config_widget.generate_btn.setText("Generating...")
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        self._update_status("Starting stair generation...")
    
    def _on_generation_progress(self, progress: int):
        """Handle generation progress updates."""
        self.progress_bar.setValue(progress)
    
    def _on_generation_completed(self, assembly, success: bool):
        """Handle generation completion."""
        self.config_widget.generate_btn.setEnabled(True)
        self.config_widget.generate_btn.setText("Generate 3D Stair")
        self.progress_bar.setVisible(False)
        
        if success and assembly:
            self._update_status("Stair generated successfully!")
            
            # Update component count
            assembly_info = self.orchestrator.get_assembly_info()
            component_count = assembly_info.get("component_count", 0)
            self.component_count_label.setText(f"Components: {component_count}")
            
            # Visualize the stair
            self.visualizer_interface.visualize_stair_in_widget(assembly)
            
        else:
            self._update_status("Stair generation failed")
            self.component_count_label.setText("")
    
    def _on_generation_error(self, error_message: str):
        """Handle generation errors."""
        self.config_widget.generate_btn.setEnabled(True)
        self.config_widget.generate_btn.setText("Generate 3D Stair")
        self.progress_bar.setVisible(False)
        
        self._update_status(f"Error: {error_message}")
        QMessageBox.critical(self, "Generation Error", error_message)
    
    def _on_rendering_started(self):
        """Handle rendering started."""
        self._update_status("Rendering 3D visualization...")
    
    def _on_rendering_completed(self, success: bool):
        """Handle rendering completed."""
        if success:
            self._update_status("3D visualization complete")
        else:
            self._update_status("3D visualization failed")
    
    def _on_screenshot_taken(self, filename: str):
        """Handle screenshot taken."""
        self._update_status(f"Screenshot saved: {filename}")
    
    def _on_model_exported(self, filename: str, format: str):
        """Handle 3D model exported."""
        self._update_status(f"3D model exported: {filename} ({format})")
    
    def _update_status(self, message: str):
        """Update status bar message."""
        self.status_label.setText(message)
        self.logger.info(f"Status: {message}")
    
    def _take_screenshot(self):
        """Take screenshot of current visualization."""
        if self.visualizer_interface.export_screenshot():
            self._update_status("Screenshot taken successfully")
        else:
            self._update_status("Screenshot failed")
    
    def _export_3d_model(self):
        """Export 3D model."""
        self.visualizer_interface._export_3d_model()
    
    def _reset_camera(self):
        """Reset camera to default view."""
        if self.visualizer_interface.background_plotter:
            self.visualizer_interface.background_plotter.reset_camera()
            self._update_status("Camera reset")
    
    def _show_about(self):
        """Show about dialog."""
        about_text = """
        <h3>Spiral Stair Visualizer</h3>
        <p>VISUALIZER Project - Phase 4</p>
        <p>3D visualization tool for custom aluminum spiral staircases</p>
        <p><b>Technology Stack:</b></p>
        <ul>
            <li>CadQuery - Parametric CAD modeling</li>
            <li>PyVista - 3D visualization</li>
            <li>PySide6 - Cross-platform UI</li>
        </ul>
        <p><b>Version:</b> Phase 4 - PySide6 Integration</p>
        <p><b>Created:</b> October 2025</p>
        """
        
        QMessageBox.about(self, "About Spiral Stair Visualizer", about_text)
    
    def closeEvent(self, event: QCloseEvent):
        """Handle application close event."""
        # Wait for generation thread to finish
        if self.generation_thread and self.generation_thread.isRunning():
            self.generation_thread.quit()
            self.generation_thread.wait(3000)  # Wait up to 3 seconds
        
        # Clean up resources
        self.visualizer_interface.cleanup()
        self.orchestrator.cleanup()
        
        event.accept()
        self.logger.info("Application closed")


def main():
    """Main application entry point."""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger("UI.main")
    logger.info("Starting Spiral Stair Visualizer - Phase 4")
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Spiral Stair Visualizer")
    app.setApplicationVersion("4.0")
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show main window
    window = MainVisualizerUI()
    window.show()
    
    # Run application
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
