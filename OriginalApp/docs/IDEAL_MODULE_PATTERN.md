# Ideal Module Pattern

**Reference Implementation**: `modules/handrail_module.py` (320 lines)

The handrail module demonstrates the gold standard for modular independence in the New_UI architecture. After extensive testing and refactoring, it exemplifies the simplicity-first philosophy that drives project success.

## Core Principles

**1. Pure Consumer Pattern**
- Modules consume UI-calculated data via config dict
- No cross-module imports or calculations
- Trust UI has done all the geometric thinking

**2. Single Responsibility**
- One job: transform config data into AutoCAD entities
- No business logic beyond parameter validation
- No geometric relationships with other components

**3. Clean Interface Contract**
```python
def validate_parameters(config) -> bool     # Validate only your slice
def generate_geometry(interface, config)    # Create only your entities
def cleanup(interface) -> None              # Clean only your entities
```

## What Good Modules Look Like

**File Size**: <500 lines (handrail: 320 lines)

**Imports**: Only from `core/` - never `from modules.*`

**Data Flow**: UI → config dict → module → AutoCAD entities

**Dependencies**: Zero runtime coupling between modules

## Anti-Patterns to Avoid

❌ **Cross-Module Imports**
```python
from modules.tread_module import calculate_angles  # FORBIDDEN
```

❌ **Duplicate Calculations**
```python
# Don't recalculate what UI provides
tread_angle = total_rotation / num_treads  # UI already calculated this
```

❌ **Business Logic**
```python
# Modules don't make design decisions
if height > 151:
    add_mid_landing()  # This belongs in UI/orchestrator
```

## The Handrail Success Pattern

1. **Receives** basic parameters from UI (diameter, height, rotation)
2. **Validates** only handrail-specific constraints
3. **Generates** helix geometry using interface methods
4. **Reports** success/failure with entity count
5. **Cleans up** only its entities on failure

## Testing Independence

Every module should pass:
- Import in isolation ✓
- Validate with config slice only ✓
- Generate with mock interface ✓
- Work identically in real AutoCAD ✓

## The Big Picture

Modules are **dumb geometry generators**. Intelligence lives in the UI. This separation enables:
- UI can run without modules present
- Modules fail independently without cascade
- Testing is straightforward and isolated
- Adding new modules doesn't break existing ones

Follow the handrail pattern: be simple, be focused, trust the UI.