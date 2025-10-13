"""
Viewer Controls Panel
Widget containing camera presets, material selection, lighting presets, and export buttons.
"""

import os
from PySide6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                               QComboBox, QLabel, QGroupBox, QCheckBox)
from PySide6.QtCore import Signal, QSize
from PySide6.QtGui import QIcon


class ViewerControlsPanel(QWidget):
    """
    Control panel for the 3D viewer.

    Contains camera preset buttons, material/lighting selection,
    and screenshot/export buttons.
    """

    # Signals
    view_changed = Signal(str)  # Emits view name
    material_changed = Signal(str)  # Emits material name
    lighting_changed = Signal(str)  # Emits lighting preset name
    screenshot_requested = Signal()
    reset_view_requested = Signal()
    wireframe_toggled = Signal(bool)  # Emits True for wireframe, False for solid
    background_color_changed = Signal(str)  # Emits color name
    mesh_color_changed = Signal(str)  # Emits color name

    def __init__(self, parent=None):
        """Initialize the viewer controls panel."""
        super().__init__(parent)

        # Get icons directory path
        self.icons_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "UI", "icons")

        self.setup_ui()

    def setup_ui(self):
        """Set up the control panel UI."""

        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # VIEW CONTROLS
        view_group = QGroupBox("View")
        view_layout = QHBoxLayout()

        # Set button size
        button_size = 32
        
        # Top view button
        self.top_button = QPushButton()
        top_icon = QIcon(os.path.join(self.icons_dir, "view_top.png"))
        self.top_button.setIcon(top_icon)
        self.top_button.setIconSize(QSize(button_size, button_size))
        self.top_button.setFixedSize(button_size + 4, button_size + 4)
        self.top_button.setToolTip("View from top")
        self.top_button.clicked.connect(lambda: self.view_changed.emit("top"))
        view_layout.addWidget(self.top_button)

        # Front view button
        self.front_button = QPushButton()
        front_icon = QIcon(os.path.join(self.icons_dir, "view_front.png"))
        self.front_button.setIcon(front_icon)
        self.front_button.setIconSize(QSize(button_size, button_size))
        self.front_button.setFixedSize(button_size + 4, button_size + 4)
        self.front_button.setToolTip("View from front")
        self.front_button.clicked.connect(lambda: self.view_changed.emit("front"))
        view_layout.addWidget(self.front_button)

        # Side view button
        self.side_button = QPushButton()
        side_icon = QIcon(os.path.join(self.icons_dir, "view_side.png"))
        self.side_button.setIcon(side_icon)
        self.side_button.setIconSize(QSize(button_size, button_size))
        self.side_button.setFixedSize(button_size + 4, button_size + 4)
        self.side_button.setToolTip("View from side")
        self.side_button.clicked.connect(lambda: self.view_changed.emit("side"))
        view_layout.addWidget(self.side_button)

        # Isometric view button
        self.iso_button = QPushButton()
        iso_icon = QIcon(os.path.join(self.icons_dir, "view_isometric.png"))
        self.iso_button.setIcon(iso_icon)
        self.iso_button.setIconSize(QSize(button_size, button_size))
        self.iso_button.setFixedSize(button_size + 4, button_size + 4)
        self.iso_button.setToolTip("Isometric view (default)")
        self.iso_button.clicked.connect(lambda: self.view_changed.emit("isometric"))
        view_layout.addWidget(self.iso_button)

        view_group.setLayout(view_layout)
        main_layout.addWidget(view_group)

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

        # VIEW OPTIONS
        options_group = QGroupBox("View Options")
        options_layout = QVBoxLayout()

        # Wireframe toggle
        self.wireframe_checkbox = QCheckBox("Wireframe Mode")
        self.wireframe_checkbox.setToolTip("Toggle wireframe rendering")
        self.wireframe_checkbox.stateChanged.connect(lambda state: self.wireframe_toggled.emit(state == 2))
        options_layout.addWidget(self.wireframe_checkbox)

        # Background color selection
        bg_color_layout = QHBoxLayout()
        bg_color_layout.addWidget(QLabel("Background:"))
        self.bg_color_combo = QComboBox()
        self.bg_color_combo.addItems([
            "Light Gray",
            "Dark Gray",
            "White",
            "Black",
            "Navy Blue",
            "Custom"
        ])
        self.bg_color_combo.setToolTip("Select viewer background color")
        self.bg_color_combo.currentTextChanged.connect(self._on_bg_color_changed)
        bg_color_layout.addWidget(self.bg_color_combo)
        options_layout.addLayout(bg_color_layout)

        # Mesh/Drawing color selection
        mesh_color_layout = QHBoxLayout()
        mesh_color_layout.addWidget(QLabel("Mesh Color:"))
        self.mesh_color_combo = QComboBox()
        self.mesh_color_combo.addItems([
            "Silver",
            "White",
            "Gray",
            "Gold",
            "Bronze",
            "Custom"
        ])
        self.mesh_color_combo.setToolTip("Select mesh/drawing color")
        self.mesh_color_combo.currentTextChanged.connect(self._on_mesh_color_changed)
        mesh_color_layout.addWidget(self.mesh_color_combo)
        options_layout.addLayout(mesh_color_layout)

        options_group.setLayout(options_layout)
        main_layout.addWidget(options_group)

        # ACTION BUTTONS
        actions_group = QGroupBox("Actions")
        actions_layout = QHBoxLayout()

        self.screenshot_button = QPushButton("📷 Screenshot")
        self.screenshot_button.setToolTip("Save screenshot of current view")
        self.screenshot_button.clicked.connect(self.screenshot_requested.emit)
        actions_layout.addWidget(self.screenshot_button)

        self.reset_button = QPushButton("🔄 Reset View")
        self.reset_button.setToolTip("Reset view to default isometric")
        self.reset_button.clicked.connect(self.reset_view_requested.emit)
        actions_layout.addWidget(self.reset_button)

        actions_group.setLayout(actions_layout)
        main_layout.addWidget(actions_group)

        # Add stretch to push everything to the left
        main_layout.addStretch()

    def _on_bg_color_changed(self, color_name: str):
        """Handle background color selection change."""
        # Map user-friendly names to actual color values
        color_map = {
            "Light Gray": "lightgray",
            "Dark Gray": "darkgray",
            "White": "white",
            "Black": "black",
            "Navy Blue": "#000080",
            "Custom": "lightgray"  # Default for now
        }

        actual_color = color_map.get(color_name, "lightgray")
        self.background_color_changed.emit(actual_color)

    def _on_mesh_color_changed(self, color_name: str):
        """Handle mesh color selection change."""
        # Map user-friendly names to actual color values
        color_map = {
            "Silver": "silver",
            "White": "white",
            "Gray": "gray",
            "Gold": "#FFD700",
            "Bronze": "#CD7F32",
            "Custom": "silver"  # Default for now
        }

        actual_color = color_map.get(color_name, "silver")
        self.mesh_color_changed.emit(actual_color)

    def reset_to_defaults(self):
        """Reset all controls to default values."""
        self.material_combo.setCurrentText("Brushed Aluminum")
        self.lighting_combo.setCurrentText("Studio")
        self.wireframe_checkbox.setChecked(True)  # Default to wireframe ON
        self.bg_color_combo.setCurrentText("Dark Gray")  # Default to dark gray
        self.mesh_color_combo.setCurrentText("White")  # Default to white wireframe
        self.reset_view_requested.emit()