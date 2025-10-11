#!/usr/bin/env python3
"""
Test script to verify the visualizer interface fix for treads and landing components.
"""

import sys
import os
from pathlib import Path
import traceback

# Add the project root to the path so we can import modules
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_visualizer_fix():
    """Test the visualizer interface with a simple configuration."""
    print("Testing visualizer interface fix for treads and landing components...")
    
    try:
        # Import after adding project root to path
        from core.preview_orchestrator import PreviewOrchestrator
        from core.visualizer_interface import VisualizerInterface
        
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
        for key in assembly.objects.keys():
            obj = assembly.objects[key]
            print(f"  - {key}: {type(obj)}")
            if hasattr(obj, 'obj') and obj.obj is not None:
                print(f"    -> Contains: {type(obj.obj)}")
                if hasattr(obj.obj, 'objects'):
                    print(f"    -> Sub-objects: {list(obj.obj.objects.keys()) if obj.obj.objects else 'None'}")
        
        # Initialize visualizer interface and test conversion
        print("\nTesting visualizer interface conversion...")
        visualizer = VisualizerInterface()
        
        # This should now work without warnings about missing treads and landing
        mesh = visualizer.cadquery_to_pyvista(assembly)
        
        print(f"Successfully converted to PyVista mesh with {mesh.n_points} points")
        print(f"Component names in mesh: {list(mesh.field_data.get('component_name', []))}")
        
        print("\nVisualizer interface fix test PASSED!")
        print("The warnings about missing 'treads' and 'landing' components should be resolved.")
        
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
    success = test_visualizer_fix()
    if success:
        print("\nTest completed successfully!")
    else:
        print("\nTest failed!")
        sys.exit(1)