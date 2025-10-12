"""
Test STEP file import with OCP/CadQuery

This script verifies that the converted STEP file can be successfully
loaded and provides basic geometry information.
"""

import sys
from pathlib import Path

def test_ocp_import(step_file):
    """Test STEP import using OCP directly."""
    print(f"\n{'='*60}")
    print(f"Testing STEP Import with OCP")
    print(f"{'='*60}\n")

    step_path = Path(step_file)

    if not step_path.exists():
        print(f"ERROR: File not found: {step_file}")
        return False

    print(f"File: {step_path.name}")
    print(f"Size: {step_path.stat().st_size / 1024:.1f} KB\n")

    try:
        from OCP.STEPControl import STEPControl_Reader
        from OCP.IFSelect import IFSelect_RetDone

        print("Reading STEP file with OCP...")
        reader = STEPControl_Reader()
        status = reader.ReadFile(str(step_path))

        if status != IFSelect_RetDone:
            print("ERROR: Failed to read STEP file")
            return False

        print("  [OK] File read successfully")

        # Transfer the shapes
        reader.TransferRoots()
        shape = reader.OneShape()

        if shape.IsNull():
            print("ERROR: No valid geometry found")
            return False

        print("  [OK] Geometry loaded successfully")

        # Try to get bounding box (may fail depending on OCP version)
        try:
            from OCP.BRepBndLib import BRepBndLib
            from OCP.Bnd import Bnd_Box

            bbox = Bnd_Box()
            BRepBndLib.Add_s(shape, bbox)

            xmin, ymin, zmin, xmax, ymax, zmax = bbox.Get()

            print(f"\nBounding Box:")
            print(f"  X: {xmin:.2f} to {xmax:.2f} (size: {xmax-xmin:.2f})")
            print(f"  Y: {ymin:.2f} to {ymax:.2f} (size: {ymax-ymin:.2f})")
            print(f"  Z: {zmin:.2f} to {zmax:.2f} (size: {zmax-zmin:.2f})")
        except Exception as bb_err:
            print(f"\n  (Bounding box not available: {bb_err})")

        print(f"\n{'='*60}")
        print(f"SUCCESS: STEP file is valid and loadable!")
        print(f"{'='*60}\n")

        return True

    except ImportError as e:
        print(f"ERROR: Required module not found: {e}")
        print("\nInstall with: pip install cadquery")
        return False
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_cadquery_import(step_file):
    """Test STEP import using CadQuery (if available)."""
    print(f"\n{'='*60}")
    print(f"Testing STEP Import with CadQuery")
    print(f"{'='*60}\n")

    step_path = Path(step_file)

    try:
        import cadquery as cq

        print(f"CadQuery version: {cq.__version__}")
        print(f"Importing: {step_path.name}")

        result = cq.importers.importStep(str(step_path))

        if result is None:
            print("ERROR: Import returned None")
            return False

        print("  [OK] Import successful")
        print(f"  Type: {type(result)}")

        # Get bounding box
        try:
            bb = result.val().BoundingBox()
            print(f"\nBounding Box:")
            print(f"  X: {bb.xmin:.2f} to {bb.xmax:.2f} (size: {bb.xlen:.2f})")
            print(f"  Y: {bb.ymin:.2f} to {bb.ymax:.2f} (size: {bb.ylen:.2f})")
            print(f"  Z: {bb.zmin:.2f} to {bb.zmax:.2f} (size: {bb.zlen:.2f})")
        except Exception as e:
            print(f"  (Could not get bounding box: {e})")

        print(f"\n{'='*60}")
        print(f"SUCCESS: CadQuery import works!")
        print(f"{'='*60}\n")

        print("Usage example:")
        print(f"  import cadquery as cq")
        print(f"  model = cq.importers.importStep('test/Drawing1.step')")
        print()

        return True

    except ImportError:
        print("CadQuery not installed")
        print("  Install with: pip install cadquery")
        return None  # Not an error, just not available
    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        # Default to test file
        project_root = Path(__file__).parent.parent
        step_file = project_root / "test" / "Drawing1.step"
    else:
        step_file = Path(sys.argv[1])

    print(f"\nTesting STEP file: {step_file}")

    # Test with OCP (should always work if cadquery-ocp is installed)
    ocp_result = test_ocp_import(step_file)

    # Test with CadQuery (if installed)
    cq_result = test_cadquery_import(step_file)

    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"OCP Import:      {'PASS' if ocp_result else 'FAIL'}")
    print(f"CadQuery Import: {'PASS' if cq_result else 'FAIL' if cq_result is False else 'NOT AVAILABLE'}")
    print("="*60)

    if not ocp_result:
        sys.exit(1)
