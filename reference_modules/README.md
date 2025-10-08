# Reference Modules from New_UI

**Purpose**: These are COPIED reference files from the New_UI AutoCAD project to study while implementing VISUALIZER's CadQuery modules.

**DO NOT MODIFY THESE FILES** - They are for reference only.

---

## Files Included

### center_pole_module.py
- **Purpose**: Generates cylindrical center pole for spiral stairs in AutoCAD
- **Extract**: Cylinder dimension calculations
- **CadQuery Equivalent**: `modules_preview/center_pole_module_cq.py`
- **Key Operations**: `AddCircle()` + `Extrude()` → CadQuery: `.circle().extrude()`

### tread_module.py
- **Purpose**: Generates rectangular treads positioned around spiral in AutoCAD
- **Extract**: Tread positioning calculations (angles, heights, rotations)
- **CadQuery Equivalent**: `modules_preview/tread_module_cq.py`
- **Key Operations**: `AddRectangle()` + rotation/translation → CadQuery: `.box().rotate().translate()`

### handrail_standard_module.py
- **Purpose**: Generates helical handrail tube in AutoCAD
- **Extract**: Helix path calculations
- **CadQuery Equivalent**: `modules_preview/handrail_standard_module_cq.py`
- **Key Operations**: `SendCommand("HELIX")` → CadQuery: `.helix().circle().sweep()`
- **Note**: This uses SendCommand - CadQuery's native `.helix()` is simpler!

### vertical_picket_module.py
- **Purpose**: Generates vertical safety pickets around perimeter
- **Extract**: IBC 4-inch sphere spacing calculations
- **CadQuery Equivalent**: `modules_preview/vertical_picket_module_cq.py`
- **Key Operations**: Multiple `AddLine()` calls → CadQuery: Multiple `.box()` or `.cylinder()` calls

### ibc_compliance_module.py
- **Purpose**: Validates design against IBC building codes
- **Extract**: Compliance checking logic (picket gaps, tread depth, riser height)
- **CadQuery Equivalent**: `modules_preview/ibc_compliance_module_cq.py`
- **Note**: This is mostly validation logic, not geometry generation

---

## How to Use These Files

### Step 1: Study the AutoCAD Version
Understand what the module does and what geometry it creates.

### Step 2: Identify the Math
Look for calculation logic:
- Helix point calculations
- Tread positioning formulas
- Spacing algorithms
- IBC compliance checks

### Step 3: Extract Pure Math to shared/
Move pure mathematical calculations to `shared/geometry_calculator.py`:
```python
# BAD: Don't copy this
acad_doc.AddCircle(center, radius)  # AutoCAD-specific

# GOOD: Extract this to shared/geometry_calculator.py
def calculate_circle_center(config):
    x = config['outside_diameter'] / 2.0
    y = 0.0
    return (x, y)
```

### Step 4: Implement CadQuery Version
Use the extracted math but replace AutoCAD API calls with CadQuery operations:
```python
# AutoCAD version (from reference)
circle = acad_doc.AddCircle(center, radius)
pole = circle.Extrude(height)

# CadQuery version (new implementation)
pole = cq.Workplane("XY").circle(radius).extrude(height)
```

---

## Key Differences: AutoCAD vs CadQuery

### AutoCAD (COM API)
- Modifies external AutoCAD document
- Uses COM interface (`win32com.client`)
- Commands: `AddLine()`, `AddCircle()`, `SendCommand()`
- Returns: AutoCAD entity handles/objects

### CadQuery (Parametric CAD)
- Creates in-memory geometry
- Pure Python library
- Operations: `.circle()`, `.box()`, `.helix()`, `.sweep()`
- Returns: CadQuery Assembly objects

---

## Common Extraction Patterns

### Pattern 1: Cylinder (Center Pole)

**AutoCAD**:
```python
center = APoint(0, 0, 0)
circle = acad_doc.AddCircle(center, radius)
pole = circle.Extrude(height)
```

**CadQuery**:
```python
pole = cq.Workplane("XY").circle(radius).extrude(height)
```

### Pattern 2: Box (Tread)

**AutoCAD**:
```python
rect = acad_doc.AddRectangle(corner1, corner2)
tread = rect.Extrude(thickness)
tread.Rotate(center, angle)
tread.Move(translation_vector)
```

**CadQuery**:
```python
tread = (
    cq.Workplane("XY")
    .box(width, depth, thickness)
    .rotate((0,0,0), (0,0,1), angle)
    .translate((x, y, z))
)
```

### Pattern 3: Helix (Handrail)

**AutoCAD**:
```python
acad_doc.SendCommand("_HELIX\n...")  # Complex, interactive
# Then sweep circle along helix
```

**CadQuery**:
```python
handrail = (
    cq.Workplane("XY")
    .helix(pitch=144, height=180, radius=36, angle=360)
    .circle(0.75)
    .sweep()
)
```
**Note**: CadQuery's `.helix()` is MUCH simpler than AutoCAD's SendCommand approach!

---

## What NOT to Copy

❌ **AutoCAD COM API Imports**:
```python
from win32com.client import Dispatch  # Don't copy this
import pythoncom                       # Don't copy this
```

❌ **AutoCAD-Specific Code**:
```python
acad = Dispatch("AutoCAD.Application")  # Don't copy
doc = acad.ActiveDocument               # Don't copy
modelspace = doc.ModelSpace             # Don't copy
```

❌ **Entity Manipulation**:
```python
entity.Color = acColorRed               # Don't copy
entity.Layer = "HANDRAIL"               # Don't copy
```

✅ **DO Copy**:
```python
# Pure math calculations
radius = config['outside_diameter'] / 2.0
angle_increment = 360.0 / tread_count
height_per_tread = overall_height / tread_count

# Geometry logic
for i in range(tread_count):
    angle = i * angle_increment
    z = i * height_per_tread
    # ... etc
```

---

## Reference Documentation

- **New_UI Project**: `../` (parent directory)
- **Implementation Guides**: `../docs/visualizer*.md`
- **Proven Algorithms**: `../Original_UnAltered/` (in parent project)

---

**Remember**: These files are READ-ONLY references. Study them, extract the math, but implement new CadQuery versions in `modules_preview/`.
