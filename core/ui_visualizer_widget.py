"""
PySide6 Widget for Embedded 3D Visualization.

Provides a complete Qt widget with embedded PyVista 3D visualization
for spiral staircase assemblies, including controls for lighting, materials,
camera, and export functionality.
"""

import logging
from typing import Dict, Any, Optional
from pathlib import Path

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
        QComboBox, QGroupBox, QGridLayout, QFileDialog, QMessageBox,
        QProgressBar, QSplitter, QFrame, QCheckBox, QSpinBox, QDoubleSpinBox
    )
    from PySide6.QtCore import Qt, Signal, QObject, QThread, QTimer
    from PySide6.QtGui import QFont, QPixmap, QIcon
    PYSIDE6_AVAILABLE = True
except ImportError:
    PYSIDE6_AVAILABLE = False
    QWidget = object

from .visualizer_interface import VisualizerInterface
from .preview_orchestrator import PreviewOrchestrator


class UIVisualizerWidget(QWidget if PYSIDE6_AVAILABLE else object):
    """
    Complete PySide6 widget for 3D spiral stair visualization.
    
    Features:
    - Embedded PyVista 3D rendering with pyvistaqt
    - Lighting, material, and camera controls
    - Screenshot and 3D model export
    - Progress tracking and status updates
    - Integration with preview orchestrator
    """
    
    # Signals for external integration
    visualization_ready = Signal()
    export_completed = Signal(str, str)  # filename, type
    error_occurred = Signal(str)  # error message
    
    def __init__(self, parent=None):
        if not PYSIDE6_AVAILABLE:
            raise ImportError("PySide6 is not available. Install with: pip install PySide6")
            
        super().__init__(parent)
        self.logger = logging.getLogger("core.ui_visualizer_widget")
        
        # Initialize components
        self.visualizer = VisualizerInterface()
        self.orchestrator = PreviewOrchestrator()
        self.current_config = None
        self.current_assembly = None
        
        # Setup UI
        self._setup_ui()
        self._connect_signals()
        
        self.logger.info("UI Visualizer Widget initialized")
    
    def _setup_ui(self) -> None:
        """Setup the complete user interface layout."""
        # Main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)
        
        # Create horizontal splitter
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - Controls
        left_panel = self._create_control_panel()
        splitter.addWidget(left_panel)
        
        # Right panel - 3D Visualization
        right_panel = self._create_visualization_panel()
        splitter.addWidget(right_panel)
        
        # Set splitter proportions (30% controls, 70% visualization)
        splitter.setSizes([300, 700])
        
        # Bottom status bar
        status_frame = QFrame()
        status_frame.setFrameStyle(QFrame.StyledPanel)
        status_layout = QHBoxLayout(status_frame)
        
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("QLabel { color: green; font-weight: bold; }")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        status_layout.addWidget(self.progress_bar)
        
        main_layout.addWidget(status_frame)
        
        self.setMinimumSize(1000, 700)
    
    def _create_control_panel(self) -> QWidget:
        """Create the control panel with all visualization settings."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Generation controls
        gen_group = QGroupBox("Stair Generation")
        gen_layout = QGridLayout(gen_group)
        
        gen_layout.addWidget(QLabel("Mode:"), 0, 0)
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Preview Mode", "Production Mode"])
        gen_layout.addWidget(self.mode_combo, 0, 1)
        
        self.generate_btn = QPushButton("Generate Stair")
        self.generate_btn.clicked.connect(self._generate_stair)
        gen_layout.addWidget(self.generate_btn, 1, 0, 1, 2)
        
        layout.addWidget(gen_group)
        
        # Material controls
        material_group = QGroupBox("Material Settings")
        material_layout = QGridLayout(material_group)
        
        material_layout.addWidget(QLabel("Material Type:"), 0, 0)
        self.material_type_combo = QComboBox()
        self.material_type_combo.addItems([
            "Brushed Aluminum", "Anodized Aluminum", "Painted Aluminum", 
            "Galvanized Steel", "Custom"
        ])
        material_layout.addWidget(self.material_type_combo, 0, 1)
        
        material_layout.addWidget(QLabel("Metallic:"), 1, 0)
        self.metallic_slider = QSpinBox()
        self.metallic_slider.setRange(0, 100)
        self.metallic_slider.setValue(80)
        self.metallic_slider.setSuffix("%")
        material_layout.addWidget(self.metallic_slider, 1, 1)
        
        material_layout.addWidget(QLabel("Roughness:"), 2, 0)
        self.roughness_slider = QSpinBox()
        self.roughness_slider.setRange(0, 100)
        self.roughness_slider.setValue(30)
        self.roughness_slider.setSuffix("%")
        material_layout.addWidget(self.roughness_slider, 2, 1)
        
        layout.addWidget(material_group)
        
        # Lighting controls
        lighting_group = QGroupBox("Lighting Settings")
        lighting_layout = QGridLayout(lighting_group)
        
        lighting_layout.addWidget(QLabel("Preset:"), 0, 0)
        self.lighting_preset_combo = QComboBox()
        self.lighting_preset_combo.addItems(self.visualizer.get_available_lighting_presets())
        self.lighting_preset_combo.setCurrentText("studio")
        lighting_layout.addWidget(self.lighting_preset_combo, 0, 1)
        
        lighting_layout.addWidget(QLabel("Ambient:"), 1, 0)
        self.ambient_slider = QSpinBox()
        self.ambient_slider.setRange(0, 100)
        self.ambient_slider.setValue(30)
        self.ambient_slider.setSuffix("%")
        lighting_layout.addWidget(self.ambient_slider, 1, 1)
        
        self.show_axes_checkbox = QCheckBox("Show Axes")
        self.show_axes_checkbox.setChecked(True)
        lighting_layout.addWidget(self.show_axes_checkbox, 2, 0, 1, 2)
        
        layout.addWidget(lighting_group)
        
        # Camera controls
        camera_group = QGroupBox("Camera Controls")
        camera_layout = QGridLayout(camera_group)
        
        camera_layout.addWidget(QLabel("View:"), 0, 0)
        self.camera_preset_combo = QComboBox()
        self.camera_preset_combo.addItems([
            "Isometric", "Front", "Side", "Top", "Perspective"
        ])
        camera_layout.addWidget(self.camera_preset_combo, 0, 1)
        
        self.reset_camera_btn = QPushButton("Reset Camera")
        self.reset_camera_btn.clicked.connect(self._reset_camera)
        camera_layout.addWidget(self.reset_camera_btn, 1, 0, 1, 2)
        
        layout.addWidget(camera_group)
        
        # Export controls
        export_group = QGroupBox("Export Options")
        export_layout = QGridLayout(export_group)
        
        self.screenshot_btn = QPushButton("📸 Screenshot")
        self.screenshot_btn.clicked.connect(self._take_screenshot)
        export_layout.addWidget(self.screenshot_btn, 0, 0)
        
        self.export_stl_btn = QPushButton("📦 Export STL")
        self.export_stl_btn.clicked.connect(lambda: self._export_3d_model("stl"))
        export_layout.addWidget(self.export_stl_btn, 0, 1)
        
        self.export_obj_btn = QPushButton("📦 Export OBJ")
        self.export_obj_btn.clicked.connect(lambda: self._export_3d_model("obj"))
        export_layout.addWidget(self.export_obj_btn, 1, 0)
        
        self.export_ply_btn = QPushButton("📦 Export PLY")
        self.export_ply_btn.clicked.connect(lambda: self._export_3d_model("ply"))
        export_layout.addWidget(self.export_ply_btn, 1, 1)
        
        layout.addWidget(export_group)
        
        # Info display
        info_group = QGroupBox("Assembly Info")
        info_layout = QVBoxLayout(info_group)
        
        self.info_label = QLabel("No assembly generated")
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("QLabel { font-family: monospace; }")
        info_layout.addWidget(self.info_label)
        
        layout.addWidget(info_group)
        
        layout.addStretch()
        
        return panel
    
    def _create_visualization_panel(self) -> QWidget:
        """Create the 3D visualization panel."""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create PyVista widget with controls
        self.viz_widget = self.visualizer.create_qt_widget(panel)
        layout.addWidget(self.viz_widget)
        
        return panel
    
    def _connect_signals(self) -> None:
        """Connect all Qt signals."""
        # Visualizer signals
        self.visualizer.rendering_started.connect(self._on_rendering_started)
        self.visualizer.rendering_completed.connect(self._on_rendering_completed)
        self.visualizer.screenshot_taken.connect(self._on_screenshot_taken)
        self.visualizer.model_exported.connect(self._on_model_exported)
        self.visualizer.status_updated.connect(self._update_status)
        
        # Control signals
        self.lighting_preset_combo.currentTextChanged.connect(self._on_lighting_changed)
        self.material_type_combo.currentTextChanged.connect(self._on_material_changed)
        self.camera_preset_combo.currentTextChanged.connect(self._on_camera_changed)
        self.show_axes_checkbox.toggled.connect(self._on_show_axes_changed)
        self.metallic_slider.valueChanged.connect(self._on_material_property_changed)
        self.roughness_slider.valueChanged.connect(self._on_material_property_changed)
    
    # Public API Methods
    
    def set_configuration(self, config: Dict[str, Any]) -> None:
        """
        Set the stair configuration for visualization.
        
        Args:
            config: Stair configuration dictionary
        """
        self.current_config = config
        self.logger.info("Configuration set for visualization")
    
    def generate_visualization(self) -> None:
        """Generate and display the 3D stair visualization."""
        if not self.current_config:
            self._update_status("Error: No configuration set")
            self.error_occurred.emit("No configuration set")
            return
        
        self._generate_stair()
    
    def get_visualization_widget(self) -> QWidget:
        """Get the embedded PyVista visualization widget."""
        return self.viz_widget
    
    # Internal Methods
    
    def _generate_stair(self) -> None:
        """Generate stair assembly and visualize it."""
        try:
            self._update_status("Generating stair assembly...")
            self.progress_bar.setVisible(True)
            self.progress_bar.setRange(0, 0)  # Indeterminate progress
            
            # Generate assembly using orchestrator
            self.current_assembly = self.orchestrator.generate_complete_stair(self.current_config)
            
            # Get material mapping based on selection
            material_mapping = self._get_material_mapping()
            
            # Visualize in widget
            self.visualizer.visualize_stair_in_widget(self.current_assembly, material_mapping)
            
            # Update info display
            self._update_info_display()
            
            self.progress_bar.setVisible(False)
            self.visualization_ready.emit()
            
        except Exception as e:
            self.logger.error(f"Failed to generate stair: {e}")
            self._update_status(f"Error: {str(e)}")
            self.error_occurred.emit(str(e))
            self.progress_bar.setVisible(False)
    
    def _get_material_mapping(self) -> Dict[str, str]:
        """Get material mapping based on current selections."""
        material_type = self.material_type_combo.currentText()
        
        base_mapping = {
            "center_pole": "center_pole",
            "treads": "treads", 
            "handrail_*": "handrails",
            "picket_*": "pickets",
            "landing": "landing",
            "ibc_*": "compliance_good"
        }
        
        if material_type == "Brushed Aluminum":
            return base_mapping
        elif material_type == "Anodized Aluminum":
            return base_mapping
        elif material_type == "Painted Aluminum":
            for key in base_mapping:
                base_mapping[key] = "painted_aluminum"
            return base_mapping
        elif material_type == "Galvanized Steel":
            for key in base_mapping:
                if not key.startswith("ibc_"):
                    base_mapping[key] = "galvanized_steel"
            return base_mapping
        else:  # Custom
            return base_mapping
    
    def _update_info_display(self) -> None:
        """Update the assembly information display."""
        if self.current_assembly:
            info = self.orchestrator.get_assembly_info()
            info_text = f"Status: {info['status']}\\n"
            info_text += f"Components: {info['component_count']}\\n"
            info_text += f"Components:\\n"
            for component in info['components']:
                info_text += f"  - {component}\\n"
            
            self.info_label.setText(info_text)
        else:
            self.info_label.setText("No assembly generated")
    
    # Signal Handlers
    
    def _on_rendering_started(self) -> None:
        """Handle rendering started signal."""
        self._update_status("Rendering 3D visualization...")
    
    def _on_rendering_completed(self, success: bool) -> None:
        """Handle rendering completed signal."""
        if success:
            self._update_status("Visualization complete")
        else:
            self._update_status("Rendering failed")
    
    def _on_screenshot_taken(self, filename: str) -> None:
        """Handle screenshot taken signal."""
        self._update_status(f"Screenshot saved: {filename}")
        self.export_completed.emit(filename, "screenshot")
    
    def _on_model_exported(self, filename: str, format: str) -> None:
        """Handle model exported signal."""
        self._update_status(f"Model exported: {filename} ({format})")
        self.export_completed.emit(filename, format)
    
    def _on_lighting_changed(self, preset: str) -> None:
        """Handle lighting preset change."""
        if hasattr(self.visualizer, '_on_lighting_changed'):
            self.visualizer._on_lighting_changed(preset)
    
    def _on_material_changed(self, material_type: str) -> None:
        """Handle material type change."""
        if hasattr(self.visualizer, '_on_material_changed'):
            self.visualizer._on_material_changed(material_type)
    
    def _on_camera_changed(self, camera_preset: str) -> None:
        """Handle camera preset change."""
        if hasattr(self.visualizer, '_on_camera_changed'):
            self.visualizer._on_camera_changed(camera_preset)
    
    def _on_show_axes_changed(self, show: bool) -> None:
        """Handle show axes toggle."""
        # Implementation depends on PyVista plotter
        pass
    
    def _on_material_property_changed(self) -> None:
        """Handle material property slider changes."""
        # Update material properties based on slider values
        pass
    
    def _update_status(self, message: str) -> None:
        """Update status label."""
        self.status_label.setText(message)
        
        # Update color based on message content
        if "Error" in message or "Failed" in message:
            self.status_label.setStyleSheet("QLabel { color: red; font-weight: bold; }")
        elif "Complete" in message or "Ready" in message:
            self.status_label.setStyleSheet("QLabel { color: green; font-weight: bold; }")
        else:
            self.status_label.setStyleSheet("QLabel { color: blue; font-weight: bold; }")
    
    def _reset_camera(self) -> None:
        """Reset camera to default position."""
        if hasattr(self.visualizer, '_on_camera_changed'):
            self.visualizer._on_camera_changed("Isometric")
    
    def _take_screenshot(self) -> None:
        """Take a screenshot of the current view."""
        if hasattr(self.visualizer, '_take_screenshot'):
            self.visualizer._take_screenshot()
    
    def _export_3d_model(self, format: str) -> None:
        """Export 3D model in specified format."""
        if hasattr(self.visualizer, '_export_3d_model'):
            # Set the format and trigger export
            self.export_format = format
            self.visualizer._export_3d_model()
    
    def cleanup(self) -> None:
        """Clean up resources."""
        if self.visualizer:
            self.visualizer.cleanup()
        
        if self.orchestrator:
            self.orchestrator.cleanup()
        
        self.logger.info("UI Visualizer Widget cleaned up")
