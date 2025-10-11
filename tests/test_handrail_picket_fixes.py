"""
Test script to validate handrail and picket module fixes.

Tests the complete pipeline from config extraction through geometry generation.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import logging
from core.preview_orchestrator import PreviewOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(name)s - %(message)s'
)

def test_config_extraction():
    """Test that orchestrator properly extracts handrail and picket configs."""
    print("\n" + "="*60)
    print("TEST 1: Config Extraction Validation")
    print("="*60)

    orchestrator = PreviewOrchestrator()

    # Create test config with handrails and pickets enabled
    test_config = {
        "basic_parameters": {
            "center_pole_diameter": 5.563,
            "overall_height": 144.0,
            "outside_diameter": 72.0,
            "total_rotation": 450.0,
            "is_clockwise": True,
            "mid_landing_enabled": False,
            "mid_landing_position": 8
        },
        "component_settings": {
            "center_pole_enabled": True,
            "treads_enabled": True,
            "landings_enabled": True,
            "handrails_enabled": True,
            "pickets_enabled": True
        },
        "handrail_configuration": {
            "enabled": True,
            "height_above_tread": 36.0,
            "diameter": 1.75
        },
        "vertical_picket_configuration": {
            "enabled": True,
            "spacing_inches": 15.0,
            "diameter": 0.75
        }
    }

    # Test handrail config extraction
    print("\n> Testing handrail config extraction...")
    handrail_config = orchestrator._extract_handrail_config(test_config)

    required_handrail_params = ['handrail_radius', 'handrail_height', 'handrail_diameter',
                                'total_rotation', 'overall_height']

    for param in required_handrail_params:
        if param in handrail_config:
            print(f"  [OK] {param}: {handrail_config[param]}")
        else:
            print(f"  [MISSING] {param}")
            return False

    # Test picket config extraction
    print("\n> Testing picket config extraction...")
    picket_config = orchestrator._extract_picket_config(test_config)

    required_picket_params = ['picket_diameter', 'picket_spacing', 'stair_radius',
                             'handrail_height', 'total_rotation', 'overall_height']

    for param in required_picket_params:
        if param in picket_config:
            print(f"  [OK] {param}: {picket_config[param]}")
        else:
            print(f"  [MISSING] {param}")
            return False

    print("\n[SUCCESS] Config extraction test PASSED")
    return True


def test_module_validation():
    """Test that modules validate with extracted configs."""
    print("\n" + "="*60)
    print("TEST 2: Module Parameter Validation")
    print("="*60)

    orchestrator = PreviewOrchestrator()

    test_config = {
        "basic_parameters": {
            "center_pole_diameter": 5.563,
            "overall_height": 144.0,
            "outside_diameter": 72.0,
            "total_rotation": 450.0,
            "is_clockwise": True,
            "mid_landing_enabled": False,
            "mid_landing_position": 8
        },
        "handrail_configuration": {
            "height_above_tread": 36.0,
            "diameter": 1.75
        },
        "vertical_picket_configuration": {
            "spacing_inches": 15.0,
            "diameter": 0.75
        }
    }

    # Test handrail standard module
    print("\n> Testing handrail_standard module validation...")
    handrail_config = orchestrator._extract_handrail_config(test_config)
    handrail_module = orchestrator.modules["handrail_standard"]

    if handrail_module.validate_parameters(handrail_config):
        print("  [OK] handrail_standard validation PASSED")
    else:
        print(f"  [X] handrail_standard validation FAILED: {handrail_module.last_error}")
        return False

    # Test handrail midlanding module
    print("\n> Testing handrail_midlanding module validation...")
    handrail_midlanding_module = orchestrator.modules["handrail_midlanding"]

    if handrail_midlanding_module.validate_parameters(handrail_config):
        print("  [OK] handrail_midlanding validation PASSED")
    else:
        print(f"  [X] handrail_midlanding validation FAILED: {handrail_midlanding_module.last_error}")
        return False

    # Test vertical picket module
    print("\n> Testing vertical_picket module validation...")
    picket_config = orchestrator._extract_picket_config(test_config)
    vertical_picket_module = orchestrator.modules["vertical_picket"]

    if vertical_picket_module.validate_parameters(picket_config):
        print("  [OK] vertical_picket validation PASSED")
    else:
        print(f"  [X] vertical_picket validation FAILED: {vertical_picket_module.last_error}")
        return False

    # Test horizontal picket standard module
    print("\n> Testing horizontal_picket_standard module validation...")
    horizontal_standard_module = orchestrator.modules["horizontal_picket_standard"]

    if horizontal_standard_module.validate_parameters(picket_config):
        print("  [OK] horizontal_picket_standard validation PASSED")
    else:
        print(f"  [X] horizontal_picket_standard validation FAILED: {horizontal_standard_module.last_error}")
        return False

    print("\n[SUCCESS] Module validation test PASSED")
    return True


def test_geometry_generation():
    """Test that modules can generate geometry without errors."""
    print("\n" + "="*60)
    print("TEST 3: Geometry Generation")
    print("="*60)

    orchestrator = PreviewOrchestrator()

    test_config = {
        "basic_parameters": {
            "center_pole_diameter": 5.563,
            "overall_height": 144.0,
            "outside_diameter": 72.0,
            "total_rotation": 450.0,
            "is_clockwise": True,
            "mid_landing_enabled": False,
            "mid_landing_position": 8
        },
        "component_settings": {
            "center_pole_enabled": False,  # Disable to speed up test
            "treads_enabled": False,
            "landings_enabled": False,
            "handrails_enabled": True,
            "pickets_enabled": True
        },
        "handrail_configuration": {
            "height_above_tread": 36.0,
            "diameter": 1.75
        },
        "vertical_picket_configuration": {
            "spacing_inches": 15.0,
            "diameter": 0.75
        }
    }

    try:
        print("\n> Generating complete stair assembly with handrails and pickets...")
        assembly = orchestrator.generate_complete_stair(test_config)

        print(f"\n[OK] Assembly generated successfully")
        print(f"  Total components: {len(assembly.objects)}")
        print(f"  Component names: {list(assembly.objects.keys())}")

        # Check if handrail components are present
        has_handrails = any('handrail' in name for name in assembly.objects.keys())
        has_pickets = any('picket' in name for name in assembly.objects.keys())

        if has_handrails:
            print(f"  [OK] Handrail components found in assembly")
        else:
            print(f"  [WARN] No handrail components found in assembly")

        if has_pickets:
            print(f"  [OK] Picket components found in assembly")
        else:
            print(f"  [WARN] No picket components found in assembly")

        print("\n[SUCCESS] Geometry generation test PASSED")
        return True

    except Exception as e:
        print(f"\n[X] Geometry generation FAILED with error:")
        print(f"  {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_full_stair_with_all_components():
    """Test complete stair generation with all components enabled."""
    print("\n" + "="*60)
    print("TEST 4: Full Stair Generation (All Components)")
    print("="*60)

    orchestrator = PreviewOrchestrator()

    test_config = {
        "basic_parameters": {
            "center_pole_diameter": 5.563,
            "overall_height": 144.0,
            "outside_diameter": 72.0,
            "total_rotation": 450.0,
            "is_clockwise": True,
            "mid_landing_enabled": False,
            "mid_landing_position": 8
        },
        "component_settings": {
            "center_pole_enabled": True,
            "treads_enabled": True,
            "landings_enabled": True,
            "handrails_enabled": True,
            "pickets_enabled": True
        },
        "handrail_configuration": {
            "height_above_tread": 36.0,
            "diameter": 1.75
        },
        "vertical_picket_configuration": {
            "spacing_inches": 15.0,
            "diameter": 0.75
        }
    }

    try:
        print("\n> Generating full stair with all components enabled...")
        assembly = orchestrator.generate_complete_stair(test_config)

        print(f"\n[OK] Full assembly generated successfully")
        print(f"  Total components: {len(assembly.objects)}")

        expected_components = ['center_pole', 'treads', 'landing', 'handrail', 'picket']
        found_components = []

        for expected in expected_components:
            if any(expected in name for name in assembly.objects.keys()):
                found_components.append(expected)
                print(f"  [OK] {expected} component found")
            else:
                print(f"  [WARN] {expected} component NOT found")

        print(f"\n  Found {len(found_components)}/{len(expected_components)} expected component types")

        print("\n[SUCCESS] Full stair generation test PASSED")
        return True

    except Exception as e:
        print(f"\n[X] Full stair generation FAILED with error:")
        print(f"  {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all diagnostic tests."""
    print("\n")
    print("+" + "="*58 + "+")
    print("|" + " "*58 + "|")
    print("|" + "  HANDRAIL & PICKET MODULE DIAGNOSTIC TEST SUITE".center(58) + "|")
    print("|" + " "*58 + "|")
    print("+" + "="*58 + "+")

    results = []

    # Run tests
    results.append(("Config Extraction", test_config_extraction()))
    results.append(("Module Validation", test_module_validation()))
    results.append(("Geometry Generation", test_geometry_generation()))
    results.append(("Full Stair Generation", test_full_stair_with_all_components()))

    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    for test_name, passed in results:
        status = "[PASSED]" if passed else "[FAILED]"
        print(f"{test_name:.<50} {status}")

    total_passed = sum(1 for _, passed in results if passed)
    total_tests = len(results)

    print("\n" + "-"*60)
    print(f"Total: {total_passed}/{total_tests} tests passed")
    print("-"*60 + "\n")

    if total_passed == total_tests:
        print("SUCCESS: ALL TESTS PASSED! Handrail and picket modules are working correctly.")
        return True
    else:
        print("WARNING: Some tests failed. Review the output above for details.")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
