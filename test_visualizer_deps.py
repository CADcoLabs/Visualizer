import sys
import importlib

def test_imports():
    """Verify that essential libraries can be imported."""
    print("--- Checking Imports ---")
    required_modules = {
        "PySide6": "PySide6 (Qt6)",
        "cadquery": "CadQuery",
        "pyvista": "PyVista",
        "pyvistaqt": "pyvistaqt"
    }
    
    all_found = True
    for module, name in required_modules.items():
        try:
            importlib.import_module(module)
            print(f"[OK] {name} found.")
        except ImportError:
            print(f"[FAIL] {name} not found. Please install it via: pip install {module}")
            all_found = False
            
    return all_found

def test_basic_functionality():
    """Verify basic functionality of CadQuery and PyVista."""
    print("\n--- Checking Basic Functionality ---")
    all_ok = True
    
    try:
        import cadquery as cq
        from cadquery.occ_impl.geom import Vector
        
        # Test CadQuery
        box = cq.Workplane("XY").box(1, 2, 3)
        assert len(box.vertices().vals()) == 8
        print(f"[OK] CadQuery {cq.__version__} geometry creation works ({len(box.vertices().vals())} vertices).")

    except Exception as e:
        print(f"[FAIL] CadQuery basic functionality failed: {e}")
        all_ok = False

    try:
        import pyvista as pv
        import numpy as np
        
        # Test PyVista
        points = np.array([[0,0,0], [1,0,0], [0.5,1,0]])
        mesh = pv.PolyData(points)
        assert mesh.n_points == 3
        print(f"[OK] PyVista {pv.__version__} mesh creation works ({mesh.n_points} points).")

    except Exception as e:
        print(f"[FAIL] PyVista basic functionality failed: {e}")
        all_ok = False
        
    return all_ok

if __name__ == "__main__":
    print("Running VISUALIZER Dependency Verification Script...")
    
    imports_ok = test_imports()
    functionality_ok = False
    if imports_ok:
        functionality_ok = test_basic_functionality()
        
    print("\n--- Summary ---")
    if imports_ok and functionality_ok:
        print("[OK] All tests passed! Ready to implement visualizer.")
        sys.exit(0)
    else:
        print("[FAIL] Some dependency checks failed. Please review the errors above.")
        sys.exit(1)