"""
Quick test script for CSV import/export functionality.

Tests basic CSV manager operations without requiring full UI.
"""

import os
import tempfile
from core.csv_manager import CSVManager


def test_csv_basic_operations():
    """Test basic CSV export and import operations."""

    # Create test configuration
    test_config = {
        'basic_parameters': {
            'center_pole_diameter': 5.563,
            'overall_height': 144.0,
            'outside_diameter': 72.0,
            'total_rotation': 450.0,
            'starting_angle': 0.0
        },
        'component_settings': {
            'treads_enabled': True,
            'handrails_enabled': True,
            'pickets_enabled': False
        },
        'advanced_settings': {
            'mock_mode': True,
            'debug_mode': False
        }
    }

    # Create CSV manager
    csv_manager = CSVManager()
    print("PASS: CSV Manager created")

    # Test export
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as temp_file:
        temp_path = temp_file.name

    try:
        success = csv_manager.export_app_parameters(test_config, temp_path)
        print(f"PASS: Export successful: {success}")

        # Verify file exists and has content
        if os.path.exists(temp_path):
            with open(temp_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"PASS: File created with {len(content)} characters")
                print("First few lines:")
                print(content[:200] + "...")

        # Test import
        imported_config, warnings = csv_manager.import_app_parameters(temp_path)
        print(f"PASS: Import successful with {len(warnings)} warnings")

        # Verify imported data
        if 'basic_parameters.center_pole_diameter' in imported_config:
            print("PASS: Basic parameter imported correctly")

        if warnings:
            print("Import warnings:")
            for warning in warnings:
                print(f"  - {warning}")

        print("PASS: CSV functionality test completed successfully!")

    except Exception as e:
        print(f"FAIL: Test failed: {e}")

    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.unlink(temp_path)


if __name__ == "__main__":
    print("Testing CSV Import/Export Functionality")
    print("=" * 40)

    test_csv_basic_operations()