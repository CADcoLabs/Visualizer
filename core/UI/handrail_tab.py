from PySide6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QLabel, QLineEdit, 
                               QCheckBox, QComboBox, QGroupBox, QSizePolicy)
from PySide6.QtCore import Qt, Signal, QEvent
from PySide6.QtGui import QDoubleValidator

# Import the CenteredComboBox from basic_parameters_tab
from .basic_parameters_tab import CenteredComboBox


class HandrailTab(QWidget):
    """Handrail tab component for the Spiral Stair UI."""
    
    # Signals for communicating with main UI
    parameters_changed = Signal()  # Emitted when any parameter changes
    
    def __init__(self, parent=None):
        super().__init__(parent)

        # Store current parameter values to track changes on tab switch
        self.current_values = {
            'handrail_enabled': False,
            'height': '',
            'diameter': '',
            'offset': '',
            'material': '',
            'continuous': False,
            'end_treatment': ''
        }

        self.setup_ui()
        self.connect_signals()

        # Initialize current values after UI setup
        self._update_current_values()
    
    def setup_ui(self):
        """Setup the Handrail tab UI."""
        layout = QVBoxLayout(self)

        # Handrail group
        handrail_group = QGroupBox("Handrail Configuration")
        handrail_layout = QFormLayout(handrail_group)

        self.handrail_checkbox = QCheckBox("Enable Handrail")
        self.handrail_checkbox.setChecked(False)
        handrail_layout.addRow(self.handrail_checkbox)

        self.handrail_height_edit = QLineEdit("36.0")
        self.handrail_height_edit.setAlignment(Qt.AlignCenter)  # Center-align text
        handrail_height_validator = QDoubleValidator(30.0, 48.0, 1)  # 30" - 48" code requirements
        handrail_height_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.handrail_height_edit.setValidator(handrail_height_validator)
        handrail_layout.addRow("Height Above Tread (inches):", self.handrail_height_edit)

        self.handrail_diameter_edit = QLineEdit("1.5")
        self.handrail_diameter_edit.setAlignment(Qt.AlignCenter)  # Center-align text
        handrail_diameter_validator = QDoubleValidator(0.75, 3.0, 2)  # 0.75" - 3.0" for handrails (graspable handrails)
        handrail_diameter_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.handrail_diameter_edit.setValidator(handrail_diameter_validator)
        handrail_layout.addRow("Diameter (inches):", self.handrail_diameter_edit)

        self.handrail_offset_edit = QLineEdit("0.0")
        self.handrail_offset_edit.setAlignment(Qt.AlignCenter)  # Center-align text
        handrail_offset_validator = QDoubleValidator(-6.0, 6.0, 2)  # -6.0" to 6.0" inward/outward adjustment
        handrail_offset_validator.setNotation(QDoubleValidator.Notation.StandardNotation)
        self.handrail_offset_edit.setValidator(handrail_offset_validator)
        handrail_layout.addRow("Custom Offset (inches):", self.handrail_offset_edit)

        self.handrail_material_combo = CenteredComboBox()
        self.handrail_material_combo.addItems(["aluminum", "steel", "wood", "composite"])
        handrail_layout.addRow("Material:", self.handrail_material_combo)

        self.handrail_continuous_checkbox = QCheckBox("Continuous Handrail")
        self.handrail_continuous_checkbox.setChecked(True)
        handrail_layout.addRow(self.handrail_continuous_checkbox)

        self.handrail_end_combo = CenteredComboBox()
        self.handrail_end_combo.addItems(["cap", "return", "extended"])
        handrail_layout.addRow("End Treatment:", self.handrail_end_combo)

        layout.addWidget(handrail_group)

        # Create a dedicated container for the blue IBC note with proper size policy
        note_container = QWidget()
        note_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        note_layout = QVBoxLayout(note_container)
        note_layout.setContentsMargins(15, 10, 15, 10)  # Add more generous padding
        
        ibc_note = QLabel("Note: IBC requires handrail height 34-38 inches above tread nosing")
        ibc_note.setStyleSheet("color: #4A9EFF; font-size: 12px; padding: 10px; border: 1px solid #555; border-radius: 4px;")
        ibc_note.setWordWrap(True)  # Enable word wrapping for better text display
        ibc_note.setAlignment(Qt.AlignLeft)
        ibc_note.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        note_layout.addWidget(ibc_note)
        
        layout.addWidget(note_container)

        # Add vertical spacing between note container and IBC compliance group
        layout.addSpacing(15)

        # IBC status group
        handrail_ibc_group = QGroupBox("IBC Compliance - Handrail Height")
        handrail_ibc_group.setMinimumHeight(100)  # Add minimum height to increase vertical size (~1.5 inches)
        handrail_ibc_layout = QVBoxLayout(handrail_ibc_group)
        handrail_ibc_layout.setContentsMargins(10, 15, 10, 15)  # Add vertical padding inside the group
        self.handrail_ibc_label = QLabel("Checking handrail height compliance...")  # Placeholder
        self.handrail_ibc_label.setStyleSheet("color: blue;")
        self.handrail_ibc_label.setAlignment(Qt.AlignCenter)  # Center the text vertically
        handrail_ibc_layout.addWidget(self.handrail_ibc_label)
        handrail_ibc_layout.addStretch()  # Add stretch to push content to center
        layout.addWidget(handrail_ibc_group)
        
        # Add stretch to push content to top
        layout.addStretch()
    
    def connect_signals(self):
        """Connect all input field signals to change notification."""
        self.handrail_checkbox.stateChanged.connect(lambda: self.parameters_changed.emit())
        self.handrail_checkbox.stateChanged.connect(self.validate_handrail_parameters)
        
        self.handrail_height_edit.textChanged.connect(self.parameters_changed.emit)
        self.handrail_height_edit.textChanged.connect(self.validate_handrail_parameters)
        
        self.handrail_diameter_edit.textChanged.connect(self.parameters_changed.emit)
        self.handrail_offset_edit.textChanged.connect(self.parameters_changed.emit)
        self.handrail_material_combo.currentTextChanged.connect(self.parameters_changed.emit)
        self.handrail_continuous_checkbox.stateChanged.connect(lambda: self.parameters_changed.emit())
        self.handrail_end_combo.currentTextChanged.connect(self.parameters_changed.emit)
        
        # Run initial validation
        self.validate_handrail_parameters()
    
    def validate_handrail_parameters(self):
        """Validate handrail parameters and update IBC compliance status."""
        if not self.handrail_checkbox.isChecked():
            self.handrail_ibc_label.setText("Handrail disabled - No compliance check needed")
            self.handrail_ibc_label.setStyleSheet("color: gray;")
            return
        
        try:
            height = float(self.handrail_height_edit.text())
            
            # IBC requires handrail height between 34-38 inches above tread nosing
            if 34.0 <= height <= 38.0:
                self.handrail_ibc_label.setText(f"✓ Handrail height {height}\" complies with IBC (34-38 inches)")
                self.handrail_ibc_label.setStyleSheet("color: #00aa00; font-weight: bold;")  # Matches app's green color
            else:
                self.handrail_ibc_label.setText(f"⚠ Handrail height {height}\" outside IBC range (34-38 inches)")
                self.handrail_ibc_label.setStyleSheet("color: #ff4444; font-weight: bold;")  # Red
                
        except ValueError:
            self.handrail_ibc_label.setText("⚠ Invalid handrail height value")
            self.handrail_ibc_label.setStyleSheet("color: red; font-weight: bold;")
    
    def get_configuration(self):
        """Extract configuration from UI inputs."""
        try:
            config = {
                "enabled": self.handrail_checkbox.isChecked(),
                "material": self.handrail_material_combo.currentText(),
                "continuous": self.handrail_continuous_checkbox.isChecked(),
                "end_treatment": self.handrail_end_combo.currentText()
            }
            
            # Get numeric values
            try:
                config["height_above_tread"] = float(self.handrail_height_edit.text())
            except ValueError:
                config["height_above_tread"] = 36.0  # Default
                
            try:
                config["diameter"] = float(self.handrail_diameter_edit.text())
            except ValueError:
                config["diameter"] = 1.5  # Default
                
            try:
                config["custom_offset"] = float(self.handrail_offset_edit.text())
            except ValueError:
                config["custom_offset"] = 0.0  # Default
            
            return {"handrail_configuration": config}
            
        except Exception as e:
            raise ValueError(f"Error extracting handrail configuration: {str(e)}")
    
    def reset_to_defaults(self):
        """Reset all controls to their default values."""
        # Handrail configuration
        self.handrail_checkbox.setChecked(False)
        self.handrail_height_edit.setText("36.0")
        self.handrail_diameter_edit.setText("1.5")
        self.handrail_offset_edit.setText("0.0")
        self.handrail_material_combo.setCurrentIndex(0)  # aluminum
        self.handrail_continuous_checkbox.setChecked(True)
        self.handrail_end_combo.setCurrentIndex(0)  # cap
        
        # Validate after reset
        self.validate_handrail_parameters()

    def _update_current_values(self):
        """Update stored current values for change tracking."""
        self.current_values['handrail_enabled'] = self.handrail_checkbox.isChecked()
        self.current_values['height'] = self.handrail_height_edit.text()
        self.current_values['diameter'] = self.handrail_diameter_edit.text()
        self.current_values['offset'] = self.handrail_offset_edit.text()
        self.current_values['material'] = self.handrail_material_combo.currentText()
        self.current_values['continuous'] = self.handrail_continuous_checkbox.isChecked()
        self.current_values['end_treatment'] = self.handrail_end_combo.currentText()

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
        new_handrail_enabled = self.handrail_checkbox.isChecked()
        new_height = self.handrail_height_edit.text()
        new_diameter = self.handrail_diameter_edit.text()
        new_offset = self.handrail_offset_edit.text()
        new_material = self.handrail_material_combo.currentText()
        new_continuous = self.handrail_continuous_checkbox.isChecked()
        new_end_treatment = self.handrail_end_combo.currentText()

        # Check for changes and report them
        if new_handrail_enabled != self.current_values['handrail_enabled']:
            status = "enabled" if new_handrail_enabled else "disabled"
            self._log_parameter_change(f"Handrail {status}")

        if new_height != self.current_values['height']:
            self._log_parameter_change(f"Handrail height changed to {new_height}\"")

        if new_diameter != self.current_values['diameter']:
            self._log_parameter_change(f"Handrail diameter changed to {new_diameter}\"")

        if new_offset != self.current_values['offset']:
            self._log_parameter_change(f"Handrail offset changed to {new_offset}\"")

        if new_material != self.current_values['material']:
            self._log_parameter_change(f"Handrail material changed to {new_material}")

        if new_continuous != self.current_values['continuous']:
            status = "enabled" if new_continuous else "disabled"
            self._log_parameter_change(f"Continuous handrail {status}")

        if new_end_treatment != self.current_values['end_treatment']:
            self._log_parameter_change(f"Handrail end treatment changed to {new_end_treatment}")

        # Update stored values for next comparison
        self._update_current_values()