"""
IGES to STEP Converter Script

Converts IGES files to STEP format for CadQuery compatibility.
CadQuery uses pythonocc-core which has robust support for both IGES and STEP formats.
"""

import os
import sys
from pathlib import Path

# Try to import from OCC (pythonocc-core) or OCP (cadquery-ocp)
try:
    from OCC.Core.IGESControl import IGESControl_Reader
    from OCC.Core.STEPControl import STEPControl_Writer, STEPControl_AsIs
    from OCC.Core.IFSelect import IFSelect_RetDone
except ImportError:
    try:
        from OCP.IGESControl import IGESControl_Reader
        from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
        from OCP.IFSelect import IFSelect_RetDone
    except ImportError:
        print("ERROR: Neither OCC (pythonocc-core) nor OCP (cadquery-ocp) found")
        print("Please install one of:")
        print("  pip install pythonocc-core")
        print("  pip install cadquery  (includes cadquery-ocp)")
        sys.exit(1)


def convert_iges_to_step(input_iges_path, output_step_path):
    """
    Converts an IGES file to a STEP file.

    Args:
        input_iges_path (str): The path to the input IGES file.
        output_step_path (str): The path to the output STEP file.

    Returns:
        bool: True if conversion successful, False otherwise
    """
    input_path = Path(input_iges_path)
    output_path = Path(output_step_path)

    # Validate input file
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_iges_path}")
        return False

    print(f"\n{'='*60}")
    print(f"IGES to STEP Conversion")
    print(f"{'='*60}")
    print(f"Input:  {input_path.name}")
    print(f"Output: {output_path.name}")
    print(f"{'='*60}\n")

    try:
        # Initialize the IGES reader
        print("[1/3] Reading IGES file...")
        iges_reader = IGESControl_Reader()

        # Read the IGES file
        status = iges_reader.ReadFile(str(input_path))

        if status != IFSelect_RetDone:
            print(f"ERROR: Failed to read IGES file")
            return False

        print(f"  [OK] IGES file read successfully")

        # Transfer all roots from reader to translator
        print("\n[2/3] Transferring geometry...")
        iges_reader.TransferRoots()

        # Get the shape
        shape = iges_reader.OneShape()

        if shape.IsNull():
            print("ERROR: No valid geometry found in IGES file")
            return False

        print(f"  [OK] Geometry transferred successfully")

        # Initialize the STEP writer
        print("\n[3/3] Writing STEP file...")
        step_writer = STEPControl_Writer()
        step_writer.Transfer(shape, STEPControl_AsIs)

        # Write the STEP file
        write_status = step_writer.Write(str(output_path))

        if write_status != IFSelect_RetDone:
            print(f"ERROR: Failed to write STEP file")
            return False

        print(f"  [OK] STEP file written successfully")

        # Verify output
        if output_path.exists():
            size_kb = output_path.stat().st_size / 1024
            print(f"\n{'='*60}")
            print(f"SUCCESS: Conversion complete!")
            print(f"{'='*60}")
            print(f"Output file: {output_path}")
            print(f"File size:   {size_kb:.1f} KB")
            print(f"{'='*60}\n")
            return True
        else:
            print("ERROR: Output file was not created")
            return False

    except Exception as e:
        print(f"\nERROR: Conversion failed with exception:")
        print(f"  {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cadquery_import(step_path):
    """
    Test if CadQuery can import the converted STEP file.

    Args:
        step_path (str): Path to STEP file

    Returns:
        bool: True if import successful, False otherwise
    """
    step_file = Path(step_path)

    if not step_file.exists():
        print(f"ERROR: STEP file not found: {step_path}")
        return False

    print(f"\n{'='*60}")
    print(f"Testing CadQuery Import")
    print(f"{'='*60}\n")

    try:
        import cadquery as cq

        print(f"Importing: {step_file.name}")
        imported = cq.importers.importStep(str(step_file))

        if imported is None:
            print("ERROR: CadQuery import returned None")
            return False

        print(f"  [OK] Import successful")
        print(f"  Shape type: {type(imported)}")

        # Try to get bounding box
        try:
            bb = imported.val().BoundingBox()
            print(f"\n  Bounding Box:")
            print(f"    X: {bb.xmin:.2f} to {bb.xmax:.2f} (size: {bb.xlen:.2f})")
            print(f"    Y: {bb.ymin:.2f} to {bb.ymax:.2f} (size: {bb.ylen:.2f})")
            print(f"    Z: {bb.zmin:.2f} to {bb.zmax:.2f} (size: {bb.zlen:.2f})")
        except:
            pass

        print(f"\n{'='*60}")
        print(f"SUCCESS: CadQuery can import this STEP file!")
        print(f"{'='*60}\n")

        print("Usage in your code:")
        print(f"  import cadquery as cq")
        print(f"  shape = cq.importers.importStep('{step_file.name}')")
        print()

        return True

    except ImportError:
        print("WARNING: CadQuery not installed, skipping import test")
        print("  Install with: pip install cadquery")
        return False
    except Exception as e:
        print(f"ERROR: CadQuery import failed:")
        print(f"  {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    # Get the absolute path of the project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

    # Command line argument handling
    if len(sys.argv) > 1:
        # User provided custom input file
        input_file = sys.argv[1]

        # Check if output file specified
        if len(sys.argv) > 2:
            output_file = sys.argv[2]
        else:
            # Auto-generate output filename
            output_file = Path(input_file).with_suffix('.step')
    else:
        # Default files
        input_file = os.path.join(project_root, "test", "Drawing1.iges")
        output_file = os.path.join(project_root, "test", "Drawing1.step")

    # Show usage if requested
    if len(sys.argv) > 1 and sys.argv[1] in ['-h', '--help', 'help']:
        print("\nUsage:")
        print("  python convert_iges_to_step.py [input.iges] [output.step]")
        print("\nExamples:")
        print("  python convert_iges_to_step.py")
        print("    → Converts test/Drawing1.iges to test/Drawing1.step")
        print()
        print("  python convert_iges_to_step.py myfile.iges")
        print("    → Converts myfile.iges to myfile.step")
        print()
        print("  python convert_iges_to_step.py input.iges output/result.step")
        print("    → Converts input.iges to output/result.step")
        print()
        sys.exit(0)

    # Convert the file
    success = convert_iges_to_step(input_file, output_file)

    if not success:
        print("\n[FAILED] Conversion failed")
        sys.exit(1)

    # Test CadQuery import
    test_cadquery_import(output_file)

    sys.exit(0)
