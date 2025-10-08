# AI Execution Prompt: VISUALIZER Project Implementation

**Date Created**: October 8, 2025
**Purpose**: Complete instructions for AI assistant to begin implementing the VISUALIZER project
**Target**: Phase 1 implementation with foundation for subsequent phases

---

## 🎯 MISSION BRIEFING

You are an AI assistant tasked with implementing the **VISUALIZER** project - a standalone 3D visualization tool for custom aluminum spiral staircases using free/open-source technology (CadQuery + PyVista + PySide6).

**Project Goal**: Enable non-CAD stakeholders (estimators, project managers, sales team, fabrication staff) to visualize spiral stair designs without AutoCAD licenses.

**Your Role**: Implement the foundation (Phase 1) and prepare the codebase for subsequent phases.

---

## 📚 REQUIRED READING (IN ORDER)

Before beginning implementation, thoroughly read these documents in your workspace:

### 1. Project Documentation (VISUALIZER folder)
- **`VISUALIZER/Project_Genesis.md`** - Mission, philosophy, architecture, constraints
- **`VISUALIZER/README.md`** - Quick start, project structure, usage guide
- **`VISUALIZER/session_handoff.md`** - Current status, phase breakdown, next steps

### 2. Implementation Guides (Parent directory)
- **`visualizer.md`** - Complete implementation guide (all phases in one document)
- **`visualizer_part1.md`** - Detailed guide for Phases 1-2
- **`visualizer_part2.md`** - Detailed guide for Phases 3-5

### 3. Reference Code (New_UI project)
- **`modules/handrail_standard_module.py`** - Example of helix calculations
- **`modules/tread_module.py`** - Example of tread positioning
- **`modules/vertical_picket_module.py`** - Example of IBC spacing calculations
- **`Original_UnAltered/`** - Proven working algorithms (DO NOT MODIFY)

---

## 🚀 YOUR IMMEDIATE TASK: PHASE 1 IMPLEMENTATION

### Phase 1 Objective

Extract pure mathematical geometry calculations from New_UI's AutoCAD modules into a shared `geometry_calculator.py` module with **ZERO dependencies on AutoCAD or CadQuery**.

**Success Criteria**:
- ✅ All functions are pure Python (math, typing modules only)
- ✅ Functions accept config dictionaries, return Python data structures (tuples, lists, dicts)
- ✅ 100% test coverage with pytest
- ✅ Identical results to New_UI's AutoCAD calculations

---

## 📋 STEP-BY-STEP IMPLEMENTATION PLAN

### Step 1: Environment Setup

```bash
# Navigate to VISUALIZER directory
cd VISUALIZER

# Install dependencies
pip install -r requirements.txt

# Verify installation (script to be created in Step 2)
python test_visualizer_deps.py
```

**Verification**: All imports successful, CadQuery and PyVista versions displayed.

---

### Step 2: Create Dependency Verification Script

**Create**: `VISUALIZER/test_visualizer_deps.py`

**Reference**: See `visualizer_part1.md` Section 4.4 for complete script code.

**Key Functions**:
- `test_imports()` - Verify CadQuery, PyVista, pyvistaqt, PySide6 import
- `test_basic_functionality()` - Test basic CadQuery and PyVista operations

**Test Command**: `python test_visualizer_deps.py`

**Expected Output**:
```
✅ CadQuery 2.4.0
✅ PyVista 0.43.0
✅ pyvistaqt installed
✅ PySide6 (Qt6) available
✅ CadQuery geometry creation works (X vertices)
✅ PyVista mesh creation works (X points)

✅ All tests passed! Ready to implement visualizer.
```

---

### Step 3: Create Shared Geometry Module Structure

```bash
# Create directories
mkdir -p VISUALIZER/shared
mkdir -p VISUALIZER/tests

# Create __init__.py files
touch VISUALIZER/shared/__init__.py
touch VISUALIZER/tests/__init__.py
```

---

### Step 4: Implement Shared Geometry Calculator

**Create**: `VISUALIZER/shared/geometry_calculator.py`

**Reference**: See `visualizer_part1.md` Section 5.3 for complete implementation.

**Required Classes and Methods**:

#### Class 1: `SpiralStairGeometry`

```python
class SpiralStairGeometry:
    """Pure mathematical calculations for spiral stair components."""

    @staticmethod
    def calculate_helix_points(
        radius: float,
        height: float,
        total_rotation_degrees: float,
        steps: int = 100
    ) -> List[Tuple[float, float, float]]:
        """Calculate 3D points along a helix path."""
        # Implementation: See visualizer_part1.md lines 471-511
        pass

    @staticmethod
    def calculate_tread_positions(
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Calculate position and rotation for each tread."""
        # Implementation: See visualizer_part1.md lines 514-585
        pass

    @staticmethod
    def calculate_vertical_picket_spacing(
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate optimal vertical picket spacing per IBC 4-inch sphere rule."""
        # Implementation: See visualizer_part1.md lines 588-637
        pass

    @staticmethod
    def calculate_landing_arc_points(
        radius: float,
        arc_angle_degrees: float,
        steps: int = 20
    ) -> List[Tuple[float, float]]:
        """Calculate 2D points along an arc (for landing platform outline)."""
        # Implementation: See visualizer_part1.md lines 640-672
        pass
```

#### Class 2: `IBCCompliance`

```python
class IBCCompliance:
    """IBC building code compliance calculations."""

    # IBC 2021 code requirements
    MAX_PICKET_GAP = 4.0  # inches (4-inch sphere rule)
    MIN_TREAD_DEPTH = 6.75  # inches
    MAX_RISER_HEIGHT = 9.5  # inches
    MIN_HEADROOM = 80.0  # inches

    @staticmethod
    def check_picket_spacing(spacing: float) -> Tuple[bool, str]:
        """Check if picket spacing meets IBC requirements."""
        # Implementation: See visualizer_part1.md lines 684-700
        pass

    @staticmethod
    def check_tread_depth(depth: float) -> Tuple[bool, str]:
        """Check if tread depth meets IBC requirements."""
        # Implementation: See visualizer_part1.md lines 703-711
        pass

    @staticmethod
    def check_riser_height(height: float) -> Tuple[bool, str]:
        """Check if riser height meets IBC requirements."""
        # Implementation: See visualizer_part1.md lines 714-722
        pass
```

**Critical Requirements**:
- ✅ **NO imports** except: `import math`, `from typing import List, Tuple, Dict, Any`
- ✅ All functions are **pure** (no side effects, deterministic)
- ✅ Comprehensive **docstrings** with examples
- ✅ Type hints for all parameters and returns

---

### Step 5: Create Unit Tests

**Create**: `VISUALIZER/tests/test_geometry_calculator.py`

**Reference**: See `visualizer_part1.md` Section 5.3 (Step 3) for complete test code.

**Required Test Classes**:

```python
import pytest
import math
from shared.geometry_calculator import SpiralStairGeometry, IBCCompliance


class TestHelixCalculations:
    """Test helix point calculations."""

    def test_helix_basic(self):
        """Test basic helix generation."""
        # Implementation: See visualizer_part1.md lines 740-751
        pass

    def test_helix_multiple_turns(self):
        """Test helix with multiple turns."""
        # Implementation: See visualizer_part1.md lines 753-765
        pass


class TestTreadPositions:
    """Test tread position calculations."""

    def test_tread_count(self):
        """Test correct number of treads."""
        # Implementation: See visualizer_part1.md lines 771-784
        pass

    def test_tread_rotation(self):
        """Test tread angular spacing."""
        # Implementation: See visualizer_part1.md lines 786-803
        pass


class TestIBCCompliance:
    """Test IBC compliance checks."""

    def test_picket_spacing_compliant(self):
        """Test compliant picket spacing."""
        # Implementation: See visualizer_part1.md lines 809-813
        pass

    def test_picket_spacing_noncompliant(self):
        """Test non-compliant picket spacing."""
        # Implementation: See visualizer_part1.md lines 815-818
        pass
```

**Run Tests**:
```bash
pytest VISUALIZER/tests/test_geometry_calculator.py -v
```

**Expected Output**: All tests pass with 100% coverage.

---

### Step 6: Extract Additional Geometry from New_UI (Optional for Phase 1)

If time permits, extract geometry from remaining New_UI modules:

**From `modules/center_pole_module.py`**:
- Extract cylinder dimension calculations

**From `modules/handrail_midlanding.py`**:
- Extract compound helix logic for mid-landing stairs

**From `modules/horizontal_picket_standard_module.py`**:
- Extract horizontal helix spacing logic

**From `modules/ibc_compliance_module.py`**:
- Extract complete compliance validation suite

**Add corresponding unit tests for each extraction.**

---

## 🎯 PHASE 1 COMPLETION CHECKLIST

Before considering Phase 1 complete, verify:

- [ ] `test_visualizer_deps.py` created and all checks pass
- [ ] `shared/` directory created with `__init__.py`
- [ ] `shared/geometry_calculator.py` created with:
  - [ ] `SpiralStairGeometry` class implemented
  - [ ] `calculate_helix_points()` implemented and tested
  - [ ] `calculate_tread_positions()` implemented and tested
  - [ ] `calculate_vertical_picket_spacing()` implemented and tested
  - [ ] `calculate_landing_arc_points()` implemented and tested
  - [ ] `IBCCompliance` class implemented
  - [ ] `check_picket_spacing()` implemented and tested
  - [ ] `check_tread_depth()` implemented and tested
  - [ ] `check_riser_height()` implemented and tested
- [ ] `tests/` directory created with `__init__.py`
- [ ] `tests/test_geometry_calculator.py` created with:
  - [ ] `TestHelixCalculations` class with 2+ tests
  - [ ] `TestTreadPositions` class with 2+ tests
  - [ ] `TestIBCCompliance` class with 2+ tests
- [ ] All tests pass: `pytest VISUALIZER/tests/ -v`
- [ ] No AutoCAD or CadQuery imports in `geometry_calculator.py`
- [ ] All functions have type hints and docstrings
- [ ] `session_handoff.md` updated with Phase 1 completion status

---

## 📝 DEVELOPMENT PRINCIPLES (MUST FOLLOW)

### Core Philosophy

1. **Simplicity First**: Trust working code over architectural perfection
2. **Extract, Don't Duplicate**: Reuse New_UI's proven calculations
3. **Test Thoroughly**: Unit tests for all geometry calculations
4. **Document Truthfully**: Never misrepresent progress or status
5. **Maintain Independence**: Zero cross-module dependencies

### Code Quality Standards

- **PEP 8** compliance for Python formatting
- **Type hints** for all function signatures
- **Docstrings** with examples for all public methods
- **Descriptive names** for variables and functions
- **No magic numbers** - use named constants

### Testing Requirements

- **Unit tests** for all geometry calculations
- **Integration tests** once modules are created (Phase 2)
- **Visual tests** for rendering (Phase 3)
- **Performance benchmarks** (sub-5 second target)

---

## 🚨 CRITICAL CONSTRAINTS

### Non-Negotiables

1. **Zero AutoCAD Dependency**: `geometry_calculator.py` must have NO AutoCAD imports
2. **Pure Functions**: All geometry calculations must be deterministic and side-effect-free
3. **Identical Results**: Shared calculations must produce identical results to New_UI
4. **File Organization**: No Python files in VISUALIZER root (use appropriate subdirectories)
5. **Truth in Documentation**: NEVER misrepresent project status in `session_handoff.md`

### Things You Should NOT Do

- ❌ Modify New_UI's existing modules (only extract/reference)
- ❌ Add AutoCAD or CadQuery imports to `geometry_calculator.py`
- ❌ Skip writing unit tests
- ❌ Commit code without running tests
- ❌ Update `session_handoff.md` with false progress claims

---

## 📚 REFERENCE MATERIALS

### Implementation Guide Sections

**For Phase 1 Implementation**:
- `visualizer_part1.md` Section 5: "Phase 1: Extract Geometry Logic"
  - Lines 419-836: Complete implementation guide with code examples
  - Lines 451-722: Full `geometry_calculator.py` implementation
  - Lines 726-820: Complete unit test implementation

**For Understanding Architecture**:
- `visualizer_part1.md` Section 3: "Architecture Design"
  - Lines 187-269: Current vs. new architecture diagrams
  - Lines 245-269: Directory structure after implementation

**For Technology Stack**:
- `visualizer_part1.md` Section 2: "Technology Stack Explained"
  - Lines 65-183: CadQuery, PyVista, pyvistaqt explanations

### New_UI Reference Files

**Geometry Source**:
- `../modules/handrail_standard_module.py` - Helix calculations (study but don't copy AutoCAD-specific code)
- `../modules/tread_module.py` - Tread positioning (extract the math, not the COM API calls)
- `../modules/vertical_picket_module.py` - IBC spacing (extract the calculation logic)

**Proven Algorithms**:
- `../Original_UnAltered/` - Working implementations (reference ONLY, do not modify)

---

## 🎓 EXAMPLE WORKFLOW

### Example: Implementing `calculate_helix_points()`

**Step 1**: Study New_UI's helix implementation
```python
# From ../modules/handrail_standard_module.py (AutoCAD version)
# STUDY ONLY - Extract the MATH, not the COM API
```

**Step 2**: Extract pure math to shared module
```python
# VISUALIZER/shared/geometry_calculator.py
@staticmethod
def calculate_helix_points(
    radius: float,
    height: float,
    total_rotation_degrees: float,
    steps: int = 100
) -> List[Tuple[float, float, float]]:
    """
    Calculate 3D points along a helix path.

    Args:
        radius: Helix radius in inches
        height: Total helix height in inches
        total_rotation_degrees: Total rotation (e.g., 450 for 1.25 turns)
        steps: Number of points to calculate (more = smoother)

    Returns:
        List of (x, y, z) tuples representing helix points

    Example:
        >>> points = SpiralStairGeometry.calculate_helix_points(
        ...     radius=35.625, height=180.0, total_rotation_degrees=450.0, steps=100
        ... )
        >>> len(points)
        100
        >>> points[0]  # Start point
        (35.625, 0.0, 0.0)
    """
    points = []
    total_rotation_radians = math.radians(total_rotation_degrees)

    for i in range(steps):
        t = i / (steps - 1)  # Parameter from 0 to 1
        angle = total_rotation_radians * t
        z = height * t
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        points.append((x, y, z))

    return points
```

**Step 3**: Write comprehensive tests
```python
# VISUALIZER/tests/test_geometry_calculator.py
def test_helix_basic(self):
    """Test basic helix generation."""
    points = SpiralStairGeometry.calculate_helix_points(
        radius=36.0,
        height=120.0,
        total_rotation_degrees=360.0,
        steps=100
    )

    assert len(points) == 100
    assert points[0] == pytest.approx((36.0, 0.0, 0.0), abs=0.01)
    assert points[-1][2] == pytest.approx(120.0, abs=0.01)
```

**Step 4**: Run tests and verify
```bash
pytest VISUALIZER/tests/test_geometry_calculator.py::TestHelixCalculations::test_helix_basic -v
```

**Step 5**: Repeat for all functions

---

## 🎯 SUCCESS CRITERIA FOR PHASE 1

### Functional Success

- ✅ All geometry calculator functions implemented
- ✅ All unit tests pass (100% success rate)
- ✅ No AutoCAD or CadQuery imports in shared module
- ✅ Identical results to New_UI calculations (verified by tests)

### Code Quality Success

- ✅ All functions have type hints
- ✅ All functions have docstrings with examples
- ✅ PEP 8 compliance
- ✅ No magic numbers (use named constants)

### Documentation Success

- ✅ `session_handoff.md` updated with:
  - Phase 1 completion status
  - Test results summary
  - Any issues encountered
  - Next steps for Phase 2
- ✅ Truthful representation of progress (no exaggeration)

---

## 📞 NEXT STEPS AFTER PHASE 1

Once Phase 1 is complete and all checks pass:

1. **Update Documentation**:
   - Mark Phase 1 as complete in `session_handoff.md`
   - Document any deviations from plan
   - List Phase 2 immediate next steps

2. **Commit Changes**:
   ```bash
   git add VISUALIZER/shared/ VISUALIZER/tests/ VISUALIZER/test_visualizer_deps.py
   git commit -m "feat: Phase 1 complete - shared geometry calculator implemented"
   ```

3. **Prepare for Phase 2**:
   - Review `visualizer_part1.md` Section 6: "Phase 2: Create CadQuery Modules"
   - Familiarize with CadQuery API basics (helix, sweep, extrude, box)
   - Plan module implementation order (simplest first: center pole, treads, landing)

---

## ⚠️ IMPORTANT REMINDERS

### When You Get Stuck

1. **Consult Implementation Guides**: `visualizer_part1.md` has complete code examples
2. **Reference New_UI**: Study working modules, extract math only
3. **Ask for Clarification**: Don't guess - ask the user
4. **Study Original_UnAltered**: Proven algorithms for reference

### Common Pitfalls to Avoid

- ❌ Copying AutoCAD COM API calls into shared module
- ❌ Making assumptions about geometry without testing
- ❌ Skipping unit tests to "move faster"
- ❌ Updating documentation before verifying code works
- ❌ Using magic numbers instead of named constants

### Quality Over Speed

- ⏰ Take time to write proper tests
- ⏰ Take time to write clear docstrings
- ⏰ Take time to verify calculations match New_UI
- ⏰ Take time to update documentation truthfully

---

## 🎉 YOU'RE READY TO BEGIN!

You now have everything needed to implement Phase 1:

- ✅ Complete project context (`Project_Genesis.md`, `README.md`)
- ✅ Detailed implementation guide (`visualizer_part1.md`)
- ✅ Reference code (New_UI modules)
- ✅ Step-by-step instructions (this document)
- ✅ Success criteria and quality standards

**Start with Step 1: Environment Setup**

Good luck! The implementation guides are comprehensive and detailed. Follow them closely, test thoroughly, and document truthfully.

---

**Document Version**: 1.0
**Created**: October 8, 2025
**Last Updated**: October 8, 2025
**Phase Target**: Phase 1 - Extract Geometry Logic
