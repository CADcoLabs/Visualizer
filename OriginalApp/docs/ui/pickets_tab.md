# Pickets Tab Documentation

## Overview
The Pickets tab enables users to configure vertical and horizontal safety pickets for spiral staircases. This tab provides controls for picket quantity, positioning, material, and compliance with IBC spacing requirements. The tab features a dynamic interface that switches between vertical picket controls and horizontal post controls based on the selected style.

**Associated Backend Modules**:
- `vertical_picket_module.py` - Vertical safety pickets (operational)
- `post_module.py` - Structural posts (future/placeholder)
- `ibc_compliance_module.py` - IBC building code validation for picket spacing

**Configuration Section**: `vertical_picket_configuration` and `post_configuration`

---

## Tab Layout Description

The tab follows a three-part layout structure:

1. **Static Top Bar**: Contains the main Pickets enable toggle and style selection (vertical/horizontal)
2. **Dynamic Content Area**: QStackedWidget with two panes that switch based on selected style
3. **IBC Compliance Box**: Displays real-time compliance warnings for picket spacing

The tab uses QStackedWidget to show different controls for vertical vs horizontal pickets, with dynamic switching when style changes.

**Theme Support**: The tab uses `self.setObjectName("pickets_tab")` for theme-specific styling and has dedicated styling in theme_manager.py for both light and dark modes.

---

## UI Elements

### Top Bar Controls

#### Element: Enable Pickets
- **Type**: QCheckBox
- **Label**: "Enable Pickets"
- **Config Key**: `config['vertical_picket_configuration']['enabled']`
- **Default Value**: False (unchecked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Toggles the entire picket system on/off. When disabled, no pickets are generated.
- **Backend Impact**:
  - `VerticalPicketModule`: Controls whether pickets are generated
  - `IBCComplianceModule`: Excludes picket spacing from compliance checks when disabled

#### Element: Vertical Style Radio
- **Type**: QRadioButton
- **Label**: "Vertical"
- **Config Key**: `config['vertical_picket_configuration']['style']` (part of style selection)
- **Default Value**: True (checked by default)
- **Range/Options**: Vertical or Horizontal (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects vertical picket style. Switches to vertical picket configuration pane.
- **Backend Impact**: Switches UI to show vertical picket controls, affects which module configuration is used

#### Element: Horizontal Style Radio
- **Type**: QRadioButton
- **Label**: "Horizontal"
- **Config Key**: `config['post_configuration']['style']` (part of style selection)
- **Default Value**: False (unchecked)
- **Range/Options**: Vertical or Horizontal (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects horizontal post style. Switches to horizontal post configuration pane.
- **Backend Impact**: Switches UI to show horizontal post controls (future functionality)

### Vertical Picket Configuration Pane

#### Element: Reset/Auto Button
- **Type**: QPushButton
- **Label**: "Reset/Auto"
- **Config Key**: N/A (helper button)
- **Default Value**: N/A
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Resets or auto-calculates picket quantities based on tread geometry.
- **Backend Impact**: Adjusts picket quantity per tread to meet IBC compliance

#### Element: Minus Button (-1)
- **Type**: QPushButton
- **Label**: "-1"
- **Config Key**: N/A (helper button)
- **Default Value**: N/A
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Decrements picket quantity per tread by 1.
- **Backend Impact**: Reduces picket count in configuration

#### Element: Zero Button (0)
- **Type**: QPushButton
- **Label**: "0"
- **Config Key**: N/A (helper button)
- **Default Value**: N/A
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Resets picket quantity per tread to 0.
- **Backend Impact**: Sets picket count to zero

#### Element: Plus Button (+1)
- **Type**: QPushButton
- **Label**: "+1"
- **Config Key**: N/A (helper button)
- **Default Value**: N/A
- **Range/Options**: N/A (click action)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Increments picket quantity per tread by 1.
- **Backend Impact**: Increases picket count in configuration

#### Element: Picket Position
- **Type**: QComboBox (CenteredComboBox)
- **Label**: "Position:"
- **Config Key**: `config['vertical_picket_configuration']['position']`
- **Default Value**: "under_handrail" (first item)
- **Range/Options**: "under_handrail", "outside_diameter", "custom_dimension"
- **Tooltip**: No specific tooltip defined
- **Purpose**: Determines the radial position of pickets along the tread perimeter.
- **Backend Impact**:
  - `VerticalPicketModule`: Positions pickets at specified location
  - Affects geometric calculations for spacing and attachment points

#### Element: Custom Offset
- **Type**: QLineEdit
- **Label**: "Custom Offset from Outside Diameter:"
- **Config Key**: `config['vertical_picket_configuration']['custom_dimension']`
- **Default Value**: 0.0
- **Range/Options**: 0.1 - 12.0 inches (validated by QDoubleValidator)
- **Tooltip**: No specific tooltip defined
- **Purpose**: When position is set to "custom_dimension", specifies the distance from outside diameter.
- **Backend Impact**: `VerticalPicketModule` uses this value for custom positioning

#### Element: Round Cross-Section
- **Type**: QRadioButton
- **Label**: "Round"
- **Config Key**: `config['vertical_picket_configuration']['cross_section']` (part of group)
- **Default Value**: False (unchecked, square is default)
- **Range/Options**: Round, Square, or Other (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects round cross-section for pickets.
- **Backend Impact**: `VerticalPicketModule` generates round profile pickets

#### Element: Picket Diameter
- **Type**: QLineEdit
- **Label**: "Diameter" (for round pickets)
- **Config Key**: `config['vertical_picket_configuration']['diameter']`
- **Default Value**: 0.75
- **Range/Options**: 0.25 - 2.0 inches (validated by QDoubleValidator)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the diameter for round pickets when round cross-section is selected.
- **Backend Impact**: `VerticalPicketModule` uses for round picket geometry

#### Element: Square Cross-Section
- **Type**: QRadioButton
- **Label**: "Square"
- **Config Key**: `config['vertical_picket_configuration']['cross_section']` (part of group)
- **Default Value**: True (checked by default)
- **Range/Options**: Round, Square, or Other (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects square cross-section for pickets.
- **Backend Impact**: `VerticalPicketModule` generates square profile pickets

#### Element: Picket Square Side Length
- **Type**: QLineEdit
- **Label**: "Side" (for square pickets)
- **Config Key**: `config['vertical_picket_configuration']['side_length']`
- **Default Value**: 0.75
- **Range/Options**: 0.25 - 2.0 inches (validated by QDoubleValidator)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the side length for square pickets when square cross-section is selected.
- **Backend Impact**: `VerticalPicketModule` uses for square picket geometry

#### Element: Other Cross-Section
- **Type**: QRadioButton
- **Label**: "Other (Custom):"
- **Config Key**: `config['vertical_picket_configuration']['cross_section']` (part of group)
- **Default Value**: False (unchecked)
- **Range/Options**: Round, Square, or Other (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects custom cross-section with user-defined specification.
- **Backend Impact**: `VerticalPicketModule` uses custom specification for picket geometry

#### Element: Picket Custom Specification
- **Type**: QLineEdit
- **Label**: No label (part of Other radio group)
- **Config Key**: `config['vertical_picket_configuration']['custom_specification']`
- **Default Value**: "Custom specification"
- **Range/Options**: Any text string
- **Tooltip**: No specific tooltip defined
- **Purpose**: Provides custom specification text when "Other" cross-section is selected.
- **Backend Impact**: `VerticalPicketModule` uses this specification for custom picket generation

### Horizontal Post Configuration Pane

#### Element: Enable Posts
- **Type**: QCheckBox
- **Label**: "Enable Posts"
- **Config Key**: `config['post_configuration']['enabled']`
- **Default Value**: True (checked)
- **Range/Options**: Checked/Unchecked
- **Tooltip**: No specific tooltip defined
- **Purpose**: Enables/disables structural posts for horizontal configuration (future functionality).
- **Backend Impact**: Post module will use this to control post generation (placeholder functionality)

#### Element: Every Tread Spacing
- **Type**: QRadioButton
- **Label**: "Every tread"
- **Config Key**: `config['post_configuration']['spacing']` (part of group)
- **Default Value**: True (checked)
- **Range/Options**: Every tread, Every 2nd, Every 3rd (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets post spacing to every tread in horizontal configuration.
- **Backend Impact**: Post module will place posts at every tread location (future)

#### Element: Every 2nd Spacing
- **Type**: QRadioButton
- **Label**: "Every 2nd"
- **Config Key**: `config['post_configuration']['spacing']` (part of group)
- **Default Value**: False (unchecked)
- **Range/Options**: Every tread, Every 2nd, Every 3rd (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets post spacing to every 2nd tread in horizontal configuration.
- **Backend Impact**: Post module will place posts at every other tread location (future)

#### Element: Every 3rd Spacing
- **Type**: QRadioButton
- **Label**: "Every 3rd"
- **Config Key**: `config['post_configuration']['spacing']` (part of group)
- **Default Value**: False (unchecked)
- **Range/Options**: Every tread, Every 2nd, Every 3rd (mutually exclusive)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets post spacing to every 3rd tread in horizontal configuration.
- **Backend Impact**: Post module will place posts at every third tread location (future)

#### Element: Post Diameter
- **Type**: QLineEdit
- **Label**: "Diameter (inches):"
- **Config Key**: `config['post_configuration']['diameter']`
- **Default Value**: 2.0
- **Range/Options**: 0.25 - 2.0 inches (validated by QDoubleValidator)
- **Tooltip**: No specific tooltip defined
- **Purpose**: Sets the diameter for structural posts in horizontal configuration.
- **Backend Impact**: Post module will use for post geometry (future functionality)

#### Element: Post Material
- **Type**: QComboBox (CenteredComboBox)
- **Label**: "Material:"
- **Config Key**: `config['post_configuration']['material']`
- **Default Value**: "aluminum" (first item)
- **Range/Options**: "aluminum", "steel", "wood", "composite"
- **Tooltip**: No specific tooltip defined
- **Purpose**: Selects material for structural posts in horizontal configuration.
- **Backend Impact**: Post module will use for material properties and rendering (future)

#### Element: Post Position
- **Type**: QComboBox (CenteredComboBox)
- **Label**: "Position:"
- **Config Key**: `config['post_configuration']['position']`
- **Default Value**: "outer_edge" (first item)
- **Range/Options**: "outer_edge", "inner_edge", "center"
- **Tooltip**: No specific tooltip defined
- **Purpose**: Determines radial position for structural posts in horizontal configuration.
- **Backend Impact**: Post module will position posts accordingly (future)

### IBC Compliance Display

#### Element: Picket IBC Warning Label
- **Type**: QLabel
- **Label**: IBC compliance warning text
- **Config Key**: N/A (display only)
- **Default Value**: "⚠ Vertical picket spacing: 18.10\" exceeds 4\" IBC limit. Need 3 more per tread (57 total)"
- **Range/Options**: N/A
- **Tooltip**: No specific tooltip
- **Purpose**: Shows IBC compliance warnings for picket spacing (must be ≤ 4" gap).
- **Backend Impact**: Reflects validation from IBCComplianceModule regarding spacing requirements

#### Element: IBC Note
- **Type**: QLabel
- **Label**: "Note: IBC requires picket gap spacing ≤ 4.0 inches (sphere rule)"
- **Config Key**: N/A (informational only)
- **Default Value**: Fixed text
- **Range/Options**: N/A
- **Tooltip**: No specific tooltip
- **Purpose**: Provides informational note about IBC picket spacing requirements.
- **Backend Impact**: None - informational only

---

## Module Relationships

**Standard Stair Mode** (height ≤ 151"):
- Uses: `VerticalPicketModule` with configuration from vertical pane
- Flow: Basic parameters → Picket configuration → VerticalPicketModule → AutoCAD entities

**Mid-Landing Mode** (height > 151"):
- Uses: `VerticalPicketModule` applied to both upper and lower sections
- Flow: Basic parameters → Picket configuration → VerticalPicketModule (split at mid-landing) → AutoCAD entities

**Future Horizontal Support**:
- Planned: `PostModule` for horizontal railing systems
- Flow: Would use horizontal pane configuration → PostModule → Structural posts

---

## Configuration Data Flow

```
UI Input → config['vertical_picket_configuration']['parameter'] → Module.validate() → Module.generate() → AutoCAD Entity
```

**Example**:
```python
# User enables pickets and sets quantity
config['vertical_picket_configuration']['enabled'] = True
config['vertical_picket_configuration']['quantity'] = 3
config['vertical_picket_configuration']['position'] = "under_handrail"
VerticalPicketModule.generate() uses these values for picket placement
```

---

## Special Behaviors

- **Dynamic Switching**: UI switches between vertical and horizontal panes when style radio buttons are clicked
- **IBC Compliance Monitoring**: Real-time warnings about 4" spacing requirement
- **Cross-Section Controls**: Only one set of dimension controls (diameter/side/custom) is active at a time
- **Quantity Adjustment**: +/- buttons provide quick adjustment of picket quantities
- **Auto-Enable Logic**: Horizontal posts only enabled when horizontal style is selected
- **Theme-Specific Styling**: Uses specific object names for proper dark/light mode styling

---

## Signals & Connections

**Emitted Signals**:
- `parameters_changed` - When any picket parameter changes, carries no data

**Connected Signals**:
- `style_button_group.buttonClicked` → `update_style_view()` - Switches UI panes
- `style_button_group.buttonClicked` → `parameters_changed.emit()` - Notifies of style change
- All input fields → `parameters_changed.emit()` - Notifies when parameters change

---

## User Workflow

1. Toggle "Enable Pickets" to activate the picket system
2. Select "Vertical" or "Horizontal" style (currently only vertical is fully implemented)
3. Adjust picket quantity using the Reset/Auto and +/- buttons
4. Select picket position (under handrail, outside diameter, or custom offset)
5. Choose cross-section type (round, square, or custom) and specify dimensions
6. Monitor IBC compliance warnings for spacing requirements
7. For future horizontal configurations, adjust posts settings in the horizontal pane
8. Values are automatically validated and reported as changes occur

---

## Technical Notes

- The tab uses QStackedWidget for efficient switching between configuration styles
- Only vertical pickets are currently operational, horizontal posts are planned
- The UI includes validation for IBC 4-inch sphere rule compliance
- Theme-specific styling is applied via object names and CSS selectors
- The configuration structure is designed to support both vertical pickets and horizontal posts

---

## Related Documentation

- [Vertical Picket Module Documentation](../../modules/vertical_picket_module.py)
- [Post Module Documentation](../../modules/post_module.py) (future)
- [IBC Compliance Module Documentation](../../modules/ibc_compliance_module.py)