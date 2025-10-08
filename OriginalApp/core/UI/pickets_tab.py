from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit, 
                               QCheckBox, QComboBox, QGroupBox, QRadioButton, QButtonGroup, QPushButton, QStackedWidget)
from PySide6.QtCore import Qt, Signal, QEvent
from PySide6.QtGui import QDoubleValidator

# Import the CenteredComboBox from ui_helpers
from .utils.ui_helpers import CenteredComboBox


class PicketsTab(QWidget):
    """Pickets tab component for the Spiral Stair UI."""
    
    # Signals for communicating with main UI
    parameters_changed = Signal()  # Emitted when any parameter changes
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("pickets_tab")  # For theme-specific styling

        # Store current parameter values to track changes on tab switch
        self.current_values = {
            'pickets_enabled': False,
            'quantity_per_tread': '',
            'adjustment': '',
            'diameter': '',
            'material': '',
            'continuous': False
        }

        self.setup_ui()
        self.connect_signals()

        # Initialize current values after UI setup
        self._update_current_values()
    
    def setup_ui(self):
        """Setup the Pickets tab UI with a static top bar and dynamic content area."""
        # Overall tab layout
        tab_layout = QVBoxLayout(self)
        tab_layout.setContentsMargins(15, 15, 15, 15)
        tab_layout.setSpacing(15)

        # --- 1. Static Top Group for main controls ---
        top_group = QGroupBox("Picket Control")
        top_layout = QHBoxLayout(top_group)

        # Enable Pickets checkbox (left)
        self.pickets_checkbox = QCheckBox("Enable Pickets")
        self.pickets_checkbox.setChecked(False)
        top_layout.addWidget(self.pickets_checkbox)

        top_layout.addStretch() # Stretch before the group

        # Style radio buttons (centered group)
        style_label = QLabel("Style:")
        self.vertical_style_radio = QRadioButton("Vertical")
        self.vertical_style_radio.setChecked(True) # Vertical is default
        self.horizontal_style_radio = QRadioButton("Horizontal")
        
        self.style_button_group = QButtonGroup()
        self.style_button_group.addButton(self.vertical_style_radio)
        self.style_button_group.addButton(self.horizontal_style_radio)

        top_layout.addWidget(style_label)
        top_layout.addWidget(self.vertical_style_radio)
        top_layout.addSpacing(75) # Add a fixed spacer for the gap
        top_layout.addWidget(self.horizontal_style_radio)

        top_layout.addStretch() # Stretch after the group
        tab_layout.addWidget(top_group)

        # --- 2. Stacked Widget for Dynamic Content ---
        self.stacked_widget = QStackedWidget()
        tab_layout.addWidget(self.stacked_widget)

        # --- 3. Create Vertical Pane ---
        self.vertical_pane = QWidget()
        main_vertical_layout = QVBoxLayout(self.vertical_pane)
        main_vertical_layout.setContentsMargins(0,0,0,0)

        # Top part of the form (Quantity)
        top_form_layout = QFormLayout()

        quantity_widget = QWidget()
        quantity_layout = QHBoxLayout(quantity_widget)
        quantity_layout.setContentsMargins(0, 0, 0, 0)
        quantity_layout.setSpacing(15)  # Increased spacing to spread horizontally
        auto_button = QPushButton("Reset/Auto")
        auto_button.setFixedWidth(100)  # Wider button for new text
        quantity_layout.addWidget(auto_button)
        quantity_layout.addStretch()
        top_form_layout.addRow("Adjust Quantity of Pickets per Tread:", quantity_widget)

        adj_widget = QWidget()
        adj_layout = QHBoxLayout(adj_widget)
        adj_layout.setContentsMargins(0, 0, 0, 0)
        adj_layout.setSpacing(15)  # Increased spacing for horizontal spread
        self.minus_btn = QPushButton("-1")
        self.zero_btn = QPushButton("0")
        self.plus_btn = QPushButton("+1")
        self.minus_btn.setFixedWidth(50)  # Slightly wider buttons
        self.zero_btn.setFixedWidth(50)
        self.plus_btn.setFixedWidth(50)
        adj_layout.addWidget(self.minus_btn)
        adj_layout.addWidget(self.zero_btn)
        adj_layout.addWidget(self.plus_btn)
        adj_layout.addStretch()
        top_form_layout.addRow("", adj_widget)
        
        main_vertical_layout.addLayout(top_form_layout)

        # Side-by-side groups for Settings and Profile
        side_by_side_layout = QHBoxLayout()
        
        settings_group = QGroupBox("Picket Settings")
        settings_layout = QFormLayout(settings_group)
        
        self.picket_position_combo = CenteredComboBox()
        self.picket_position_combo.addItems(["under_handrail", "outside_diameter", "custom_dimension"])
        self.picket_position_combo.setFixedWidth(120)
        settings_layout.addRow("Position:", self.picket_position_combo)

        self.picket_custom_edit = QLineEdit("0.0")
        self.picket_custom_edit.setAlignment(Qt.AlignCenter)
        self.picket_custom_edit.setFixedWidth(80)
        custom_spacing_validator = QDoubleValidator(0.1, 12.0, 2)
        custom_spacing_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.picket_custom_edit.setValidator(custom_spacing_validator)
        settings_layout.addRow("Custom Offset from Outside Diameter:", self.picket_custom_edit)
        
        side_by_side_layout.addWidget(settings_group)

        profile_group = QGroupBox("Picket Profile")
        profile_layout = QVBoxLayout(profile_group)

        round_widget = QWidget()
        round_layout = QHBoxLayout(round_widget)
        round_layout.setContentsMargins(0, 0, 0, 0)
        round_layout.setSpacing(5)
        self.round_radio = QRadioButton("Round")
        self.round_radio.setChecked(False)
        self.picket_diameter_edit = QLineEdit("0.75")
        self.picket_diameter_edit.setAlignment(Qt.AlignCenter)
        self.picket_diameter_edit.setFixedWidth(60)
        picket_diameter_validator = QDoubleValidator(0.25, 2.0, 2)
        picket_diameter_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.picket_diameter_edit.setValidator(picket_diameter_validator)
        diameter_label = QLabel("Diameter")
        round_layout.addWidget(self.round_radio)
        round_layout.addWidget(self.picket_diameter_edit)
        round_layout.addWidget(diameter_label)
        round_layout.addStretch()
        profile_layout.addWidget(round_widget)

        square_widget = QWidget()
        square_layout = QHBoxLayout(square_widget)
        square_layout.setContentsMargins(0, 0, 0, 0)
        square_layout.setSpacing(5)
        self.square_radio = QRadioButton("Square")
        self.square_radio.setChecked(True)
        self.picket_square_edit = QLineEdit("0.75")
        self.picket_square_edit.setAlignment(Qt.AlignCenter)
        self.picket_square_edit.setFixedWidth(60)
        picket_square_validator = QDoubleValidator(0.25, 2.0, 2)
        picket_square_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.picket_square_edit.setValidator(picket_square_validator)
        side_label = QLabel("Side")
        square_layout.addWidget(self.square_radio)
        square_layout.addWidget(self.picket_square_edit)
        square_layout.addWidget(side_label)
        square_layout.addStretch()
        profile_layout.addWidget(square_widget)

        other_widget = QWidget()
        other_layout = QHBoxLayout(other_widget)
        other_layout.setContentsMargins(0, 0, 0, 0)
        other_layout.setSpacing(5)
        self.other_radio = QRadioButton("Other (Custom):")
        self.picket_other_edit = QLineEdit("Custom specification")
        self.picket_other_edit.setFixedWidth(150)
        other_layout.addWidget(self.other_radio)
        other_layout.addWidget(self.picket_other_edit)
        other_layout.addStretch()
        profile_layout.addWidget(other_widget)

        self.picket_shape_group = QButtonGroup()
        self.picket_shape_group.addButton(self.round_radio, 0)
        self.picket_shape_group.addButton(self.square_radio, 1)
        self.picket_shape_group.addButton(self.other_radio, 2)

        side_by_side_layout.addWidget(profile_group)
        main_vertical_layout.addLayout(side_by_side_layout)
        main_vertical_layout.addStretch()

        self.stacked_widget.addWidget(self.vertical_pane)

        # --- 4. Create Horizontal Pane ---
        self.horizontal_pane = QWidget()
        horizontal_layout = QVBoxLayout(self.horizontal_pane)
        self.posts_group = QGroupBox("Structural Posts Configuration")
        posts_layout = QFormLayout(self.posts_group)
        posts_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignTop)
        posts_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        posts_layout.setVerticalSpacing(8)
        posts_layout.setHorizontalSpacing(10)

        self.posts_checkbox = QCheckBox("Enable Posts")
        self.posts_checkbox.setChecked(True)
        posts_layout.addRow(self.posts_checkbox)

        posts_layout.addRow(QLabel("Spacing:"))
        spacing_widget = QWidget()
        spacing_layout = QVBoxLayout(spacing_widget)
        spacing_layout.setContentsMargins(0, 0, 0, 0)
        spacing_layout.setSpacing(5)
        self.every_tread_radio = QRadioButton("Every tread")
        self.every_2nd_radio = QRadioButton("Every 2nd")
        self.every_3rd_radio = QRadioButton("Every 3rd")
        self.every_tread_radio.setChecked(True)
        spacing_layout.addWidget(self.every_tread_radio)
        spacing_layout.addWidget(self.every_2nd_radio)
        spacing_layout.addWidget(self.every_3rd_radio)
        self.post_spacing_group = QButtonGroup()
        self.post_spacing_group.addButton(self.every_tread_radio, 0)
        self.post_spacing_group.addButton(self.every_2nd_radio, 1)
        self.post_spacing_group.addButton(self.every_3rd_radio, 2)
        posts_layout.addRow("", spacing_widget)

        self.post_diameter_edit = QLineEdit("2.0")
        self.post_diameter_edit.setAlignment(Qt.AlignCenter)
        self.post_diameter_edit.setFixedWidth(80)
        post_diameter_validator = QDoubleValidator(0.25, 2.0, 2)
        post_diameter_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.post_diameter_edit.setValidator(post_diameter_validator)
        posts_layout.addRow("Diameter (inches):", self.post_diameter_edit)

        self.post_material_combo = CenteredComboBox()
        self.post_material_combo.addItems(["aluminum", "steel", "wood", "composite"])
        self.post_material_combo.setFixedWidth(120)
        posts_layout.addRow("Material:", self.post_material_combo)

        self.post_position_combo = CenteredComboBox()
        self.post_position_combo.addItems(["outer_edge", "inner_edge", "center"])
        self.post_position_combo.setFixedWidth(120)
        posts_layout.addRow("Position:", self.post_position_combo)

        horizontal_layout.addWidget(self.posts_group)
        self.stacked_widget.addWidget(self.horizontal_pane)

        # --- 5. Bottom IBC Compliance Box ---
        ibc_group = QGroupBox("IBC Compliance - Picket Spacing")
        ibc_group.setMinimumHeight(100)
        ibc_layout = QVBoxLayout(ibc_group)
        ibc_layout.setContentsMargins(10, 10, 10, 10)
        self.picket_ibc_label = QLabel("⚠ Vertical picket spacing: 18.10\" exceeds 4\" IBC limit. Need 3 more per tread (57 total)")
        self.picket_ibc_label.setObjectName("pickets_ibc_warning")  # For theme-specific styling
        self.picket_ibc_label.setWordWrap(True)
        ibc_layout.addWidget(self.picket_ibc_label)

        # Add the note that was removed during refactoring
        self.ibc_note = QLabel("Note: IBC requires picket gap spacing ≤ 4.0 inches (sphere rule)")
        self.ibc_note.setWordWrap(True)
        self.ibc_note.setAlignment(Qt.AlignCenter)
        self.ibc_note.setObjectName("pickets_ibc_note")  # For theme-specific styling
        ibc_layout.addWidget(self.ibc_note)

        tab_layout.addWidget(ibc_group)

        # Add a stretch to keep the IBC box at the bottom
        tab_layout.addStretch(1)
    
    def connect_signals(self):
        """Connect all input field signals to change notification."""
        # Picket configuration
        self.pickets_checkbox.stateChanged.connect(lambda: self.parameters_changed.emit())
        self.style_button_group.buttonClicked.connect(self.update_style_view)
        self.style_button_group.buttonClicked.connect(lambda: self.parameters_changed.emit())
        self.picket_position_combo.currentTextChanged.connect(self.parameters_changed.emit)
        self.picket_custom_edit.textChanged.connect(self.parameters_changed.emit)
        # Picket shape radio buttons
        self.picket_shape_group.buttonClicked.connect(lambda: self.parameters_changed.emit())
        self.picket_diameter_edit.textChanged.connect(self.parameters_changed.emit)
        self.picket_square_edit.textChanged.connect(self.parameters_changed.emit)
        self.picket_other_edit.textChanged.connect(self.parameters_changed.emit)
        
        # Adjustment buttons
        self.minus_btn.clicked.connect(self.parameters_changed.emit)
        self.zero_btn.clicked.connect(self.parameters_changed.emit)
        self.plus_btn.clicked.connect(self.parameters_changed.emit)
        
        # Posts configuration
        self.posts_checkbox.stateChanged.connect(lambda: self.parameters_changed.emit())
        self.post_spacing_group.buttonClicked.connect(lambda: self.parameters_changed.emit())
        self.post_diameter_edit.textChanged.connect(self.parameters_changed.emit)
        self.post_material_combo.currentTextChanged.connect(self.parameters_changed.emit)
        self.post_position_combo.currentTextChanged.connect(self.parameters_changed.emit)
    
    def update_style_view(self, button):
        """Switches the view in the QStackedWidget based on the selected style."""
        if button.text() == "Vertical":
            self.stacked_widget.setCurrentWidget(self.vertical_pane)
        else: # Horizontal
            self.stacked_widget.setCurrentWidget(self.horizontal_pane)


    def get_configuration(self):
        """Extract configuration from UI inputs."""
        try:
            is_horizontal = self.horizontal_style_radio.isChecked()

            # Get base picket configuration from the vertical pane's widgets
            picket_config = {
                "enabled": self.pickets_checkbox.isChecked(),
                "style": "horizontal" if is_horizontal else "vertical",
                "position": self.picket_position_combo.currentText()
            }

            if self.picket_position_combo.currentText() == "custom_dimension":
                try:
                    picket_config["custom_dimension"] = float(self.picket_custom_edit.text())
                except ValueError:
                    picket_config["custom_dimension"] = 0.0

            if self.round_radio.isChecked():
                picket_config["cross_section"] = "round"
                try:
                    picket_config["diameter"] = float(self.picket_diameter_edit.text())
                except ValueError:
                    picket_config["diameter"] = 0.75
            elif self.square_radio.isChecked():
                picket_config["cross_section"] = "square"
                try:
                    picket_config["side_length"] = float(self.picket_square_edit.text())
                except ValueError:
                    picket_config["side_length"] = 0.75
            else:
                picket_config["cross_section"] = "custom"
                picket_config["custom_specification"] = self.picket_other_edit.text()

            # Get posts configuration from the horizontal pane's widgets
            posts_config = {
                "enabled": self.posts_checkbox.isChecked() and is_horizontal,
                "diameter": 2.0,
                "material": self.post_material_combo.currentText(),
                "position": self.post_position_combo.currentText(),
                "spacing": 1
            }

            if is_horizontal:
                try:
                    posts_config["diameter"] = float(self.post_diameter_edit.text())
                except ValueError:
                    posts_config["diameter"] = 2.0

                if self.every_tread_radio.isChecked():
                    posts_config["spacing"] = 1
                elif self.every_2nd_radio.isChecked():
                    posts_config["spacing"] = 2
                else:
                    posts_config["spacing"] = 3

            # CRITICAL FIX: Return the correct config key based on selected style
            # The orchestrator expects separate keys for horizontal vs vertical pickets
            if is_horizontal:
                return {
                    "horizontal_picket_configuration": picket_config,
                    "post_configuration": posts_config,
                    "vertical_picket_configuration": {"enabled": False}  # Explicitly disable vertical
                }
            else:
                return {
                    "vertical_picket_configuration": picket_config,
                    "post_configuration": posts_config,
                    "horizontal_picket_configuration": {"enabled": False}  # Explicitly disable horizontal
                }

        except Exception as e:
            raise ValueError(f"Error extracting pickets configuration: {str(e)}")
    
    def reset_to_defaults(self):
        """Reset all controls to their default values."""
        # Reset top-level controls
        self.pickets_checkbox.setChecked(False)
        self.vertical_style_radio.setChecked(True)
        
        # Reset vertical pane controls
        self.picket_position_combo.setCurrentIndex(0)
        self.picket_custom_edit.setText("0.0")
        self.round_radio.setChecked(False)
        self.square_radio.setChecked(True)
        self.picket_diameter_edit.setText("0.75")
        self.picket_square_edit.setText("0.75")
        self.picket_other_edit.setText("Custom specification")
        
        # Reset horizontal pane (posts) controls
        self.posts_checkbox.setChecked(True)
        self.every_tread_radio.setChecked(True)
        self.post_diameter_edit.setText("2.0")
        self.post_material_combo.setCurrentIndex(0)
        self.post_position_combo.setCurrentIndex(0)
        
        # Set the view back to the vertical pane
        self.stacked_widget.setCurrentWidget(self.vertical_pane)

    def _update_current_values(self):
        """Update stored current values for change tracking."""
        is_horizontal = self.horizontal_style_radio.isChecked()
        self.current_values['pickets_enabled'] = self.pickets_checkbox.isChecked()
        self.current_values['style'] = "horizontal" if is_horizontal else "vertical"
        self.current_values['position'] = self.picket_position_combo.currentText()
        self.current_values['cross_section'] = self._get_cross_section()
        self.current_values['posts_enabled'] = self.posts_checkbox.isChecked() and is_horizontal

    def _get_cross_section(self):
        """Get the current cross section selection."""
        if self.round_radio.isChecked():
            return f"Round - {self.picket_diameter_edit.text()}\""
        elif self.square_radio.isChecked():
            return f"Square - {self.picket_square_edit.text()}\""
        else:
            return f"Other - {self.picket_other_edit.text()}"

    def _log_parameter_change(self, message):
        """Helper method to log parameter changes to both terminal and Advanced Settings."""
        print(message)
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            if AdvancedSettingsTab._instance:
                AdvancedSettingsTab._instance.add_system_log(message, "PARAMETER")
        except (ImportError, AttributeError):
            pass

    def report_parameter_changes(self):
        """Report what parameters have changed since last check. Called on tab change."""
        # Get current values
        is_horizontal = self.horizontal_style_radio.isChecked()
        new_pickets_enabled = self.pickets_checkbox.isChecked()
        new_style = "horizontal" if is_horizontal else "vertical"
        new_position = self.picket_position_combo.currentText()
        new_cross_section = self._get_cross_section()
        new_posts_enabled = self.posts_checkbox.isChecked() and is_horizontal

        # Check for changes and report them
        if new_pickets_enabled != self.current_values['pickets_enabled']:
            status = "enabled" if new_pickets_enabled else "disabled"
            self._log_parameter_change(f"Pickets {status}")

        if new_style != self.current_values['style']:
            self._log_parameter_change(f"Picket style changed to {new_style}")

        if new_position != self.current_values['position']:
            self._log_parameter_change(f"Picket position changed to {new_position}")

        if new_cross_section != self.current_values['cross_section']:
            self._log_parameter_change(f"Picket cross section changed to {new_cross_section}")

        if new_posts_enabled != self.current_values['posts_enabled']:
            status = "enabled" if new_posts_enabled else "disabled"
            self._log_parameter_change(f"Structural posts {status}")

        # Update stored values for next comparison
        self._update_current_values()

    