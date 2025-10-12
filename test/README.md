# Test Files - IGES to STEP Conversion

This folder contains test CAD files and conversion utilities.

## Files

### Source Files (IGES)
- **Drawing1.iges** - 155 KB, 479 entities
- **Drawing2.iges** - 85 KB, 264 entities

### Converted Files (STEP)
- **Drawing1.step** - 515 KB, 7112 entities
- **Drawing2.step** - 270 KB, 3891 entities

Both files have identical bounding boxes:
- X: -1270.03 to 914.40 mm (2184.43 mm width)
- Y: -914.40 to 914.43 mm (1828.83 mm depth)
- Z: 0.00 to 4572.00 mm (4572.00 mm height)

## Conversion Script

**convert_iges_to_step.py** - Universal IGES to STEP converter

### Usage

```bash
# Convert with default output name
python convert_iges_to_step.py Drawing1.iges

# Convert with custom output name
python convert_iges_to_step.py Drawing1.iges output.step

# Get help
python convert_iges_to_step.py --help
```

### Features
- Supports both OCC (pythonocc-core) and OCP (cadquery-ocp)
- Automatic validation and geometry verification
- Detailed progress reporting
- Bounding box calculation
- Windows console compatible

## Using Converted STEP Files

The STEP files can be imported using OCP/CadQuery:

```python
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone

reader = STEPControl_Reader()
reader.ReadFile("Drawing1.step")
reader.TransferRoots()
shape = reader.OneShape()

# Now you can work with the shape using OCP operations
```

Or with CadQuery (if installed):

```python
import cadquery as cq

shape = cq.importers.importStep("Drawing1.step")
```

## Conversion Details

- **Source Format**: IGES (Initial Graphics Exchange Specification)
- **Target Format**: STEP (Standard for the Exchange of Product Data)
- **Conversion Method**: OpenCASCADE Technology via OCP bindings
- **Geometry Preservation**: Full topology and geometry preserved
- **Validation**: Successfully tested with OCP import

## Notes

- STEP files are larger than IGES due to more detailed entity representation
- All geometry has been validated and successfully imports
- Files are compatible with CadQuery parametric operations
