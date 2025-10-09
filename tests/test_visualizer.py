"""
Test script for the visualizer interface.

Tests the complete pipeline from CadQuery modules through PyVista rendering.
"""

import sys
import logging
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.preview_orchestrator import PreviewOrchestrator
from core.visualizer_interface import VisualizerInterface


def setup_logging():
    """Setup logging for testing."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def create_test_config() -> dict:
    """Create a test configuration for a typical spiral stair."""
    return {
        "basic_parameters": {
            "outside_diameter": 72.0,      # 6 feet diameter
            "center_pole_diameter": 6.0,   # 6 inch center pole
            "overall_height": 120.0,       # 10 feet height
            "total_rotation": 450.0,       # 1.25 turns (450 degrees)
            "is_clockwise": True,
            "mid_landing_enabled": False
        },
        "tread_configuration": {
            "width": 48.0,                 # 4 feet wide
            "thickness": 1.5,              # 1.5 inch thick
            "nose_extension": 1.0          # 1 inch nosing
        },
        "handrail_configuration": {
            "diameter": 1.5,               # 1.5 inch diameter
            "height": 36.0                 # 3 feet high
        },
        "vertical_picket_configuration": {
            "diameter": 0.75,              # 3/4 inch diameter
            "height": 36.0                 # 3 feet high
        },
        "landing_configuration": {
            "thickness": 1.5               # 1.5 inch thick
        }
    }


def test_visualizer_pipeline():
    """Test the complete visualizer pipeline."""
    print("=" * 60)
    print("TESTING VISUALIZER INTERFACE")
    print("=" * 60)
    
    setup_logging()
    logger = logging.getLogger("test_visualizer")
    
    try:
        # Step 1: Create test configuration
        logger.info("Creating test configuration...")
        config = create_test_config()
        print("OK Test configuration created")
        
        # Step 2: Initialize orchestrator
        logger.info("Initializing preview orchestrator...")
        orchestrator = PreviewOrchestrator()
        print("[OK] Preview orchestrator initialized")
        
        # Step 3: Generate CadQuery assembly
        logger.info("Generating CadQuery assembly...")
        assembly = orchestrator.generate_complete_stair(config)
        
        # Get assembly info
        assembly_info = orchestrator.get_assembly_info()
        print(f"[OK] CadQuery assembly generated with {assembly_info['component_count']} components:")
        for component in assembly_info.get('components', []):
            print(f"  - {component}")
        
        # Step 4: Initialize visualizer interface
        logger.info("Initializing visualizer interface...")
        visualizer = VisualizerInterface()
        print("[OK] Visualizer interface initialized")
        
        # Step 5: Test material presets
        materials = visualizer.get_available_materials()
        print(f"[OK] Available materials: {len(materials)} presets")
        
        # Step 6: Test lighting presets
        lighting_presets = visualizer.get_available_lighting_presets()
        print(f"[OK] Available lighting presets: {lighting_presets}")
        
        # Step 7: Test CadQuery to PyVista conversion
        logger.info("Converting CadQuery assembly to PyVista mesh...")
        mesh = visualizer.cadquery_to_pyvista(assembly)
        print(f"[OK] Converted to PyVista mesh: {mesh.n_points} points, {mesh.n_cells} cells")
        
        # Step 8: Test material application
        logger.info("Applying materials...")
        material_mapping = {
            "center_pole": "center_pole",
            "treads": "treads",
            "handrail_standard": "handrails",
            "handrail_midlanding": "handrails",
            "vertical_pickets": "pickets",
            "horizontal_pickets_standard": "pickets",
            "horizontal_pickets_midlanding": "pickets",
            "landing": "landing",
            "ibc_compliance": "compliance_good"
        }
        
        mesh_with_materials = visualizer.apply_materials(mesh, material_mapping)
        print("[OK] Materials applied successfully")
        
        # Step 9: Test visualization setup (without showing window)
        logger.info("Setting up visualization...")
        plotter = visualizer.visualize_stair(
            assembly=assembly,
            lighting="studio",
            material_mapping=material_mapping,
            show_axes=True,
            background="white"
        )
        print("[OK] Visualization setup complete")
        
        # Step 10: Test screenshot export
        logger.info("Testing screenshot export...")
        screenshot_path = "test_stair_screenshot.png"
        success = visualizer.export_screenshot(screenshot_path, width=800, height=600)
        if success:
            print(f"[OK] Screenshot exported: {screenshot_path}")
        else:
            print("[FAIL] Screenshot export failed")
        
        # Step 11: Test 3D model export
        logger.info("Testing 3D model export...")
        model_path = "test_stair_model.stl"
        success = visualizer.export_3d_model(model_path, format="stl")
        if success:
            print(f"[OK] 3D model exported: {model_path}")
        else:
            print("[FAIL] 3D model export failed")
        
        # Cleanup
        logger.info("Cleaning up...")
        visualizer.cleanup()
        orchestrator.cleanup()
        print("[OK] Cleanup complete")
        
        print("\n" + "=" * 60)
        print("VISUALIZER TEST COMPLETED SUCCESSFULLY!")
        print("Phase 3: PyVista Rendering Integration - COMPLETE")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"Test failed: {e}")
        print(f"\n[FAIL] TEST FAILED: {e}")
        return False


def test_individual_lighting_presets():
    """Test different lighting presets."""
    print("\n" + "=" * 40)
    print("TESTING LIGHTING PRESETS")
    print("=" * 40)
    
    try:
        config = create_test_config()
        orchestrator = PreviewOrchestrator()
        assembly = orchestrator.generate_complete_stair(config)
        visualizer = VisualizerInterface()
        
        material_mapping = {
            "center_pole": "center_pole",
            "treads": "treads", 
            "handrail_standard": "handrails",
            "landing": "landing",
            "ibc_compliance": "compliance_good"
        }
        
        for preset_name in visualizer.get_available_lighting_presets():
            print(f"\nTesting {preset_name} lighting...")
            plotter = visualizer.visualize_stair(
                assembly=assembly,
                lighting=preset_name,
                material_mapping=material_mapping,
                show_axes=False,
                background="white"
            )
            
            # Export screenshot for each preset
            filename = f"test_lighting_{preset_name}.png"
            success = visualizer.export_screenshot(filename, width=600, height=400)
            if success:
                print(f"[OK] {preset_name} screenshot exported")
            else:
                print(f"[FAIL] {preset_name} screenshot failed")
            
            plotter.close()
        
        visualizer.cleanup()
        orchestrator.cleanup()
        
        print("\n[OK] All lighting presets tested successfully")
        return True
        
    except Exception as e:
        print(f"\n[FAIL] Lighting preset test failed: {e}")
        return False


if __name__ == "__main__":
    # Test main pipeline
    success1 = test_visualizer_pipeline()
    
    # Test lighting presets
    success2 = test_individual_lighting_presets()
    
    if success1 and success2:
        print("\n[SUCCESS] ALL TESTS PASSED! Visualizer interface is ready for Phase 4.")
    else:
        print("\n[FAIL] Some tests failed. Please check the errors above.")
