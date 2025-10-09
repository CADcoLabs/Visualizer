# Modular Independence Enforcement Plan

**Date**: September 18, 2025
**Priority**: CRITICAL - Architecture Foundation
**Context**: Preventing cross-module contamination and maintaining UI-first design

## The Problem: Cross-Module Contamination

**Recent Violation**: AI attempted to write tread calculations into handrail module, despite all required data already being available from UI and tread module outputs. This violates the core architectural principle of module independence.

**Why This Matters**:
- Modules become coupled and fail together
- UI cannot function if modules are missing
- Calculations get duplicated across modules
- Testing becomes exponentially complex
- Violates the "simplicity-first" philosophy that made center pole successful

## Core Principle: UI-First Data Flow

```
USER INPUT → UI VALIDATION → CONFIG DICT → MODULE INJECTION → AUTOCAD ENTITIES
```

**Critical Rule**: Modules are CONSUMERS, not PRODUCERS of calculated data. All calculations flow FROM the UI TO the modules, never between modules.

## Enforcement Mechanisms

### 1. Import Restrictions (Immediate)

**FORBIDDEN IMPORTS in modules/**:
```python
# NEVER ALLOWED in any module
from modules.tread_module import *
from modules.handrail_module import *
from modules.* import *
```

**ONLY ALLOWED IMPORTS in modules/**:
```python
# Base class (required)
from core.base_component import BaseStairComponent

# Interface (required)
from core.autocad_interface import AutoCADInterface

# Standard library only
import math, typing, etc.
```

### 2. Configuration-Only Data Sharing

**CORRECT Pattern**: All inter-module data via config dict
```python
# In handrail_module.py - CORRECT
basic_params = config.get("basic_parameters", {})
outside_dia = basic_params.get("outside_diameter")  # From UI
total_rotation = basic_params.get("total_rotation")  # From UI

# WRONG - Don't do this
from modules.tread_module import calculate_tread_angles  # FORBIDDEN
```

### 3. UI Responsibility Matrix

**UI Must Calculate and Provide**:
- All geometric relationships between components
- Derived parameters (walkline radius, tread angles, etc.)
- Cross-component dependencies (picket positions relative to handrails)
- IBC compliance pre-calculations

**Modules Must Only**:
- Validate their specific input parameters
- Generate their specific AutoCAD entities
- Report success/failure status
- Clean up their own entities on failure

### 4. Module Interface Contract

**BaseStairComponent Contract Enforcement**:
```python
def validate_parameters(self, config: Dict[str, Any]) -> bool:
    """ONLY validate config slice for THIS module"""

def generate_geometry(self, autocad_interface, config: Dict[str, Any]) -> bool:
    """ONLY create entities for THIS module using config data"""

def cleanup(self, autocad_interface) -> None:
    """ONLY clean up THIS module's entities"""
```

### 5. Testing Independence Validation

**Module Independence Tests** (Required for all modules):
```python
def test_module_independence():
    """Verify module works with ONLY its config slice"""
    config = {"basic_parameters": {...}, "module_config": {...}}
    module = ModuleClass()
    assert module.validate_parameters(config)
    assert module.generate_geometry(mock_interface, config)
```

**UI-First Tests** (Required):
```python
def test_ui_produces_complete_config():
    """Verify UI generates all data modules need"""
    ui_config = generate_config_from_ui()
    for module in ALL_MODULES:
        assert module.can_validate_with(ui_config)
```

## Implementation Strategy

### Phase 1: Immediate Enforcement (Today)

1. **Audit Current Modules**: Check imports in all `modules/*.py` files
2. **Create Import Linter**: Script to detect forbidden cross-module imports
3. **Document Violations**: List any existing cross-module dependencies

### Phase 2: Architecture Validation (This Week)

1. **UI Calculation Audit**: Verify UI provides all derived parameters
2. **Config Schema Enforcement**: Ensure complete data flow documentation
3. **Module Interface Compliance**: Verify all modules follow contract

### Phase 3: Continuous Enforcement (Ongoing)

1. **Pre-commit Hooks**: Block commits with cross-module imports
2. **CI/CD Integration**: Automated independence testing
3. **Documentation Updates**: Maintain this plan as single source of truth

## Specific Rules for AI Development

### DO:
- Always check `config` dict first for required data
- Assume UI has calculated all geometric relationships
- Use only `basic_parameters` and module-specific config sections
- Fail fast if required config data is missing

### DON'T:
- Import other modules to access their calculations
- Duplicate calculations that should be in UI
- Create geometric dependencies between modules
- Assume you need to calculate what the UI provides

## Success Metrics

1. **Zero Cross-Module Imports**: No `from modules.* import` statements
2. **UI Independence**: UI runs successfully with missing modules
3. **Module Isolation**: Each module passes with only its config slice
4. **Clean Interfaces**: No shared state between modules beyond config

## Recovery from Violations

**If Cross-Module Dependency Found**:
1. **Stop Development**: Don't compound the violation
2. **Extract to UI**: Move calculations to UI layer
3. **Update Config Schema**: Ensure data flows through config
4. **Test Independence**: Verify module works in isolation
5. **Document Fix**: Update this plan with lessons learned

---

**Remember**: The center pole success came from SIMPLE, DIRECT patterns. Module independence is not just architecture - it's the foundation that enables the simplicity-first philosophy that makes this system work.