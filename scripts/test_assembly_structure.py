#!/usr/bin/env python3
"""
Simple test script to verify the assembly structure and CadQuery processing logic.
"""

import sys
import os
from pathlib import Path
import traceback

# Add the project root to the path so we can import modules
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_assembly_structure():
    """Test just the assembly creation without the visualizer conversion."""
    print("Testing assembly structure...")
    
    try:
        # Import after adding project root to path
        from core.preview_orchestrator import PreviewOrchestrator
        
        # Create a simple configuration to test with
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "overall_height": 120.0,
                "total_rotation": 450.0,  # 1.25 turns
                "center_pole_diameter": 6.0,
                "is_clockwise": True
            },
            "tread_configuration": {
                "width": 30.0,
                "depth": 10.0,
                "thickness": 0.25,
                "nose_extension": 1.0
            },
            "landing_configuration": {
                "thickness": 1.5
            },
            "component_settings": {
                "center_pole_enabled": True,
                "treads_enabled": True,
                "landings_enabled": True,
                "handrails_enabled": False,
                "pickets_enabled": False
            }
        }
        
        # Initialize orchestrator and generate assembly
        orchestrator = PreviewOrchestrator()
        
        print("Generating complete stair assembly...")
        assembly = orchestrator.generate_complete_stair(config)
        
        print(f"Assembly generated with {len(assembly.objects)} top-level objects:")
        all_shapes_found = []
        
        for key in assembly.objects.keys():
            obj = assembly.objects[key]
            print(f"  - {key}: {type(obj)}")
            
            # Check if the object has .obj attribute
            if hasattr(obj, 'obj') and obj.obj is not None:
                print(f"    -> Contains: {type(obj.obj)}")
                if hasattr(obj.obj, 'objects'):
                    print(f"    -> Sub-objects: {list(obj.obj.objects.keys()) if obj.obj.objects else 'None'}")
                    # Check sub-objects too
                    for sub_key, sub_obj in obj.obj.objects.items():
                        if hasattr(sub_obj, 'obj') and sub_obj.obj is not None:
                            if hasattr(sub_obj.obj, '__class__') and 'Shape' in str(type(sub_obj.obj)):
                                print(f"      -> {sub_key}: Shape type {type(sub_obj.obj)}")
                                all_shapes_found.append((f"{key}/{sub_key}", type(sub_obj.obj)))
            else:
                print(f"    -> No .obj attribute or .obj is None")
            
            # Handle objects that might be shapes directly
            if hasattr(obj, '__class__') and 'Shape' in str(type(obj)):
                print(f"    -> Direct Shape: {type(obj)}")
                all_shapes_found.append((key, type(obj)))
        
        print(f"\nTotal shapes identified: {len(all_shapes_found)}")
        for name, shape_type in all_shapes_found:
            print(f"  - {name}: {shape_type}")
        
        print("\nAssembly structure test completed!")
        return True
        
    except ImportError as e:
        print(f"Import error: {e}")
        traceback.print_exc()
        return False
    except Exception as e:
        print(f"Error during test: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_assembly_structure()
    if success:
        print("\nAssembly structure test completed successfully!")
    else:
        print("\nAssembly structure test failed!")
        sys.exit(1)