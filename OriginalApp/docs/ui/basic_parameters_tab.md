# Basic Parameters Tab Documentation

## Overview
The Basic Parameters tab serves as the foundation for spiral stair configuration, allowing users to define core dimensions, rotation, and component settings. This tab controls the essential parameters that all other modules depend on, including height, diameter, rotation, and center pole specifications.

**Associated Backend Modules**:
- `center_pole_module.py` - Creates center support pole
- `tread_module.py` - Generates stair treads 
- `landing_module.py` - Creates landing platforms
- `handrail_standard_module.py` - Handrails for stairs ≤151"
- `handrail_midlanding.py` - Handrails for stairs >151"
- `ibc_compliance_module.py` - IBC building code validation
- `geometry_2d_module.py` - 2D geometric calculations

**Configuration Section**: `basic_parameters` and `component_settings`

---

## Tab Layout Description

The tab is organized into three main sections:

1. **User Inputs Group (Left)**: Contains all basic dimensional and configuration parameters
2. **Components Group (Right)**: Contains checkboxes for enabling/disabling components
3. **IBC Compliance Box (Bottom)**: Displays real-time IBC compliance monitoring

The tab features horizontal centering with balanced spacing, and uses a two-column layout for optimal use of screen space.

**Theme Support**: The tab has proper styling for both light and dark modes, with specific styling applied to the IBC compliance text box via `self.ibc_textbox.setObjectName("ibc_compliance_textbox")`.

---

## UI Elements

### User Inputs Group

#### Element: Outside Diameter
- **Type**: QDoubleSpinBox (via UIHelpers.create_centered_line_edit)
- **Label**: "Outside Diameter (inches):"
- **Config Key**: `config['basic_parameters']['outside_diameter']`
- **Default Value**: 72.0
- **Range/Options**: 24.0 - 120.0 inches (step: 0.25), validated by ParameterValidator
- **Tooltip**: "Outside diameter of the spiral stair (measured from outer edge to outer edge)" (from tooltips.json)
- **Purpose**: Defines the overall footprint of the spiral staircase. Critical dimension that affects tread width, handrail radius, and picket placement.
- **Backend Impact**:
  - `TreadModule`: Calculates tread arc lengths and positions
  - `HandrailStandardModule`: Determines helix radius (outside_diameter/2 - offset)
  - `VerticalPicketModule`: Positions pickets along tread perimeter
  - `IBCComplianceModule`: Validates minimum walking surface width (OD - center pole - 2×clearance)

#### Element: Overall Height
- **Type**: QDoubleSpinBox (via UIHelpers.create_centered_line_edit)
- **Label**: "Overall Height (inches):"
- **Config Key**: `config['basic_parameters']['overall_height']`
- **Default Value**: 144.0
- **Range/Options**: Valid range enforced by ParameterValidator
- **Tooltip**: "Finished floor-to-finished floor dimension" (from tooltips.json)
- **Purpose**: Defines the total vertical rise of the spiral stair. Triggers mid-landing auto-generation when >151".
- **Backend Impact**:
  - `TreadModule`: Calculates number of treads and riser heights
  - `LandingModule`: Determines if mid-landing is needed (automatically enabled if height >151")
  - `IBCComplianceModule`: Validates maximum height requirements (≤151" without mid-landing)
  - `HandrailModule`: Calculates handrail length and positioning

#### Element: Total Rotation
- **Type**: QDoubleSpinBox (via UIHelpers.create_centered_line_edit)
- **Label**: "Total Rotation (degrees):"
- **Config Key**: `config['basic_parameters']['total_rotation']`
- **Default Value**: 450.0
- **Range/Options**: Valid range enforced by ParameterValidator
- **Tooltip**: No specific tooltip defined
- **Purpose**: Controls the total angular rotation of the spiral. Affects tread count and spacing.
- **Backend Impact**:
  - `TreadModule`: Calculates tread angles and positioning
  - `Geometry2DModule`: Calculates arc lengths and positioning
  - `IBCComplianceModule`: Validates rotation compliance requirements

#### Element: Rotation Direction
- **Type**: QButtonGroup with QRadioButtons
- **Label**: "Rotation Direction:"
- **Config Key**: `config['basic_parameters']['direction']` (and `is_clockwise`)
- **Default Value**: Clockwise (1st radio button checked)
- **Range/Options**: "Clockwise" or "Counter-Clockwise"
- **Tooltip**: No specific tooltip defined
- **Purpose**: Defines the rotation direction of the spiral stair. Affects geometric calculations.
- **Backend Impact**:
  - `Geometry2DModule`: Determines coordinate transformation direction
  - `HandrailModule`: Affects helix orientation
  - `TreadModule`: Influences tread positioning

### Center Pole Configuration

#### Element: Center Pole Diameter
- **Type**: QComboBox (CenteredComboBox)
- **Label**: "Center Pole Diameter (inches):"
- **Config Key**: `config['basic_parameters']['center_pole_diameter']`
- **Default Value**: 5.563 (from DEFAULT_PARAMETERS)
- **Range/Options**: Loaded from center_pole_sizes.ini file, includes standard sizes
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects the diameter of the center support pole. Critical structural element.
- **Backend Impact**:
  - `CenterPoleModule`: Determines center pole geometry and positioning
  - `TreadModule`: Affects tread inner radius calculations
  - `IBCComplianceModule`: Validates structural requirements

#### Element: Center Pole Extension Checkbox
- **Type**: QCheckBox
- **Label**: No separate label (part of extension layout)
- **Config Key**: `config['basic_parameters']['center_pole_extension']` (boolean flag)
- **Default Value**: False (unchecked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: "Check this box to extend the center pole above the top landing. Commonly used for handrail attachment points. Standard handrail height is typically 36 inches." (from tooltips.json)
- **Purpose**: Enables center pole extension above the top landing, commonly used for handrail attachment.
- **Backend Impact**:
  - `CenterPoleModule`: Creates extended pole section
  - `HandrailModule`: Uses extended pole for handrail attachment

#### Element: Center Pole Extension Value
- **Type**: QLineEdit (via UIHelpers.create_centered_line_edit)
- **Label**: No separate label (part of extension layout)
- **Config Key**: `config['basic_parameters']['center_pole_extension']` (numeric value)
- **Default Value**: 0.0 (or DEFAULT_PARAMETERS['extension_value'])
- **Range/Options**: 1.0 - 220.0 inches, validated by ExtensionValidator
- **Tooltip**: "Enter extension length in inches. The numerical value is usually the same as the handrail height." (from tooltips.json)
- **Purpose**: Specifies the extension length in inches when the extension checkbox is enabled.
- **Backend Impact**:
  - `CenterPoleModule`: Sets extension length for the center pole
  - `HandrailModule`: Guides handrail attachment height calculations

### Components Group

#### Element: Center Pole Component
- **Type**: QCheckBox
- **Label**: "Center Pole"
- **Config Key**: `config['component_settings']['center_pole_enabled']`
- **Default Value**: True (checked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Enables/disables generation of the center pole component.
- **Backend Impact**:
  - `CenterPoleModule`: Controls module execution
  - `TreadModule`: May affect tread positioning calculations

#### Element: Treads Component
- **Type**: QCheckBox
- **Label**: "Treads"
- **Config Key**: `config['component_settings']['treads_enabled']`
- **Default Value**: True (checked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Enables/disables generation of stair treads.
- **Backend Impact**:
  - `TreadModule`: Controls module execution
  - `IBCComplianceModule`: Affects compliance calculations

#### Element: Top Landing Component
- **Type**: QCheckBox
- **Label**: "Top Landing"
- **Config Key**: `config['component_settings']['landings_enabled']`
- **Default Value**: True (checked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Enables/disables generation of the top landing platform.
- **Backend Impact**:
  - `LandingModule`: Controls top landing generation
  - `IBCComplianceModule`: Affects landing compliance checks

#### Element: Mid Landing Component
- **Type**: QCheckBox
- **Label**: "Mid Landing"
- **Config Key**: `config['basic_parameters']['mid_landing_enabled']`
- **Default Value**: False (unchecked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: "Mid-landings are not required until the overall height exceeds 151\"." (from tooltips.json)
- **Purpose**: Controls generation of mid-landing for stairs exceeding 151" in height (IBC requirement).
- **Backend Impact**:
  - `LandingModule`: Generates mid-landing platform at calculated position
  - `TreadModule`: Creates separate tread sections above and below mid-landing
  - `IBCComplianceModule`: Validates mid-landing requirements
  - **Note**: Automatically enabled when overall height > 151" regardless of checkbox state

#### Element: Mid-Landing Position
- **Type**: QDoubleSpinBox (via UIHelpers.create_centered_line_edit)
- **Label**: "Mid-Landing Position:"
- **Config Key**: `config['basic_parameters']['mid_landing_tread_index']`
- **Default Value**: 8 (or DEFAULT_PARAMETERS['mid_landing_position'])
- **Range/Options**: Validated by ParameterValidator for mid-landing
- **Tooltip**: No specific tooltip defined
- **Purpose**: Specifies which tread step should be replaced by the mid-landing platform.
- **Backend Impact**:
  - `LandingModule`: Positions the mid-landing at the specified tread index
  - `TreadModule`: Adjusts tread generation to account for mid-landing position
  - Only enabled when Mid Landing checkbox is checked

### Status and Reset Elements

#### Element: Basic Status Label
- **Type**: QLabel
- **Label**: "STATUS:" (with color-coded value label)
- **Config Key**: N/A (computed from validation)
- **Default Value**: "Valid" (STATUS_TEXT['valid'])
- **Range/Options**: Valid, Invalid, Non-Compliant (with colored text)
- **Tooltip**: No tooltip defined
- **Purpose**: Displays validation status of all entered parameters and IBC compliance.
- **Backend Impact**: Reflects validation results from ParameterValidator and IBCComplianceModule

#### Element: Reset All Defaults Button
- **Type**: QPushButton (via UIHelpers.create_reset_button_layout)
- **Label**: "Reset All Defaults"
- **Config Key**: N/A (resets all parameters)
- **Default Value**: N/A (triggers reset)
- **Range/Options**: N/A
- **Tooltip**: "Reset all parameters to their default values" (from tooltips.json)
- **Purpose**: Resets all parameters in all tabs to their default values.
- **Backend Impact**: Emits reset_all_defaults signal to main UI

### IBC Compliance Display

#### Element: IBC Compliance Textbox
- **Type**: IBCDisplayWidget (custom QTextEdit)
- **Label**: IBC Compliance monitor
- **Config Key**: N/A (display only)
- **Default Value**: Placeholder text
- **Range/Options**: N/A
- **Tooltip**: No specific tooltip
- **Purpose**: Shows real-time IBC compliance monitoring results and violations.
- **Backend Impact**: 
  - `IBCComplianceModule`: Provides compliance report
  - Displays compliance status based on current configuration

---

## Module Relationships

**Standard Stair Mode** (height ≤ 151"):
- Uses: CenterPoleModule, TreadModule, LandingModule, HandrailStandardModule, VerticalPicketModule (if enabled)
- Flow: Basic parameters → Center pole → Treads → Top landing → Handrail → Pickets

**Mid-Landing Mode** (height > 151"):
- Uses: All standard modules plus HandrailMidLandingModule
- Flow: Basic parameters → Center pole → Treads (split at mid-landing) → Top/mid-landing → Dual handrails → Pickets

---

## Configuration Data Flow

```
UI Input → config['basic_parameters']['parameter'] → Module.validate() → Module.generate() → AutoCAD Entity
```

**Example**:
```python
# User sets outside diameter to 72.0
ui_input = 72.0
config['basic_parameters']['outside_diameter'] = 72.0
TreadModule.generate() uses this for tread positioning
CenterPoleModule uses this for center pole clearance
```

---

## Special Behaviors

- **Mid-Landing Auto-Enable**: When overall height exceeds 151", mid-landing is automatically enabled regardless of checkbox state
- **Parameter Validation**: Real-time validation updates the status label with color-coded feedback
- **IBC Compliance Check**: Automatic compliance checking occurs when parameters change
- **Extension Field Enable/Disable**: Extension value field is disabled when extension checkbox is unchecked
- **Mid-Landing Position Control**: Mid-landing position field is enabled only when mid-landing is enabled

---

## Signals & Connections

**Emitted Signals**:
- `parameters_changed` - When any parameter value changes, carries no data
- `reset_all_defaults` - When reset button is clicked, carries no data

**Connected Signals**:
- `height_edit.textChanged` → `validate_basic_parameters()` - Triggers validation
- `height_edit.textChanged` → `on_height_changed()` - Handles height changes specifically

---

## User Workflow

1. Enter basic dimensions (height, diameter, rotation) in the left column
2. Select rotation direction (clockwise or counter-clockwise)
3. Choose center pole diameter from available sizes
4. Enable center pole extension if needed for handrail attachment
5. Toggle components on/off in the right column
6. Configure mid-landing position if needed (auto-enabled for heights >151")
7. Monitor IBC compliance status and parameter validation status
8. Values are automatically validated and reported as changes occur

---

## Technical Notes

- The tab uses a sophisticated validation system that checks both parameter validity and IBC compliance
- Mid-landing auto-enabling logic ensures IBC compliance without user intervention
- The UI stores current values to track changes when switching between tabs
- Center pole sizes are loaded dynamically from center_pole_sizes.ini file
- The IBC compliance module is integrated directly into the tab for real-time feedback

---

## Related Documentation

- [Center Pole Module Documentation](../../modules/center_pole_module.py)
- [Tread Module Documentation](../../modules/tread_module.py)
- [IBC Compliance Module Documentation](../../modules/ibc_compliance_module.py)
- [Breakthrough Documentation for Handrail](../../docs/03_technical_solutions/HEXAGON_HELIX_IMPLEMENTATION.md)