"""
Viewer Controls Panel
Widget containing camera presets, material selection, lighting presets, and export buttons.
"""

from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                               QComboBox, QLabel, QGroupBox)
from PySide6.QtCore import Signal


class ViewerControlsPanel(QWidget):
    """
    Control panel for the 3D viewer.

    Contains camera preset buttons, material/lighting selection,
    and screenshot/export buttons.
    """

    # Signals
    camera_changed = Signal(str)  # Emits camera view name
    material_changed = Signal(str)  # Emits material name
    lighting_changed = Signal(str)  # Emits lighting preset name
    screenshot_requested = Signal()
    reset_camera_requested = Signal()

    def __init__(self, parent=None):
        """Initialize the viewer controls panel."""
        super().__init__(parent)

        self.setup_ui()

    def setup_ui(self):
        """Set up the control panel UI."""

        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # CAMERA CONTROLS
        camera_group = QGroupBox("Camera")
        camera_layout = QHBoxLayout()

        self.top_button = QPushButton("Top")
        self.top_button.setToolTip("View from top")
        self.top_button.clicked.connect(lambda: self.camera_changed.emit("top"))
        camera_layout.addWidget(self.top_button)

        self.front_button = QPushButton("Front")
        self.front_button.setToolTip("View from front")
        self.front_button.clicked.connect(lambda: self.camera_changed.emit("front"))
        camera_layout.addWidget(self.front_button)

        self.side_button = QPushButton("Side")
        self.side_button.setToolTip("View from side")
        self.side_button.clicked.connect(lambda: self.camera_changed.emit("side"))
        camera_layout.addWidget(self.side_button)

        self.iso_button = QPushButton("Iso")
        self.iso_button.setToolTip("Isometric view (default)")
        self.iso_button.clicked.connect(lambda: self.camera_changed.emit("isometric"))
        camera_layout.addWidget(self.iso_button)

        camera_group.setLayout(camera_layout)
        main_layout.addWidget(camera_group)

        # MATERIAL SELECTION
        material_group = QGroupBox("Material")
        material_layout = QHBoxLayout()

        self.material_combo = QComboBox()
        self.material_combo.addItems([
            "Brushed Aluminum",
            "Anodized",
            "Painted",
            "Galvanized Steel"
        ])
        self.material_combo.setToolTip("Select material finish")
        self.material_combo.currentTextChanged.connect(self.material_changed.emit)
        material_layout.addWidget(self.material_combo)

        material_group.setLayout(material_layout)
        main_layout.addWidget(material_group)

        # LIGHTING SELECTION
        lighting_group = QGroupBox("Lighting")
        lighting_layout = QHBoxLayout()

        self.lighting_combo = QComboBox()
        self.lighting_combo.addItems([
            "Studio",
            "Outdoor",
            "Presentation"
        ])
        self.lighting_combo.setToolTip("Select lighting preset")
        self.lighting_combo.currentTextChanged.connect(self.lighting_changed.emit)
        lighting_layout.addWidget(self.lighting_combo)

        lighting_group.setLayout(lighting_layout)
        main_layout.addWidget(lighting_group)

        # ACTION BUTTONS
        actions_group = QGroupBox("Actions")
        actions_layout = QHBoxLayout()

        self.screenshot_button = QPushButton("📷 Screenshot")
        self.screenshot_button.setToolTip("Save screenshot of current view")
        self.screenshot_button.clicked.connect(self.screenshot_requested.emit)
        actions_layout.addWidget(self.screenshot_button)

        self.reset_button = QPushButton("🔄 Reset Camera")
        self.reset_button.setToolTip("Reset camera to default isometric view")
        self.reset_button.clicked.connect(self.reset_camera_requested.emit)
        actions_layout.addWidget(self.reset_button)

        actions_group.setLayout(actions_layout)
        main_layout.addWidget(actions_group)

        # Add stretch to push everything to the left
        main_layout.addStretch()

    def reset_to_defaults(self):
        """Reset all controls to default values."""
        self.material_combo.setCurrentText("Brushed Aluminum")
        self.lighting_combo.setCurrentText("Studio")
        self.reset_camera_requested.emit()