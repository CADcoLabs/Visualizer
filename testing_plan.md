# VISUALIZER Project Testing Plan

## Overview

This testing plan ensures the VISUALIZER project maintains its core architectural principle of **100% modular independence** while delivering reliable, performant, and visually accurate 3D spiral staircase visualization.

**Testing Philosophy**: Each module must be testable in complete isolation, with zero runtime dependencies on other modules. Tests must validate both technical correctness and architectural compliance.

---

## 1. Testing Strategy

### Primary Objectives
1. **Verify Modular Independence** - Confirm zero cross-module dependencies at runtime
2. **Validate Mathematical Accuracy** - Ensure geometry calculations match OriginalApp's proven algorithms
3. **Confirm Visual Quality** - Validate rendering meets presentation standards
4. **Measure Performance** - Enforce sub-5 second generation time requirement
5. **Ensure Robustness** - Verify error handling and edge cases

### Testing Pyramid
```
                    ┌──────────────┐
                    │  E2E Tests   │  (10% - Full workflow validation)
                    └──────────────┘
                ┌────────────────────┐
                │ Integration Tests  │  (20% - Module combinations)
                └────────────────────┘
            ┌──────────────────────────┐
            │    Unit Tests            │  (70% - Individual components)
            └──────────────────────────┘
```

---

## 2. Test Categories and Requirements

### 2.1 Shared Geometry Calculator Tests (`shared/geometry_calculator.py`)

**Purpose**: Validate pure mathematical calculations with zero dependencies

**Test Coverage Requirements**: 100% of all functions

**Test Classes**:
1. **TestHelixCalculations**
   - Helix point generation at various rotations (90°, 180°, 270°, 360°+)
   - Consistency between clockwise and counter-clockwise
   - Edge cases: single point, zero radius, extreme rotations
   - Validation: Points lie on cylindrical surface within tolerance

2. **TestTreadPositioning**
   - Tread placement along helix path
   - Tread count validation (min: 2, max: 100)
   - Even distribution verification
   - Angular positioning accuracy
   - Edge cases: overlapping treads, minimum spacing

3. **TestVerticalPicketSpacing**
   - 4-inch sphere rule compliance (IBC requirement)
   - Maximum picket spacing optimization
   - Variable tread width handling
   - Edge cases: very narrow/wide treads

4. **TestLandingArcCalculations**
   - Arc start/end angle computation
   - Chord length calculations
   - Landing position at helix termination
   - Edge cases: zero-degree landing, full-circle landing

5. **TestIBCCompliance**
   - Minimum tread depth validation (7.5 inches at walk line)
   - Maximum riser height validation (9.5 inches)
   - 4-inch sphere rule enforcement
   - Handrail height requirements (34-38 inches)
   - Edge cases: boundary values, extreme configurations

**File**: `tests/test_geometry_calculator.py`

**Success Criteria**:
- All calculations within 0.001 inch tolerance
- Zero external dependencies (no AutoCAD, no CadQuery)
- Execution time < 100ms for entire test suite
- 100% code coverage

---

### 2.2 CadQuery Module Tests (9 Independent Modules)

**Purpose**: Verify each module generates correct geometry in complete isolation

**Test Coverage Requirements**: All 9 modules with identical test structure

**Standard Test Template for Each Module**:

```python
class TestModuleName:
    def test_module_independence(self):
        """Verify module imports only shared/geometry_calculator.py"""
        # Parse module imports, assert no cross-module dependencies

    def test_generate_geometry_returns_assembly(self):
        """Verify generate_geometry() returns CadQuery Assembly"""
        # Call with valid config, assert Assembly type

    def test_parameter_validation(self):
        """Verify validate_parameters() catches invalid inputs"""
        # Test missing parameters, invalid types, out-of-range values

    def test_geometry_accuracy(self):
        """Verify generated geometry matches shared calculator expectations"""
        # Compare dimensions, positions, counts with geometry_calculator output

    def test_edge_cases(self):
        """Test boundary conditions and extreme values"""
        # Minimum/maximum parameter values, zero values, negative values

    def test_performance(self):
        """Verify generation time meets performance targets"""
        # Assert generation < 1 second for typical config
```

**Modules to Test**:
1. `center_pole_module_cq.py` - Center pole with mounting plate
2. `tread_module_cq.py` - Tread positioning and geometry
3. `landing_module_cq.py` - Landing platform generation
4. `handrail_standard_module_cq.py` - Standard helical handrail
5. `handrail_midlanding_module_cq.py` - Mid-landing handrail transitions
6. `vertical_picket_module_cq.py` - Vertical picket generation and spacing
7. `horizontal_picket_standard_module_cq.py` - Horizontal picket standard sections
8. `horizontal_picket_midlanding_module_cq.py` - Horizontal picket landing sections
9. `ibc_compliance_module_cq.py` - Compliance visualization/validation

**File**: `tests/test_cadquery_modules.py`

**Success Criteria**:
- Each module tested independently (no shared test fixtures between modules)
- Zero cross-module imports detected
- All geometry dimensions match geometry_calculator within 0.01 inch
- Generation time < 1 second per module
- Proper error handling for invalid configurations

---

### 2.3 Visualizer Interface Tests (`core/visualizer_interface.py`)

**Purpose**: Validate CadQuery-to-PyVista conversion and rendering

**Test Classes**:

1. **TestCadQueryConversion**
   - CadQuery Assembly → PyVista PolyData conversion
   - Mesh integrity validation (no holes, proper normals)
   - Multi-component assembly handling
   - Edge cases: empty assembly, very large assemblies

2. **TestMaterialPresets**
   - Brushed aluminum material properties
   - Anodized aluminum appearance
   - Painted finishes
   - Galvanized steel
   - Custom material creation

3. **TestLightingPresets**
   - Studio three-point lighting
   - Outdoor sunlight simulation
   - Presentation front-lighting
   - Custom lighting positions and intensities

4. **TestCameraControls**
   - Rotation (mouse drag)
   - Zoom (mouse wheel)
   - Pan (shift + drag)
   - Reset to default view
   - Saved camera positions

5. **TestExportFunctionality**
   - Screenshot export (PNG, JPEG)
   - High-resolution rendering
   - 3D model export (STL, OBJ, PLY)
   - Batch export operations

6. **TestOffScreenRendering**
   - Headless rendering for CI/CD
   - Screenshot generation without GUI
   - Performance in headless mode

**File**: `tests/test_visualizer_interface.py`

**Success Criteria**:
- All conversions preserve geometry accuracy
- Materials render correctly (visual validation)
- Export files are valid and loadable
- Off-screen rendering works in test environment
- Rendering time < 2 seconds for typical stair

---

### 2.4 Integration Tests

**Purpose**: Validate module combinations and full pipeline

**Test Scenarios**:

1. **TestFullStairGeneration**
   - Generate complete stair from default configuration
   - Verify all 9 modules contribute to final assembly
   - Validate assembly completeness (no missing components)
   - Performance: Sub-5 second total generation time

2. **TestModuleCombinations**
   - Center pole + treads
   - Treads + handrail
   - Handrail + vertical pickets
   - All combinations of standard vs. midlanding modules
   - Verify no geometric conflicts/overlaps

3. **TestConfigurationVariations**
   - Small stair (6 treads, 180° rotation)
   - Medium stair (12 treads, 360° rotation)
   - Large stair (20 treads, 540° rotation)
   - Clockwise vs. counter-clockwise
   - With/without landing platform
   - Various diameter configurations (36", 48", 60", 72")

4. **TestEndToEndWorkflow**
   - User config → geometry calculation → CadQuery generation → PyVista rendering → screenshot export
   - Config changes trigger regeneration
   - Export pipeline validation
   - Error propagation from modules to UI

**File**: `tests/test_integration.py`

**Success Criteria**:
- Complete stair generated in < 5 seconds
- All module combinations work correctly
- Configuration changes properly trigger updates
- No memory leaks in regeneration cycles

---

### 2.5 Visual Quality Tests

**Purpose**: Validate rendering output meets presentation standards

**Test Approach**: Screenshot comparison with reference images

**Test Cases**:

1. **TestReferenceRenderings**
   - Generate rendering with known configuration
   - Compare screenshot to reference image
   - Allow tolerance for minor rendering variations
   - Validate: lighting, materials, camera angle

2. **TestMaterialAppearance**
   - Brushed aluminum shows directional grain
   - Anodized shows proper color/finish
   - Painted finishes show matte appearance
   - Galvanized shows metallic sheen

3. **TestLightingQuality**
   - No overexposed highlights
   - No completely black shadows
   - Proper edge definition
   - Realistic metallic reflections

**File**: `tests/test_visual_quality.py`

**Success Criteria**:
- Reference image match > 95% similarity
- Materials visually distinguishable
- Lighting meets professional presentation standards
- Edge cases handled gracefully (extreme zooms, rotations)

---

### 2.6 Performance Benchmarks

**Purpose**: Enforce sub-5 second generation requirement

**Benchmark Tests**:

1. **TestGeometryCalculationSpeed**
   - Shared geometry calculator execution time
   - Target: < 100ms for typical configuration

2. **TestCadQueryGenerationSpeed**
   - Individual module generation time
   - Target: < 1 second per module
   - All 9 modules combined: < 3 seconds

3. **TestRenderingSpeed**
   - CadQuery → PyVista conversion time
   - Initial rendering time
   - Target: < 2 seconds total

4. **TestEndToEndPerformance**
   - Config → final rendered display
   - Target: < 5 seconds total
   - Test with various configurations (small, medium, large)

5. **TestRegenerationSpeed**
   - Config change → updated rendering
   - Target: < 3 seconds (cached geometry where possible)

**File**: `tests/test_performance.py`

**Success Criteria**:
- All benchmarks meet or exceed target times
- Performance consistent across different configurations
- No performance regression between releases
- Memory usage remains stable during regeneration

---

### 2.7 UI Integration Tests

**Purpose**: Validate PySide6 UI integration with rendering pipeline

**Test Cases**:

1. **TestPyVistaEmbedding**
   - pyvistaqt BackgroundPlotter integration
   - Widget resizing behavior
   - Multi-window support

2. **TestUserControls**
   - Input field validation
   - Slider behavior
   - Checkbox state management
   - Mode switching (AutoCAD vs. Preview)

3. **TestPreferencesManagement**
   - Theme selection persistence
   - View options saving/loading
   - Default configuration restoration
   - User preference validation

4. **TestExportDialogs**
   - Screenshot save dialog
   - 3D model export dialog
   - File format selection
   - Export progress indication

**File**: `tests/test_ui_integration.py`

**Success Criteria**:
- All UI controls update rendering correctly
- Preferences persist across sessions
- Export dialogs function properly
- No UI freezing during generation (proper threading)

---

### 2.8 Regression Tests

**Purpose**: Ensure changes don't break existing functionality

**Test Strategy**: Maintain golden reference outputs

**Test Cases**:

1. **TestGeometryRegression**
   - Compare geometry_calculator outputs to baseline
   - Detect unintended changes to mathematical calculations
   - Version-to-version consistency

2. **TestVisualRegression**
   - Compare renderings to reference images
   - Detect visual changes from code modifications
   - Material/lighting consistency

3. **TestPerformanceRegression**
   - Compare benchmark times to baseline
   - Alert on performance degradation > 10%
   - Track performance trends over time

**File**: `tests/test_regression.py`

**Success Criteria**:
- No unexpected changes to geometry calculations
- Visual output remains consistent (within tolerance)
- Performance maintains or improves
- Breaking changes are intentional and documented

---

## 3. Test Organization and Structure

### Directory Structure
```
tests/
├── __init__.py
├── conftest.py                      # Shared pytest fixtures
├── test_geometry_calculator.py      # Shared math tests (12+ tests)
├── test_cadquery_modules.py         # All 9 module tests (54+ tests)
├── test_visualizer_interface.py     # Rendering tests (15+ tests)
├── test_integration.py              # Integration tests (10+ tests)
├── test_visual_quality.py           # Visual validation (8+ tests)
├── test_performance.py              # Performance benchmarks (5+ tests)
├── test_ui_integration.py           # UI tests (10+ tests)
├── test_regression.py               # Regression tests (5+ tests)
├── fixtures/
│   ├── test_configs/                # Standard test configurations
│   │   ├── small_stair.json
│   │   ├── medium_stair.json
│   │   ├── large_stair.json
│   │   ├── clockwise.json
│   │   ├── counter_clockwise.json
│   │   └── with_landing.json
│   ├── reference_images/            # Golden reference renderings
│   │   ├── default_view.png
│   │   ├── brushed_aluminum.png
│   │   ├── studio_lighting.png
│   │   └── ...
│   └── reference_geometries/        # Baseline geometry outputs
│       └── geometry_baselines.json
└── utils/
    ├── test_helpers.py              # Common test utilities
    ├── image_comparison.py          # Screenshot comparison tools
    └── performance_logger.py        # Benchmark logging
```

### Shared Fixtures (`conftest.py`)
```python
@pytest.fixture
def basic_config():
    """Minimal valid stair configuration"""
    return {...}

@pytest.fixture
def typical_config():
    """Standard 12-tread stair configuration"""
    return {...}

@pytest.fixture
def geometry_calculator():
    """Shared geometry calculator instance"""
    return GeometryCalculator()

@pytest.fixture
def mock_visualizer():
    """Mock visualizer for testing without full rendering"""
    return MockVisualizer()

# NO shared fixtures between modules - each module must be testable independently
```

---

## 4. Testing Commands

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test Categories
```bash
# Geometry calculator only
pytest tests/test_geometry_calculator.py -v

# CadQuery modules only
pytest tests/test_cadquery_modules.py -v

# Visualizer interface only
pytest tests/test_visualizer_interface.py -v

# Integration tests only
pytest tests/test_integration.py -v

# Performance benchmarks only
pytest tests/test_performance.py -v

# Skip visual tests (for CI/CD without display)
pytest tests/ -k "not visual" -v

# Skip performance tests (for quick validation)
pytest tests/ -k "not performance" -v
```

### Coverage Reports
```bash
# Full coverage report
pytest tests/ --cov=shared --cov=modules_preview --cov=core -v

# HTML coverage report
pytest tests/ --cov=shared --cov=modules_preview --cov=core --cov-report=html

# Coverage with missing lines
pytest tests/ --cov=shared --cov=modules_preview --cov=core --cov-report=term-missing
```

### Performance Benchmarking
```bash
# Run benchmarks with timing output
pytest tests/test_performance.py -v --durations=0

# Generate performance report
pytest tests/test_performance.py --benchmark-only --benchmark-autosave
```

---

## 5. Coverage Requirements

### Minimum Coverage Targets
- **shared/geometry_calculator.py**: 100% coverage
- **modules_preview/*.py**: 95% coverage (each module)
- **core/visualizer_interface.py**: 90% coverage
- **core/UI/*.py**: 80% coverage (UI code harder to test)
- **Overall Project**: 85% coverage

### Coverage Exclusions
- Debug/logging statements
- Abstract base class definitions
- Explicitly marked `# pragma: no cover` sections

---

## 6. Test Data and Fixtures

### Standard Test Configurations

**Small Stair** (`fixtures/test_configs/small_stair.json`):
```json
{
  "outside_diameter": 48.0,
  "tread_count": 6,
  "total_rotation": 180.0,
  "rotation_direction": "clockwise",
  "has_landing": false
}
```

**Medium Stair** (`fixtures/test_configs/medium_stair.json`):
```json
{
  "outside_diameter": 60.0,
  "tread_count": 12,
  "total_rotation": 360.0,
  "rotation_direction": "clockwise",
  "has_landing": false
}
```

**Large Stair** (`fixtures/test_configs/large_stair.json`):
```json
{
  "outside_diameter": 72.0,
  "tread_count": 20,
  "total_rotation": 540.0,
  "rotation_direction": "clockwise",
  "has_landing": true
}
```

### Reference Image Generation
- Generate reference images using known-good code version
- Store in `tests/fixtures/reference_images/`
- Version control with Git LFS (large binary files)
- Regenerate when intentional visual changes are made

---

## 7. Continuous Testing Strategy

### Pre-Commit Testing
```bash
# Quick validation before committing
pytest tests/test_geometry_calculator.py -v
pytest tests/test_cadquery_modules.py -k "test_module_independence" -v
```

### Daily Development Testing
```bash
# Full test suite (excluding slow visual tests)
pytest tests/ -k "not visual" -v
```

### Pre-Release Testing
```bash
# Complete test suite including visual validation
pytest tests/ -v --cov=shared --cov=modules_preview --cov=core
```

### CI/CD Pipeline Testing
```bash
# Headless testing without GUI display
pytest tests/ -k "not visual" --tb=short --cov-report=xml
```

---

## 8. Modular Independence Validation

### Critical Independence Tests

Every test file must include independence verification:

```python
def test_module_has_no_cross_dependencies(module_path):
    """
    Verify module imports only:
    - shared/geometry_calculator.py
    - Standard library
    - Third-party libraries (CadQuery, numpy, etc.)

    MUST NOT import other modules from modules_preview/
    """
    with open(module_path) as f:
        content = f.read()

    # Parse imports
    imports = extract_imports(content)

    # Assert no cross-module dependencies
    forbidden = [f"modules_preview.{m}" for m in ALL_MODULES if m != current_module]
    for imp in imports:
        assert imp not in forbidden, f"Illegal cross-module import: {imp}"
```

### Runtime Dependency Verification

```python
def test_module_can_run_in_isolation():
    """
    Verify module can be imported and executed without other modules loaded.
    """
    # Unload all other modules
    for mod in list(sys.modules.keys()):
        if "modules_preview" in mod:
            del sys.modules[mod]

    # Import and execute module
    module = importlib.import_module(f"modules_preview.{module_name}")
    result = module.generate_geometry(config)

    # Assert success without needing other modules
    assert result is not None
```

---

## 9. Error Handling and Edge Cases

### Required Edge Case Tests

Each module must test:

1. **Missing Parameters**
   - Config missing required keys
   - Expected: ValueError with clear message

2. **Invalid Parameter Types**
   - String instead of float, list instead of dict
   - Expected: TypeError with parameter name

3. **Out-of-Range Values**
   - Negative diameters, zero tread count, > 360° rotation
   - Expected: ValueError with valid range description

4. **Boundary Values**
   - Minimum/maximum allowed values
   - Expected: Successful generation at boundaries

5. **Extreme Configurations**
   - Very small stairs (36" diameter, 2 treads)
   - Very large stairs (96" diameter, 100 treads)
   - Expected: Successful generation or graceful failure

6. **Invalid Combinations**
   - Landing with < 180° rotation
   - Tread count incompatible with rotation
   - Expected: Clear error message explaining conflict

---

## 10. Test Implementation Checklist

### Phase 1: Foundation (Week 1)
- [ ] Set up test directory structure
- [ ] Create `conftest.py` with shared fixtures
- [ ] Implement `test_helpers.py` utilities
- [ ] Create standard test configuration files
- [ ] Document test execution commands

### Phase 2: Core Tests (Week 2)
- [ ] Complete `test_geometry_calculator.py` (12+ tests)
- [ ] Achieve 100% coverage of geometry_calculator.py
- [ ] Verify all mathematical calculations
- [ ] Test edge cases and error handling

### Phase 3: Module Tests (Week 3-4)
- [ ] Implement tests for all 9 CadQuery modules
- [ ] Verify modular independence for each module
- [ ] Test parameter validation for each module
- [ ] Test geometry accuracy for each module
- [ ] Test performance for each module (< 1 second)

### Phase 4: Integration Tests (Week 5)
- [ ] Implement `test_integration.py`
- [ ] Test full stair generation (< 5 seconds)
- [ ] Test module combinations
- [ ] Test configuration variations
- [ ] Test end-to-end workflow

### Phase 5: Visual & Performance Tests (Week 6)
- [ ] Implement `test_visual_quality.py`
- [ ] Generate reference images
- [ ] Implement screenshot comparison
- [ ] Implement `test_performance.py`
- [ ] Establish performance baselines

### Phase 6: UI & Regression Tests (Week 7)
- [ ] Implement `test_ui_integration.py`
- [ ] Test PySide6 integration
- [ ] Test user controls and preferences
- [ ] Implement `test_regression.py`
- [ ] Establish regression baselines

### Phase 7: Documentation & Cleanup (Week 8)
- [ ] Document all test fixtures
- [ ] Create test execution guide
- [ ] Set up CI/CD integration
- [ ] Review and refactor tests for clarity
- [ ] Achieve overall 85%+ coverage

---

## 11. Success Criteria

### Test Suite Completion Criteria

The test suite is considered complete when:

1. **Coverage**: ≥85% overall, 100% for geometry_calculator.py
2. **Independence**: All 9 modules verified as 100% independent
3. **Performance**: All benchmarks meet targets (< 5 seconds total)
4. **Quality**: Visual tests pass with > 95% similarity to references
5. **Robustness**: All edge cases handled with clear error messages
6. **Regression**: Baselines established for geometry, visuals, performance
7. **Documentation**: All tests documented with clear purpose/expectations
8. **Automation**: All tests runnable in CI/CD without manual intervention

### Ongoing Maintenance

- Review and update tests with each new feature
- Regenerate reference images when visual changes are intentional
- Update performance baselines when optimization occurs
- Add regression tests when bugs are discovered and fixed
- Maintain test execution time < 5 minutes for full suite

---

## 12. Tools and Dependencies

### Testing Framework
```bash
pip install pytest>=7.0.0
pip install pytest-cov>=4.0.0
pip install pytest-benchmark>=4.0.0
pip install pytest-xdist>=3.0.0  # Parallel test execution
```

### Image Comparison
```bash
pip install pillow>=9.0.0
pip install scikit-image>=0.19.0  # Structural similarity
```

### Performance Monitoring
```bash
pip install memory_profiler>=0.60.0
pip install pytest-timeout>=2.1.0
```

### Test Utilities
```bash
pip install faker>=18.0.0  # Test data generation
pip install hypothesis>=6.0.0  # Property-based testing
```

---

## 13. Appendix: Sample Test Implementation

### Example: Center Pole Module Test

```python
# tests/test_cadquery_modules.py

class TestCenterPoleModule:
    """Test suite for center_pole_module_cq.py"""

    def test_module_independence(self):
        """Verify center pole module has no cross-module dependencies"""
        module_path = "modules_preview/center_pole_module_cq.py"
        with open(module_path) as f:
            content = f.read()

        # Should only import shared/geometry_calculator
        assert "from shared.geometry_calculator import" in content
        assert "from modules_preview." not in content

    def test_generate_geometry_returns_assembly(self):
        """Verify generate_geometry() returns CadQuery Assembly"""
        from modules_preview.center_pole_module_cq import CenterPoleModule

        config = {
            "center_pole_diameter": 2.0,
            "center_pole_height": 120.0,
            "mounting_plate_diameter": 8.0,
            "mounting_plate_thickness": 0.5
        }

        module = CenterPoleModule(config)
        result = module.generate_geometry()

        assert isinstance(result, cq.Assembly)
        assert "center_pole" in [c.name for c in result.children]
        assert "mounting_plate" in [c.name for c in result.children]

    def test_parameter_validation(self):
        """Verify validate_parameters() catches invalid inputs"""
        from modules_preview.center_pole_module_cq import CenterPoleModule

        # Missing required parameter
        with pytest.raises(ValueError, match="center_pole_diameter"):
            config = {"center_pole_height": 120.0}
            module = CenterPoleModule(config)

        # Invalid type
        with pytest.raises(TypeError):
            config = {"center_pole_diameter": "invalid", "center_pole_height": 120.0}
            module = CenterPoleModule(config)

        # Out of range
        with pytest.raises(ValueError, match="diameter must be"):
            config = {"center_pole_diameter": -1.0, "center_pole_height": 120.0}
            module = CenterPoleModule(config)

    def test_geometry_accuracy(self):
        """Verify generated geometry dimensions match configuration"""
        from modules_preview.center_pole_module_cq import CenterPoleModule

        config = {
            "center_pole_diameter": 2.0,
            "center_pole_height": 120.0,
            "mounting_plate_diameter": 8.0,
            "mounting_plate_thickness": 0.5
        }

        module = CenterPoleModule(config)
        assembly = module.generate_geometry()

        # Export to mesh and measure
        mesh = export_to_mesh(assembly)

        # Verify pole height
        height = mesh.bounds[5] - mesh.bounds[4]  # z_max - z_min
        assert abs(height - 120.0) < 0.1

        # Verify pole diameter
        diameter = (mesh.bounds[1] - mesh.bounds[0])  # x_max - x_min
        assert abs(diameter - 2.0) < 0.1

    def test_edge_cases(self):
        """Test boundary conditions"""
        from modules_preview.center_pole_module_cq import CenterPoleModule

        # Minimum values
        config = {
            "center_pole_diameter": 1.0,
            "center_pole_height": 12.0,
            "mounting_plate_diameter": 4.0,
            "mounting_plate_thickness": 0.25
        }
        module = CenterPoleModule(config)
        result = module.generate_geometry()
        assert result is not None

        # Maximum values
        config = {
            "center_pole_diameter": 6.0,
            "center_pole_height": 300.0,
            "mounting_plate_diameter": 24.0,
            "mounting_plate_thickness": 2.0
        }
        module = CenterPoleModule(config)
        result = module.generate_geometry()
        assert result is not None

    def test_performance(self):
        """Verify generation time < 1 second"""
        from modules_preview.center_pole_module_cq import CenterPoleModule
        import time

        config = {
            "center_pole_diameter": 2.0,
            "center_pole_height": 120.0,
            "mounting_plate_diameter": 8.0,
            "mounting_plate_thickness": 0.5
        }

        module = CenterPoleModule(config)

        start = time.time()
        result = module.generate_geometry()
        duration = time.time() - start

        assert duration < 1.0, f"Generation took {duration:.2f}s (target: < 1.0s)"
```

---

**Document Version**: 1.0
**Created**: January 12, 2025
**Purpose**: Comprehensive testing plan for VISUALIZER project emphasizing 100% modular independence
**Target Audience**: AI assistants and developers implementing the test suite
