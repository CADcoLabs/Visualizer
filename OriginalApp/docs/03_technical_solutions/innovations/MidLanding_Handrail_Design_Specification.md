# Handrail Module Design Specification

**Date Created**: September 30, 2025
**Date Updated**: September 30, 2025 (Complete rewrite with architectural clarity)
**Purpose**: Implementation specification for both handrail modules
**Status**: Ready for implementation

---

## System Overview

Two independent handrail modules handle different stair configurations:

1. **Standard Handrail Module** (`handrail_standard_module.py`)
   - Single continuous helix for standard stairs
   - Enabled when handrail checkbox is checked AND mid-landing checkbox is NOT checked

2. **Mid-Landing Handrail Module** (`handrail_midlanding_module.py`)
   - Three-segment system: lower helix → horizontal arc → upper helix
   - Enabled when BOTH handrail checkbox AND mid-landing checkbox are checked
   - Required for stairs > 151" per IBC, but user may enable for any height

---

## ⚠️ CRITICAL ARCHITECTURAL REQUIREMENT

### Module Selection Logic

**Standard Handrail Module Enables When:**
- ✅ `handrail_configuration.enabled` = true
- ✅ `basic_parameters.mid_landing_enabled` = false

**Mid-Landing Handrail Module Enables When:**
- ✅ `handrail_configuration.enabled` = true
- ✅ `basic_parameters.mid_landing_enabled` = true

**Both checkboxes must be true for mid-landing handrail to activate, regardless of height.**

---

## Data Flow and Sources

### ⚠️ ABSOLUTE RULE: NO TREAD CALCULATIONS IN HANDRAIL MODULES

**All tread geometry comes from config dictionary, pre-calculated by UI layer.**

### Data Available in Config Dictionary

When the handrail module's `generate_geometry(interface, config)` is called, the config contains:

#### From UI - Basic Parameters (User Input)
```python
config['basic_parameters'] = {
    'overall_height': 152.0,           # User input
    'outside_diameter': 72.0,          # User input
    'center_pole_diameter': 6.625,     # User input
    'total_rotation': 450.0,           # User input
    'mid_landing_enabled': True,       # Checkbox state
    'mid_landing_position': 8          # User input (default: 8)
}
```

#### From UI - Handrail Configuration (User Input)
```python
config['handrail_configuration'] = {
    'enabled': True,                   # Checkbox state
    'height_above_tread': 36.0,       # User input
    'diameter': 1.75,                 # User input
    'material': 'steel',              # User input
    # ... other handrail settings
}
```

#### From UI - Spec Review Calculations (Pre-Calculated)
**These values are calculated by the UI BEFORE generation begins:**
```python
# Available in config (exact keys TBD - verify with actual config structure)
tread_angle = 25.714     # Pre-calculated: total_rotation / number_of_treads
riser_height = 9.500     # Pre-calculated: overall_height / number_of_rises
num_treads = 16          # Pre-calculated by UI
num_rises = 16           # Pre-calculated by UI
```

**Note**: If these specific keys don't exist in config, the handrail module will calculate them FROM the UI inputs, but NEVER independently - always using the UI-provided basic_parameters values.

#### From Orchestrator (After Tread Module Runs)
```python
config['tread_angle'] = 25.714         # Captured by orchestrator line 466
config['tread_data_list'] = [...]      # Captured by orchestrator line 461
```

---

## Point of Beginning (PoB) Calculation

### Core PoB Logic

**PoB positions the helix start point:**
1. Find the leading (radial) edge of the first tread in the flight
2. Rotate **clockwise** (negative direction) by exactly **one tread_angle**
3. This places the helix start one tread ahead, allowing it to rise and meet the first tread's nosing

### Assumption: First Tread Leading Edge at 0°

**For implementation purposes, assume the first (bottom) tread's leading radial edge is at 0°.**

---

## Standard Handrail Module Specification

**File**: `modules/handrail_standard_module.py`

### Single Helix Configuration

**Center Point:**
```python
center = (0.0, 0.0, 0.0)  # At floor level, center pole axis
```

**Helix Radius:**
```python
handrail_radius = (outside_diameter / 2.0) - 0.75  # inches from center
```

**PoB Angle (Starting Angle):**
```python
first_tread_angle = 0.0          # First tread leading edge
pob_angle = 0.0 - tread_angle    # One tread clockwise from first tread
```

**Example**: If tread_angle = 25.714°, then pob_angle = -25.714°

**Helix Height:**
```python
# Pure helix from floor to top - NO height offsets applied
helix_height = overall_height
```

**Number of Turns:**
```python
turns = total_rotation / 360.0   # 450° = 1.25 turns
```

**Termination Angle:**
```python
end_angle = total_rotation       # Helix completes at user's total rotation
```

---

## Mid-Landing Handrail Module Specification

**File**: `modules/handrail_midlanding_module.py`

### Three-Segment System

#### 1. Lower Helix Segment

**Center Point:**
```python
center = (0.0, 0.0, 0.0)  # At floor level, center pole axis
```

**Helix Radius:**
```python
handrail_radius = (outside_diameter / 2.0) - 0.75
```

**PoB Angle (Starting Angle):**
```python
first_tread_angle = 0.0          # First tread leading edge
pob_angle = 0.0 - tread_angle    # One tread clockwise from first tread
```

**Helix Height:**
```python
mid_landing_elevation = overall_height / 2.0
helix_height = mid_landing_elevation  # Helix rises from floor to mid-landing
```

**Number of Turns:**
```python
# Calculate rotation from floor to mid-landing
rotation_to_midlanding = (mid_landing_position - 1) * tread_angle
turns = rotation_to_midlanding / 360.0
```

**Termination Angle:**
```python
# Lower helix terminates where mid-landing begins
end_angle = (mid_landing_position - 1) * tread_angle
```

#### 2. Horizontal Arc Segment (Polyline)

**Purpose**: 90° transition at mid-landing level connecting lower helix exit to upper helix entry

**Radius:**
```python
arc_radius = handrail_radius  # Same as helix radius
```

**Elevation:**
```python
arc_z = mid_landing_elevation  # Constant Z at mid-landing level
```

**Arc Span:**
```python
arc_span = 90.0  # Fixed 90° for landing transition
```

**Start Angle:**
```python
start_angle = (mid_landing_position - 1) * tread_angle  # Where lower helix ended
```

**End Angle:**
```python
end_angle = start_angle + 90.0  # 90° transition
```

**Implementation**: Create as polyline with ~20 segments for smooth curve

#### 3. Upper Helix Segment

**Center Point:**
```python
center = (0.0, 0.0, mid_landing_elevation)  # At mid-landing level
```

**Helix Radius:**
```python
handrail_radius = (outside_diameter / 2.0) - 0.75  # Same as lower helix
```

**PoB Angle (Starting Angle):**
```python
# Find the leading edge of first tread above mid-landing
# Formula: treads before mid-landing × tread_angle + 90° for landing - one tread_angle
first_tread_above_midlanding = (mid_landing_position - 1) * tread_angle + 90.0
pob_angle = first_tread_above_midlanding - tread_angle
```

**Example Calculation**:
- Mid-landing position = 8
- Tread angle = 25.714°
- Treads before mid-landing = 7
- Angle before mid-landing = 7 × 25.714° = 179.998°
- Add 90° for mid-landing = 179.998° + 90° = 269.998°
- PoB = 269.998° - 25.714° = **244.284°**

**Helix Height:**
```python
# Upper helix rises from mid-landing to top
helix_height = overall_height - mid_landing_elevation
```

**Number of Turns:**
```python
# Calculate rotation from mid-landing to top
rotation_after_midlanding = total_rotation - ((mid_landing_position - 1) * tread_angle + 90.0)
turns = rotation_after_midlanding / 360.0
```

**Termination Angle:**
```python
end_angle = total_rotation  # Helix completes at user's total rotation
```

---

## Helix Creation Method

### Use Proven AddHelix Pattern

**Reference**: `docs/03_technical_solutions/innovations/autocad_techniques/HELIX_HANDRAIL_SOLUTION.md`

**AutoCAD Interface Method:**
```python
helix = interface.create_helix(
    center=(x, y, z),
    base_radius=handrail_radius,
    top_radius=handrail_radius,    # Same radius = cylindrical helix
    height=helix_height,
    turns=turns
)
```

**After creation, rotate helix to PoB angle using entity properties or rotation method.**

### VARIANT Handling

**The AutoCAD COM interface requires proper VARIANT array marshalling for coordinates.**

**Reference the breakthrough documents for:**
- VARIANT array creation patterns
- Direct COM API calls (not SendCommand)
- Property manipulation after helix creation
- Mock interface simulation

---

## Module Implementation Requirements

### BaseStairComponent Inheritance

Both modules inherit from `BaseStairComponent`:

```python
class StandardHandrailModule(BaseStairComponent):
    def __init__(self):
        super().__init__()
        self.helix_entity = None

    def validate_parameters(self, config: dict) -> bool:
        """Validate required parameters exist in config."""
        # Check required config keys

    def generate_geometry(self, interface: AutoCADInterface, config: dict) -> bool:
        """Generate single helix handrail."""
        # Implementation

    def cleanup(self, interface: AutoCADInterface) -> bool:
        """Clean up created entities."""
        # Delete helix_entity if exists
```

### File Size Limit

**Target**: Under 500 lines per file
**Maximum**: 500 lines (hard limit per project rules)

### Error Handling

```python
try:
    # Helix creation
    if not success:
        self.logger.error("Failed to create helix")
        return False
except Exception as e:
    self.logger.error(f"Error creating helix: {str(e)}")
    return False
```

### Mock Mode Support

Both modules must work in mock mode (no AutoCAD) for development/testing.

**Mock interface will return mock entities, not actual AutoCAD objects.**

---

## Testing Strategy

### Standard Handrail Test Cases

1. **Test Case 1**: 144" height, 72" diameter, 450° rotation
   - Verify single helix created
   - Verify PoB angle = -tread_angle
   - Verify helix height = 144"

2. **Test Case 2**: Different rotations (360°, 540°)
   - Verify turns calculation correct

### Mid-Landing Handrail Test Cases

1. **Test Case 1**: 152" height, mid-landing position 8
   - Verify 3 segments created (2 helixes + 1 polyline)
   - Verify lower helix PoB = -tread_angle
   - Verify upper helix PoB = ((pos-1) × angle + 90) - angle

2. **Test Case 2**: Different mid-landing positions (6, 10)
   - Verify calculations adjust correctly

---

## Key Verification Points

### Standard Handrail
- ✓ Helix starts one tread_angle clockwise from first tread (0°)
- ✓ Helix rises from floor (Z=0) to overall_height
- ✓ Helix completes at total_rotation degrees
- ✓ No tread calculations in module code

### Mid-Landing Handrail
- ✓ Lower helix starts one tread_angle clockwise from first tread (0°)
- ✓ Lower helix terminates at mid-landing level
- ✓ Horizontal arc connects at mid-landing elevation
- ✓ Upper helix starts one tread_angle clockwise from first tread above mid-landing
- ✓ Upper helix terminates at top landing
- ✓ All three segments share same handrail_radius
- ✓ No tread calculations in module code

---

## Configuration Keys Reference

**Config structure used by handrail modules:**

```python
config = {
    'basic_parameters': {
        'overall_height': float,
        'outside_diameter': float,
        'total_rotation': float,
        'mid_landing_enabled': bool,
        'mid_landing_position': int (default: 8)
    },
    'handrail_configuration': {
        'enabled': bool,
        'height_above_tread': float,
        'diameter': float,
        'material': str
    },
    # From orchestrator after tread module runs:
    'tread_angle': float,  # If available
    'tread_data_list': list  # If available
}
```

---

## Implementation Checklist

Before implementing, verify:

- [ ] **Module gets tread_angle from config** - NOT calculated from scratch
- [ ] **Module uses basic_parameters values** - overall_height, outside_diameter, etc.
- [ ] **Module checks both checkboxes** - handrail enabled AND mid-landing enabled (for mid-landing module)
- [ ] **PoB calculation uses exact formulas** - As specified in this document
- [ ] **First tread assumed at 0°** - No complex tread position lookups
- [ ] **Helix created using proven AddHelix pattern** - Reference HELIX_HANDRAIL_SOLUTION.md
- [ ] **Mock mode supported** - Works without AutoCAD for testing
- [ ] **File size under 500 lines** - Per project requirements
- [ ] **Zero cross-module dependencies** - Only uses config data and interface

**Architectural Principle**: Handrail modules are **consumers** of configuration data, not **calculators** of structural geometry.

---

**Ready for Implementation**: ✅ Yes
**Next Step**: Implement both modules following this specification exactly
