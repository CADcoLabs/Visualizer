import os
import configparser
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLabel, QLineEdit,
    QCheckBox, QComboBox, QGroupBox, QRadioButton, QButtonGroup, QTextEdit, QPushButton
)
from PySide6.QtCore import Qt, Signal, QEvent

from modules.ibc_compliance_module import IBCComplianceModule
from .utils import ParameterValidator, UIHelpers, ExtensionValidator, STATUS_COLORS, STATUS_TEXT, VALIDATION_RANGES, DEFAULT_PARAMETERS, DEFAULT_COMPONENT_STATES, STYLES, LAYOUT_SPACING, WIDGET_DIMENSIONS, DEFAULT_CENTER_POLE_SIZES
from .utils.custom_tooltip_manager import tooltip_manager
from modules.components.ibc_display_widget import IBCDisplayWidget
from .utils.ui_helpers import CenteredComboBox






class BasicParametersTab(QWidget):
    """Basic Parameters tab component for the Spiral Stair UI."""
    
    # Signals for communicating with main UI
    parameters_changed = Signal()  # Emitted when any parameter changes
    component_visibility_changed = Signal()  # Emitted when component checkboxes change (always triggers update)
    reset_all_defaults = Signal()  # Emitted when reset all defaults is requested
    
    def __init__(self, parent=None):
        super().__init__(parent)

        # Load center pole sizes from ini file
        self.center_pole_sizes = self.load_center_pole_sizes()

        # Store current parameter values to track changes on tab switch
        self.current_values = {
            'height': DEFAULT_PARAMETERS['height'],
            'diameter': DEFAULT_PARAMETERS['outside_diameter'],
            'rotation': DEFAULT_PARAMETERS['rotation'],
            'direction': '',
            'center_pole': '',
            'extension_enabled': False,
            'extension_value': DEFAULT_PARAMETERS['extension_value'],
            'center_pole_component': DEFAULT_COMPONENT_STATES['center_pole_enabled'],
            'treads_component': DEFAULT_COMPONENT_STATES['treads_enabled'],
            'top_landing_component': DEFAULT_COMPONENT_STATES['landings_enabled'],
            'mid_landing_component': DEFAULT_COMPONENT_STATES['mid_landing_enabled'],
            'handrail_component': True,
            'pickets_component': True,
            'mid_landing_position': DEFAULT_PARAMETERS['mid_landing_position']
        }

        self.setup_ui()
        self.connect_signals()

        # Initialize current values after UI setup
        self._update_current_values()
    
    def log_parameter_change(self, parameter_name, old_value, new_value):
        """Log parameter changes to Advanced Settings if available."""
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            if old_value != new_value:
                AdvancedSettingsTab.log_system_event(
                    f"{parameter_name}: '{old_value}' → '{new_value}'", "PARAMETER"
                )
        except ImportError:
            pass  # Advanced settings tab not available
    
    def load_center_pole_sizes(self):
        """Load center pole sizes from ini file."""
        sizes = {}
        config_path = os.path.join(
            os.path.dirname(__file__), 'center_pole_sizes.ini'
        )

        if os.path.exists(config_path):
            config = configparser.ConfigParser()
            # Preserve case sensitivity
            config.optionxform = lambda optionstr: optionstr
            config.read(config_path)

            if 'CENTER_POLE_SIZES' in config:
                for display_name, value in config['CENTER_POLE_SIZES'].items():
                    if display_name.startswith('#'):
                        continue
                    try:
                        sizes[display_name] = float(value)
                    except ValueError:
                        continue

        return sizes or DEFAULT_CENTER_POLE_SIZES
    
    def setup_ui(self):
        """Setup the Basic Parameters tab UI."""
        # Main tab layout with vertical centering
        tab_layout = QVBoxLayout(self)
        tab_layout.addStretch(1)  # Top stretch
        
        # Main container for horizontal centering
        main_container = QHBoxLayout()
        tab_layout.addLayout(main_container)
        main_container.addStretch(1)  # Left stretch
        
        # Centered content layout
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        # Left: Basic Parameters group
        basic_group = self._create_basic_group()
        content_layout.addWidget(basic_group)
        
        # Right: Components group
        components_group = self._create_components_group()
        content_layout.addWidget(components_group)
        
        main_container.addLayout(content_layout)
        main_container.addStretch(1)  # Right stretch
        
        # Spacing before IBC textbox
        tab_layout.addSpacing(10)
        
        # IBC Compliance group box
        ibc_group = QGroupBox("IBC Compliance")
        ibc_group_layout = QVBoxLayout()
        ibc_group_layout.setContentsMargins(8, 8, 8, 8)  # Reduced padding

        self.ibc_textbox = IBCDisplayWidget()
        self.ibc_textbox.setPlaceholderText(
            "IBC Compliance monitoring results will appear here..."
        )
        self.ibc_textbox.setMaximumHeight(WIDGET_DIMENSIONS['text_edit']['ibc_max_height'])
        self.ibc_textbox.setMinimumHeight(WIDGET_DIMENSIONS['text_edit']['ibc_min_height'])
        self.ibc_textbox.setMinimumWidth(WIDGET_DIMENSIONS['text_edit']['ibc_min_width'])
        # Apply object name to allow theme-specific styling
        self.ibc_textbox.setObjectName("ibc_compliance_textbox")

        ibc_group_layout.addWidget(self.ibc_textbox)
        ibc_group.setLayout(ibc_group_layout)

        # Center the IBC group horizontally
        ibc_container = QHBoxLayout()
        tab_layout.addLayout(ibc_container)
        ibc_container.addStretch(1)
        ibc_container.addWidget(ibc_group)
        ibc_container.addStretch(1)
        
        tab_layout.addStretch(1)  # Bottom stretch
    
    def _create_basic_group(self):
        """Create the User Inputs group box."""
        group = QGroupBox("User Inputs")
        group_layout = QVBoxLayout()
        group_layout.setContentsMargins(15, 22, 15, 22)
        
        # Form layout for inputs
        form_layout = QFormLayout()
        form_layout.setSpacing(8)
        
        # Outside Diameter
        self.outside_diameter_edit = UIHelpers.create_centered_line_edit(DEFAULT_PARAMETERS['outside_diameter'])
        self.outside_diameter_edit.setValidator(ParameterValidator.create_diameter_validator())
        form_layout.addRow("Outside Diameter (inches):", self.outside_diameter_edit)

        # Height
        self.height_edit = UIHelpers.create_centered_line_edit(DEFAULT_PARAMETERS['height'])
        self.height_edit.setValidator(ParameterValidator.create_height_validator())
        # Apply tooltip to the height input field
        tooltip_manager.set_ui_tooltip(self.height_edit, 'overall_height')
        if not self.height_edit.toolTip():  # Fallback if not found in config
            self.height_edit.setToolTip("Finished floor-to-finished floor dimension")

        # Create label with tooltip for overall height
        self.height_label = QLabel("Overall Height (inches):")
        tooltip_manager.set_ui_tooltip(self.height_label, 'overall_height_label')
        if not self.height_label.toolTip():  # Fallback if not found in config
            self.height_label.setToolTip("Finished floor-to-finished floor dimension")
        form_layout.addRow(self.height_label, self.height_edit)

        # Rotation
        self.rotation_edit = UIHelpers.create_centered_line_edit(DEFAULT_PARAMETERS['rotation'])
        self.rotation_edit.setValidator(ParameterValidator.create_rotation_validator())
        form_layout.addRow("Total Rotation (degrees):", self.rotation_edit)
        
        # Add spacing between user inputs and direction
        UIHelpers.add_spacer(form_layout, LAYOUT_SPACING['medium'])

        # Direction
        direction_layout, self.direction_group = UIHelpers.create_direction_radio_buttons()
        form_layout.addRow("Rotation Direction:", direction_layout)

        # Add spacing between direction and center pole config
        UIHelpers.add_spacer(form_layout, LAYOUT_SPACING['medium'])
        
        group_layout.addLayout(form_layout)
        
        # Center pole section
        pole_group = QGroupBox("Center Pole Configuration")
        pole_layout = QFormLayout()
        pole_layout.setContentsMargins(10, 8, 10, 8)
        
        # Center pole diameter combo box
        self.center_pole_combo = CenteredComboBox()
        UIHelpers.setup_combo_box(self.center_pole_combo, self.center_pole_sizes, DEFAULT_PARAMETERS['center_pole_diameter'])

        pole_layout.addRow("Center Pole Diameter (inches):", self.center_pole_combo)

        # Add spacing between the two fields
        UIHelpers.add_spacer(pole_layout, LAYOUT_SPACING['small'])

        # Extension checkbox and field
        extension_layout, self.center_pole_extension_checkbox, self.center_pole_extension_edit = UIHelpers.create_extension_layout()
        self.center_pole_extension_edit.setValidator(ExtensionValidator())
        pole_layout.addRow(extension_layout)
        
        pole_group.setLayout(pole_layout)
        group_layout.addWidget(pole_group)
        
        # Add spacing before status
        group_layout.addSpacing(LAYOUT_SPACING['extra_large'])

        # Status layout with "STATUS:" label and colored status value
        status_layout, self.basic_status_label = UIHelpers.create_status_layout(
            STATUS_TEXT['valid'], STATUS_COLORS['valid']
        )
        self.status_title_label = status_layout.itemAt(0).widget()
        group_layout.addLayout(status_layout)
        
        group_layout.addStretch()
        group.setLayout(group_layout)
        return group
    
    def _create_components_group(self):
        """Create the Component Visibility group box."""
        group = QGroupBox("Component Visibility")
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 10, 15, 10)

        # Add spacing above Center Pole checkbox
        layout.addSpacing(11)  # 0.375" spacing above Center Pole (0.25" + 0.125")

        # Component checkboxes
        self.center_pole_checkbox = QCheckBox("Center Pole")
        self.center_pole_checkbox.setChecked(True)
        layout.addWidget(self.center_pole_checkbox)
        layout.addSpacing(3)  # Small spacing after Center Pole

        self.treads_checkbox = QCheckBox("Treads")
        self.treads_checkbox.setChecked(True)
        layout.addWidget(self.treads_checkbox)
        layout.addSpacing(3)  # Small spacing after Treads

        self.top_landing_checkbox = QCheckBox("Top Landing")
        self.top_landing_checkbox.setChecked(True)
        layout.addWidget(self.top_landing_checkbox)
        layout.addSpacing(3)  # Small spacing after Top Landing

        self.mid_landing_checkbox = QCheckBox("Mid Landing")
        self.mid_landing_checkbox.setChecked(False)
        # Apply tooltip from configuration
        tooltip_manager.set_ui_tooltip(self.mid_landing_checkbox, 'mid_landing_checkbox')
        if not self.mid_landing_checkbox.toolTip():  # Fallback if not found in config
            self.mid_landing_checkbox.setToolTip("Mid-landings are not required until the overall height exceeds 151\".")
        layout.addWidget(self.mid_landing_checkbox)
        layout.addSpacing(3)  # Small spacing after Mid Landing

        self.handrail_checkbox = QCheckBox("Handrail")
        self.handrail_checkbox.setChecked(True)
        self.handrail_checkbox.setToolTip("Enable handrail system (standard and mid-landing sections)")
        layout.addWidget(self.handrail_checkbox)
        layout.addSpacing(3)  # Small spacing after Handrail

        self.pickets_checkbox = QCheckBox("Pickets")
        self.pickets_checkbox.setChecked(True)
        self.pickets_checkbox.setToolTip("Enable picket system (vertical and horizontal pickets)")
        layout.addWidget(self.pickets_checkbox)
        layout.addSpacing(3)  # Small spacing after Pickets
        
        # Mid-landing position configuration
        mid_landing_config_layout = QFormLayout()
        self.mid_landing_position_label = QLabel("Mid-Landing Position:")
        self.mid_landing_position_edit = UIHelpers.create_centered_line_edit(DEFAULT_PARAMETERS['mid_landing_position'])
        self.mid_landing_position_edit.setValidator(ParameterValidator.create_mid_landing_validator())
        self.mid_landing_position_label.setEnabled(False)
        self.mid_landing_position_edit.setEnabled(False)
        
        mid_landing_config_layout.addRow(
            self.mid_landing_position_label, 
            self.mid_landing_position_edit
        )
        
        layout.addLayout(mid_landing_config_layout)

        # Add stretch to push Reset button to the bottom
        layout.addStretch()

        # Reset All Defaults button - centered horizontally at very bottom
        reset_button_layout, self.reset_all_defaults_btn = UIHelpers.create_reset_button_layout()
        layout.addLayout(reset_button_layout)
        
        group.setLayout(layout)
        return group
    
    def connect_signals(self):
        """Connect all signals to their handlers."""
        # Basic parameters
        self.height_edit.textChanged.connect(self.validate_basic_parameters)
        self.height_edit.textChanged.connect(self.on_height_changed)
        
        self.outside_diameter_edit.textChanged.connect(
            self.validate_basic_parameters
        )
        self.outside_diameter_edit.textChanged.connect(self.on_diameter_changed)
        
        self.rotation_edit.textChanged.connect(self.validate_basic_parameters)
        self.rotation_edit.textChanged.connect(self.on_rotation_changed)
        
        self.direction_group.buttonClicked.connect(self.on_direction_changed)
        
        # Center pole
        self.center_pole_combo.currentTextChanged.connect(
            self.validate_basic_parameters
        )
        self.center_pole_combo.currentTextChanged.connect(
            self.on_center_pole_changed
        )
        
        self.center_pole_extension_checkbox.stateChanged.connect(
            self._on_extension_changed
        )
        self.center_pole_extension_checkbox.stateChanged.connect(
            self.on_extension_checkbox_changed
        )
        
        self.center_pole_extension_edit.textChanged.connect(
            self.validate_basic_parameters
        )
        self.center_pole_extension_edit.textChanged.connect(
            self.on_extension_value_changed
        )
        
        # Components
        self.center_pole_checkbox.stateChanged.connect(self.on_center_pole_component_changed)
        self.treads_checkbox.stateChanged.connect(self.on_treads_component_changed)
        self.top_landing_checkbox.stateChanged.connect(self.on_top_landing_component_changed)

        self.mid_landing_checkbox.stateChanged.connect(
            self._on_mid_landing_changed
        )
        self.mid_landing_checkbox.stateChanged.connect(
            self.on_mid_landing_component_changed
        )

        self.handrail_checkbox.stateChanged.connect(self.on_handrail_component_changed)
        self.pickets_checkbox.stateChanged.connect(self.on_pickets_component_changed)

        self.mid_landing_position_edit.textChanged.connect(self.on_mid_landing_position_changed)

        # Reset button
        self.reset_all_defaults_btn.clicked.connect(
            lambda: self.reset_all_defaults.emit()
        )
    
    def on_center_pole_changed(self):
        """Handle center pole dropdown changes with logging."""
        selected_text = self.center_pole_combo.currentText()
        selected_data = self.center_pole_combo.currentData()

        print(f"Center Pole changed to {selected_text}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Center Pole changed to: {selected_text} ({selected_data}\")", "PARAMETER"
            )
        except ImportError:
            pass

        # Emit parameter changed signal
        self.parameters_changed.emit()
    
    def on_height_changed(self):
        """Handle height changes."""
        self.parameters_changed.emit()
    
    def on_diameter_changed(self):
        """Handle outside diameter changes."""
        self.parameters_changed.emit()
    
    def on_rotation_changed(self):
        """Handle rotation changes."""
        self.parameters_changed.emit()

    def on_direction_changed(self):
        """Handle rotation direction changes with logging."""
        direction = "Clockwise" if self.direction_group.checkedId() == 1 else "Counter-Clockwise"
        print(f"Rotation Direction changed to {direction}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Rotation Direction changed to: {direction}", "PARAMETER"
            )
        except ImportError:
            pass
        self.parameters_changed.emit()

    def on_extension_checkbox_changed(self):
        """Handle center pole extension checkbox changes with logging."""
        enabled = self.center_pole_extension_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Center Pole Extension {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Center Pole Extension {status}", "PARAMETER"
            )
        except ImportError:
            pass
        self.parameters_changed.emit()

    def on_extension_value_changed(self):
        """Handle center pole extension value changes."""
        self.parameters_changed.emit()

    def on_center_pole_component_changed(self):
        """Handle center pole component checkbox changes with logging."""
        enabled = self.center_pole_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Center Pole component {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Center Pole component {status}", "PARAMETER"
            )
        except ImportError:
            pass
        # Only emit component_visibility_changed (not parameters_changed) to avoid double generation
        self.component_visibility_changed.emit()  # Always trigger immediate update

    def on_treads_component_changed(self):
        """Handle treads component checkbox changes with logging."""
        enabled = self.treads_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Treads component {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Treads component {status}", "PARAMETER"
            )
        except ImportError:
            pass
        # Only emit component_visibility_changed (not parameters_changed) to avoid double generation
        self.component_visibility_changed.emit()  # Always trigger immediate update

    def on_top_landing_component_changed(self):
        """Handle top landing component checkbox changes with logging."""
        enabled = self.top_landing_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Top Landing component {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Top Landing component {status}", "PARAMETER"
            )
        except ImportError:
            pass
        # Only emit component_visibility_changed (not parameters_changed) to avoid double generation
        self.component_visibility_changed.emit()  # Always trigger immediate update

    def on_mid_landing_component_changed(self):
        """Handle mid landing component checkbox changes with logging."""
        enabled = self.mid_landing_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Mid Landing component {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Mid Landing component {status}", "PARAMETER"
            )
        except ImportError:
            pass
        # Only emit component_visibility_changed (not parameters_changed) to avoid double generation
        self.component_visibility_changed.emit()  # Always trigger immediate update

    def on_handrail_component_changed(self):
        """Handle handrail component checkbox changes with logging."""
        enabled = self.handrail_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Handrail component {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Handrail component {status}", "PARAMETER"
            )
        except ImportError:
            pass
        # Only emit component_visibility_changed (not parameters_changed) to avoid double generation
        self.component_visibility_changed.emit()  # Always trigger immediate update

    def on_pickets_component_changed(self):
        """Handle pickets component checkbox changes with logging."""
        enabled = self.pickets_checkbox.isChecked()
        status = "enabled" if enabled else "disabled"
        print(f"Pickets component {status}")
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            AdvancedSettingsTab.log_system_event(
                f"Pickets component {status}", "PARAMETER"
            )
        except ImportError:
            pass
        # Only emit component_visibility_changed (not parameters_changed) to avoid double generation
        self.component_visibility_changed.emit()  # Always trigger immediate update

    def on_mid_landing_position_changed(self):
        """Handle mid landing position changes."""
        self.parameters_changed.emit()

    def _update_current_values(self):
        """Update stored current values for change tracking."""
        self.current_values['height'] = self.height_edit.text()
        self.current_values['diameter'] = self.outside_diameter_edit.text()
        self.current_values['rotation'] = self.rotation_edit.text()
        self.current_values['direction'] = "Clockwise" if self.direction_group.checkedId() == 1 else "Counter-Clockwise"
        self.current_values['center_pole'] = self.center_pole_combo.currentText()
        self.current_values['extension_enabled'] = self.center_pole_extension_checkbox.isChecked()
        self.current_values['extension_value'] = self.center_pole_extension_edit.text()
        self.current_values['center_pole_component'] = self.center_pole_checkbox.isChecked()
        self.current_values['treads_component'] = self.treads_checkbox.isChecked()
        self.current_values['top_landing_component'] = self.top_landing_checkbox.isChecked()
        self.current_values['mid_landing_component'] = self.mid_landing_checkbox.isChecked()
        self.current_values['handrail_component'] = self.handrail_checkbox.isChecked()
        self.current_values['pickets_component'] = self.pickets_checkbox.isChecked()
        self.current_values['mid_landing_position'] = self.mid_landing_position_edit.text()

    def report_parameter_changes(self):
        """Report what parameters have changed since last check. Called on tab change."""
        # Get current values
        new_height = self.height_edit.text()
        new_diameter = self.outside_diameter_edit.text()
        new_rotation = self.rotation_edit.text()
        new_direction = "Clockwise" if self.direction_group.checkedId() == 1 else "Counter-Clockwise"
        new_center_pole = self.center_pole_combo.currentText()
        new_extension_enabled = self.center_pole_extension_checkbox.isChecked()
        new_extension_value = self.center_pole_extension_edit.text()
        new_center_pole_component = self.center_pole_checkbox.isChecked()
        new_treads_component = self.treads_checkbox.isChecked()
        new_top_landing_component = self.top_landing_checkbox.isChecked()
        new_mid_landing_component = self.mid_landing_checkbox.isChecked()
        new_handrail_component = self.handrail_checkbox.isChecked()
        new_pickets_component = self.pickets_checkbox.isChecked()
        new_mid_landing_position = self.mid_landing_position_edit.text()

        # Check for changes and report them
        if new_height != self.current_values['height']:
            self._log_parameter_change(f"Overall Height changed to {new_height}\"")

        if new_diameter != self.current_values['diameter']:
            self._log_parameter_change(f"Outside Diameter changed to {new_diameter}\"")

        if new_rotation != self.current_values['rotation']:
            self._log_parameter_change(f"Total Rotation changed to {new_rotation}°")

        if new_direction != self.current_values['direction']:
            self._log_parameter_change(f"Rotation Direction changed to {new_direction}")

        if new_center_pole != self.current_values['center_pole']:
            self._log_parameter_change(f"Center Pole changed to {new_center_pole}")

        if new_extension_enabled != self.current_values['extension_enabled']:
            status = "enabled" if new_extension_enabled else "disabled"
            self._log_parameter_change(f"Center Pole Extension {status}")

        if new_extension_enabled and new_extension_value != self.current_values['extension_value']:
            self._log_parameter_change(f"Center Pole Extension changed to {new_extension_value}\"")

        if new_center_pole_component != self.current_values['center_pole_component']:
            status = "enabled" if new_center_pole_component else "disabled"
            self._log_parameter_change(f"Center Pole component {status}")

        if new_treads_component != self.current_values['treads_component']:
            status = "enabled" if new_treads_component else "disabled"
            self._log_parameter_change(f"Treads component {status}")

        if new_top_landing_component != self.current_values['top_landing_component']:
            status = "enabled" if new_top_landing_component else "disabled"
            self._log_parameter_change(f"Top Landing component {status}")

        if new_mid_landing_component != self.current_values['mid_landing_component']:
            status = "enabled" if new_mid_landing_component else "disabled"
            self._log_parameter_change(f"Mid Landing component {status}")

        if new_handrail_component != self.current_values['handrail_component']:
            status = "enabled" if new_handrail_component else "disabled"
            self._log_parameter_change(f"Handrail component {status}")

        if new_pickets_component != self.current_values['pickets_component']:
            status = "enabled" if new_pickets_component else "disabled"
            self._log_parameter_change(f"Pickets component {status}")

        if new_mid_landing_component and new_mid_landing_position != self.current_values['mid_landing_position']:
            self._log_parameter_change(f"Mid Landing position changed to step {new_mid_landing_position}")

        # Update stored values for next comparison
        self._update_current_values()

    def _log_parameter_change(self, message):
        """Helper method to log parameter changes to both terminal and Advanced Settings."""
        print(message)
        try:
            from .advanced_settings_tab import AdvancedSettingsTab
            if AdvancedSettingsTab._instance:
                AdvancedSettingsTab._instance.add_system_log(message, "PARAMETER")
        except (ImportError, AttributeError):
            pass

    def get_configuration(self):
        """Get all parameter values from the tab."""
        try:
            # Basic parameters
            center_pole_diameter = (
                self.center_pole_combo.currentData() or 5.563
            )
            height = float(self.height_edit.text())
            outside_diameter = float(self.outside_diameter_edit.text())
            rotation = float(self.rotation_edit.text())
            
            # Direction (1 = clockwise, 2 = counterclockwise)
            direction = ("clockwise" if self.direction_group.checkedId() == 1
                        else "counterclockwise")
            
            # Extension if enabled
            center_pole_extension = 0.0
            if self.center_pole_extension_checkbox.isChecked():
                extension_text = self.center_pole_extension_edit.text().strip()
                if extension_text:
                    try:
                        extension_value = float(extension_text)
                        # Only accept valid range values
                        if 1.0 <= extension_value <= 220.0:
                            center_pole_extension = extension_value
                        else:
                            # Log invalid value but don't fail configuration
                            try:
                                from .advanced_settings_tab import AdvancedSettingsTab
                                AdvancedSettingsTab.log_system_event(
                                    f"Invalid extension value ignored: {extension_value}. Must be 1-220 inches.", 
                                    "WARNING"
                                )
                            except ImportError:
                                pass
                            center_pole_extension = 0.0
                    except ValueError:
                        # Log invalid format but don't fail configuration  
                        try:
                            from .advanced_settings_tab import AdvancedSettingsTab
                            AdvancedSettingsTab.log_system_event(
                                f"Invalid extension format ignored: '{extension_text}'. Must be numeric.", 
                                "WARNING"
                            )
                        except ImportError:
                            pass
                        center_pole_extension = 0.0
            
            # Component settings (formatted for orchestrator)
            component_settings = {
                "center_pole_enabled": self.center_pole_checkbox.isChecked(),
                "treads_enabled": self.treads_checkbox.isChecked(),
                "landings_enabled": self.top_landing_checkbox.isChecked(),
                "handrails_enabled": self.handrail_checkbox.isChecked(),
                "pickets_enabled": self.pickets_checkbox.isChecked()
            }
            
            # CRITICAL FIX: Always include mid-landing position for heights > 151"
            # The UI controls may not be manually enabled, but we still need the position value
            mid_landing_position = 8  # Default value to prevent None
            if self.mid_landing_checkbox.isChecked():
                # Get the position value directly from the edit field, regardless of enabled state
                mid_landing_position = int(
                    self.mid_landing_position_edit.text() or 8
                )
            elif height > 151.0:
                # For tall stairs, mid-landing is required by IBC - use default position
                mid_landing_position = 8
                print(f"Auto-setting mid-landing position to {mid_landing_position} for height {height}\" (>151\")")
            
            return {
                "basic_parameters": {
                    "center_pole_diameter": center_pole_diameter,
                    "center_pole_extension": center_pole_extension,
                    "overall_height": height,
                    "outside_diameter": outside_diameter,
                    "total_rotation": rotation,
                    "direction": direction,
                    "is_clockwise": direction == "clockwise",
                    # Mid-landing configuration for tread module compatibility
                    "mid_landing_enabled": self.mid_landing_checkbox.isChecked(),
                    "mid_landing_tread_index": (mid_landing_position - 1) if mid_landing_position else -1,
                    # CRITICAL FIX: Add mid_landing_position to basic_parameters for handrail module lookup
                    "mid_landing_position": mid_landing_position
                },
                "component_settings": component_settings,
                "mid_landing_position": mid_landing_position
            }
        except ValueError as e:
            raise ValueError(f"Invalid input values: {str(e)}")
    
    def _on_extension_changed(self):
        """Handle center pole extension checkbox changes."""
        enabled = self.center_pole_extension_checkbox.isChecked()
        self.center_pole_extension_edit.setEnabled(enabled)
        self.validate_basic_parameters()
    
    def _on_mid_landing_changed(self):
        """Handle mid-landing checkbox changes."""
        self._update_mid_landing_state()
        self.validate_basic_parameters()
    
    def validate_basic_parameters(self):
        """Validate basic parameters and update status."""
        try:
            center_pole = self.center_pole_combo.currentData() or DEFAULT_PARAMETERS['center_pole_diameter']
            height = float(self.height_edit.text())
            outside_diameter = float(self.outside_diameter_edit.text())
            rotation = float(self.rotation_edit.text())

            # Use centralized validation
            errors = ParameterValidator.validate_basic_parameters(
                height, outside_diameter, rotation, center_pole,
                self.center_pole_extension_checkbox.isChecked(),
                self.center_pole_extension_edit.text()
            )

            if errors:
                raise ValueError(ParameterValidator.format_validation_errors(errors))

            # Update IBC compliance text and get compliance status
            is_ibc_compliant = self.update_ibc_compliance(height, outside_diameter, rotation)

            # Update status based on both parameter validity and IBC compliance
            if is_ibc_compliant is None:
                # IBC compliance is disabled - grey out status
                self.basic_status_label.setText(STATUS_TEXT['valid'])
                self.basic_status_label.setStyleSheet(
                    f"color: {STATUS_COLORS['disabled']}; font-weight: bold;"
                )
            elif is_ibc_compliant:
                self.basic_status_label.setText(STATUS_TEXT['valid'])
                self.basic_status_label.setStyleSheet(
                    f"color: {STATUS_COLORS['valid']}; font-weight: bold;"
                )
            else:
                self.basic_status_label.setText(STATUS_TEXT['non_compliant'])
                self.basic_status_label.setStyleSheet(
                    f"color: {STATUS_COLORS['invalid']}; font-weight: bold;"
                )

        except ValueError as e:
            self.basic_status_label.setText(STATUS_TEXT['invalid'])
            self.basic_status_label.setStyleSheet(
                f"color: {STATUS_COLORS['invalid']}; font-weight: bold;"
            )
    
    def _get_current_compliance_config(self, height=None, diameter=None, rotation=None):
        """Helper to convert UI fields to config dict for IBC module."""
        center_pole_dia = self.center_pole_combo.currentData() or 5.563
        config_height = float(height or self.height_edit.text() or 144)
        config_diameter = float(diameter or self.outside_diameter_edit.text() or 72)
        config_rotation = float(rotation or self.rotation_edit.text() or 450)
        mid_landing_enabled = self.mid_landing_checkbox.isChecked()

        return {
            'basic_parameters': {
                'overall_height': config_height,
                'outside_diameter': config_diameter,
                'center_pole_diameter': center_pole_dia,
                'total_rotation': config_rotation
            },
            'component_settings': {
                'mid_landing_enabled': mid_landing_enabled
            }
        }

    def _update_mid_landing_state(self):
        """Update the enabled state of mid-landing controls."""
        enabled = self.mid_landing_checkbox.isChecked()
        self.mid_landing_position_label.setEnabled(enabled)
        self.mid_landing_position_edit.setEnabled(enabled)
    
    def update_ibc_compliance(self, height=None, diameter=None, rotation=None):
        """
        Simplified IBC compliance check using dedicated module.
        Maintains exact same UI behavior and interface.
        """
        try:
            from .preferences_dialog import PreferencesDialog
            if not PreferencesDialog.get_ibc_compliance_enabled():
                self.ibc_textbox.setPlainText("IBC Compliance Monitoring is disabled. Enable it in Help > Preferences.")
                return None

            # Gather current configuration
            config = self._get_current_compliance_config(height, diameter, rotation)

            # Use dedicated IBC module
            ibc_module = IBCComplianceModule()

            # Validate and get report
            result = ibc_module.validate_compliance(config)

                    # Update UI with results
            self.ibc_textbox.setHtml(f"<style>p {{ margin-bottom: -5px; }}</style>" + "".join([f"<p>{line}</p>" for line in result['report'].split('\n')]))
            return result['compliant']
        except Exception as e:
            self.ibc_textbox.setPlainText(f"⚠️ IBC validation error: {str(e)}")
            return False

    def reset_to_defaults(self):
        """Reset all controls to their default values."""
        # Basic parameters - project standard defaults
        self.outside_diameter_edit.setText(DEFAULT_PARAMETERS['outside_diameter'])
        self.height_edit.setText(DEFAULT_PARAMETERS['height'])
        self.rotation_edit.setText(DEFAULT_PARAMETERS['rotation'])

        # Direction - set to clockwise (first button)
        clockwise_button = self.direction_group.button(1)
        if clockwise_button:
            clockwise_button.setChecked(True)

        # Center pole diameter - set to default
        UIHelpers.setup_combo_box(self.center_pole_combo, self.center_pole_sizes, DEFAULT_PARAMETERS['center_pole_diameter'])

        # Center pole extension
        self.center_pole_extension_checkbox.setChecked(False)
        self.center_pole_extension_edit.setText(DEFAULT_PARAMETERS['extension_value'])
        self.center_pole_extension_edit.setEnabled(False)

        # Components
        self.center_pole_checkbox.setChecked(DEFAULT_COMPONENT_STATES['center_pole_enabled'])
        self.treads_checkbox.setChecked(DEFAULT_COMPONENT_STATES['treads_enabled'])
        self.top_landing_checkbox.setChecked(DEFAULT_COMPONENT_STATES['landings_enabled'])
        self.mid_landing_checkbox.setChecked(DEFAULT_COMPONENT_STATES['mid_landing_enabled'])
        self.handrail_checkbox.setChecked(True)  # Handrail enabled by default
        self.pickets_checkbox.setChecked(True)  # Pickets enabled by default

        # Mid-landing configuration
        self.mid_landing_position_edit.setText(DEFAULT_PARAMETERS['mid_landing_position'])
        self.mid_landing_position_label.setEnabled(DEFAULT_COMPONENT_STATES['mid_landing_enabled'])
        self.mid_landing_position_edit.setEnabled(DEFAULT_COMPONENT_STATES['mid_landing_enabled'])

        # Reset IBC textbox to placeholder text for fresh start
        self.ibc_textbox.setPlainText("")

        # Reset status to valid without IBC compliance check
        self.basic_status_label.setText(STATUS_TEXT['valid'])
        self.basic_status_label.setStyleSheet(
            f"color: {STATUS_COLORS['valid']}; font-weight: bold;"
        )