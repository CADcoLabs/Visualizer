# Handrail System Tab Documentation

## Overview
The Handrail System tab provides comprehensive configuration options for spiral stair handrails, including height, diameter, material, and positioning. This tab controls both standard handrails (for stairs ≤151") and mid-landing handrails (for stairs >151"), with built-in IBC compliance monitoring for height requirements.

**Associated Backend Modules**:
- `handrail_standard_module.py` - Spiral handrails for stairs ≤151" (helix-based)
- `handrail_midlanding.py` - Handrails for stairs >151" with mid-landing split
- `ibc_compliance_module.py` - IBC building code validation for handrail height

**Configuration Section**: `handrail_configuration`

---

## Tab Layout Description

The tab is organized in a single vertical layout with two main group boxes:

1. **Handrail Configuration Group**: Contains all handrail design parameters with form-style layout
2. **IBC Compliance Group**: Shows real-time compliance status for handrail height

The tab uses a standard form layout (QFormLayout) for clear label-control pairing with proper validation feedback.

**Theme Support**: Uses standard PySide6 styling with specific IBC compliance label colors that adapt to theme (green for compliant, red for non-compliant).

---

## UI Elements

### Handrail Configuration Group

#### Element: Enable Handrail
- **Type**: QCheckBox
- **Label**: "Enable Handrail"
- **Config Key**: `config['handrail_configuration']['enabled']`
- **Default Value**: False (unchecked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Toggles the entire handrail system on/off. When disabled, no handrails are generated.
- **Backend Impact**:
  - `HandrailStandardModule`: Controls module execution for stairs ≤151"
  - `HandrailMidLandingModule`: Controls module execution for stairs >151"
  - `IBCComplianceModule`: Excludes handrail height from compliance checks when disabled

#### Element: Handrail Height
- **Type**: QLineEdit (center-aligned with validator)
- **Label**: "Height Above Tread (inches):"
- **Config Key**: `config['handrail_configuration']['height_above_tread']`
- **Default Value**: 36.0
- **Range/Options**: 30.0 - 48.0 inches (IBC code requirements), validated by QDoubleValidator
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the height of the handrail above the tread nosing. Must comply with IBC requirements (34-38 inches).
- **Backend Impact**:
  - `HandrailStandardModule`: Positions handrail at specified height
  - `HandrailMidLandingModule`: Applies height to both upper and lower sections
  - `IBCComplianceModule`: Validates against 34-38 inch requirement

#### Element: Handrail Diameter
- **Type**: QLineEdit (center-aligned with validator)
- **Label**: "Diameter (inches):"
- **Config Key**: `config['handrail_configuration']['diameter']`
- **Default Value**: 1.5
- **Range/Options**: 0.75 - 3.0 inches (for graspable handrails), validated by QDoubleValidator
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the diameter/size of the handrail tubing. Affects graspability and structural requirements.
- **Backend Impact**:
  - `HandrailStandardModule`: Creates handrail with specified diameter
  - `HandrailMidLandingModule`: Applies diameter to both sections
  - Affects geometric calculations for clearance and positioning

#### Element: Custom Offset
- **Type**: QLineEdit (center-aligned with validator)
- **Label**: "Custom Offset (inches):"
- **Config Key**: `config['handrail_configuration']['custom_offset']`
- **Default Value**: 0.0
- **Range/Options**: -6.0 to 6.0 inches (inward/outward adjustment), validated by QDoubleValidator
- **Tooltip**: No specific tooltip defined
- **Purpose**: Provides fine adjustment for handrail positioning, allowing inward or outward offset from standard position.
- **Backend Impact**:
  - `HandrailStandardModule`: Adjusts handrail position by offset amount
  - `HandrailMidLandingModule`: Applies offset to both handrail sections

#### Element: Handrail Material
- **Type**: QComboBox (CenteredComboBox imported from basic_parameters_tab)
- **Label**: "Material:"
- **Config Key**: `config['handrail_configuration']['material']`
- **Default Value**: "aluminum" (first item)
- **Range/Options**: "aluminum", "steel", "wood", "composite"
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects the material for the handrail, affecting appearance and properties in AutoCAD.
- **Backend Impact**:
  - `HandrailStandardModule`: Sets material properties for handrail entities
  - `HandrailMidLandingModule`: Applies material to both sections
  - May affect layer assignment and visual styling in AutoCAD

#### Element: Continuous Handrail
- **Type**: QCheckBox
- **Label**: "Continuous Handrail"
- **Config Key**: `config['handrail_configuration']['continuous']`
- **Default Value**: True (checked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Controls whether the handrail is continuous or segmented. May affect manufacturing and installation requirements.
- **Backend Impact**:
  - `HandrailStandardModule`: Creates single continuous helix or segmented pieces
  - `HandrailMidLandingModule`: Applies continuity setting to both sections (or handles mid-landing break appropriately)

#### Element: End Treatment
- **Type**: QComboBox (CenteredComboBox imported from basic_parameters_tab)
- **Label**: "End Treatment:"
- **Config Key**: `config['handrail_configuration']['end_treatment']`
- **Default Value**: "cap" (first item)
- **Range/Options**: "cap", "return", "extended"
- **Tooltip**: No specific tooltip defined
- **Purpose**: Specifies how the handrail ends should be finished, affecting both safety and aesthetics.
- **Backend Impact**:
  - `HandrailStandardModule`: Adds appropriate end treatment geometry
  - `HandrailMidLandingModule`: Applies treatment to both ends (and mid-landing connection if needed)

### IBC Compliance Information

#### Element: IBC Compliance Note
- **Type**: QLabel
- **Label**: "Note: IBC requires handrail height 34-38 inches above tread nosing"
- **Config Key**: N/A (informational only)
- **Default Value**: Fixed text
- **Range/Options**: N/A
- **Tooltip**: No specific tooltip
- **Purpose**: Provides informational note about IBC handrail height requirements.
- **Backend Impact**: None - informational only

### IBC Compliance Display

#### Element: Handrail IBC Status Label
- **Type**: QLabel
- **Label**: Dynamic IBC compliance status message
- **Config Key**: N/A (computed from validation)
- **Default Value**: "Checking handrail height compliance..." (placeholder)
- **Range/Options**: Various compliance messages based on validation
- **Tooltip**: No specific tooltip
- **Purpose**: Shows real-time IBC compliance status for handrail height (34-38 inches).
- **Backend Impact**: Reflects validation from `validate_handrail_parameters()` method

---

## Module Relationships

**Standard Stair Mode** (height ≤ 151"):
- Uses: `HandrailStandardModule` for single continuous helix
- Flow: Basic parameters → Handrail configuration → HandrailStandardModule → Helical handrail entity
- **Note**: Uses `SendCommand` HELIX breakthrough pattern for accurate 3D positioning

**Mid-Landing Mode** (height > 151"):
- Uses: `HandrailMidLandingModule` for split handrail system
- Flow: Basic parameters → Handrail configuration → HandrailMidLandingModule → Dual handrail entities (above/below mid-landing)
- **Note**: May require special connection handling at mid-landing point

---

## Configuration Data Flow

```
UI Input → config['handrail_configuration']['parameter'] → Module.validate() → Module.generate() → AutoCAD Entity
```

**Example**:
```python
# User configures handrail parameters
config['handrail_configuration']['enabled'] = True
config['handrail_configuration']['height_above_tread'] = 36.0
config['handrail_configuration']['diameter'] = 1.5
config['handrail_configuration']['material'] = "aluminum"
HandrailStandardModule.generate() creates helical handrail based on these values
```

---

## Special Behaviors

- **Real-time IBC Validation**: Handrail height is validated immediately when changed, with instant feedback
- **Compliance Coloring**: IBC status label changes color (green for compliant, red for non-compliant)
- **Automatic Validation**: IBC compliance is checked when tab loads and on each parameter change
- **HELIX Breakthrough**: Uses SendCommand pattern for 100% geometric accuracy (per breakthrough documentation)
- **Mid-landing Handling**: Automatically switches to appropriate module based on stair height

---

## Signals & Connections

**Emitted Signals**:
- `parameters_changed` - When any handrail parameter changes, carries no data

**Connected Signals**:
- `handrail_checkbox.stateChanged` → `parameters_changed.emit()` - Notifies of enable/disable
- `handrail_checkbox.stateChanged` → `validate_handrail_parameters()` - Triggers validation
- `handrail_height_edit.textChanged` → `parameters_changed.emit()` - Notifies of height change
- `handrail_height_edit.textChanged` → `validate_handrail_parameters()` - Triggers validation
- All other input fields → `parameters_changed.emit()` - Notifies of parameter changes

---

## User Workflow

1. Toggle "Enable Handrail" to activate the handrail system
2. Set handrail height (must be 34-38 inches for IBC compliance per informational note)
3. Choose handrail diameter for proper graspability
4. Select handrail material for appearance and properties
5. Adjust custom offset if fine positioning is needed
6. Choose continuity setting (continuous vs segmented)
7. Select end treatment style for safety and aesthetics
8. Monitor IBC compliance status which updates in real-time
9. Values are automatically validated and reported as changes occur

---

## Technical Notes

- Uses the `SendCommand` HELIX breakthrough pattern for precise 3D positioning (documented in technical solutions)
- Implements real-time IBC validation specifically for handrail height requirements
- Imports CenteredComboBox from basic_parameters_tab to maintain consistent UI styling
- The handrail module automatically handles the 151" height threshold to determine which module to use
- Proper helical geometry requires accurate start/end points and turn calculations

---

## Related Documentation

- [Handrail Standard Module Documentation](../../modules/handrail_standard_module.py)
- [Handrail Mid-Landing Module Documentation](../../modules/handrail_midlanding.py)
- [IBC Compliance Module Documentation](../../modules/ibc_compliance_module.py)
- [HELIX Breakthrough Implementation](../../docs/03_technical_solutions/HEXAGON_HELIX_IMPLEMENTATION.md)