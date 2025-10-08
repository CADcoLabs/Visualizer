#!/usr/bin/env python3
"""
Simple test to verify all imports work without creating UI objects
"""

import os
import sys

# Set mock mode
os.environ['AUTOCAD_MOCK_MODE'] = 'true'

def test_core_imports():
    """Test that core modules can be imported"""
    try:
        print("Testing core imports...")
        from core.autocad_interface import AutoCADInterface
        print("PASS: AutoCAD interface import successful")

        from core.orchestrator import MasterStairOrchestrator
        print("PASS: Orchestrator import successful")

        from core.config_manager import ConfigManager
        print("PASS: Config manager import successful")

        return True
    except Exception as e:
        print(f"FAIL: Core imports failed: {e}")
        return False

def test_module_imports():
    """Test that all modules can be imported"""
    try:
        print("\nTesting module imports...")
        from modules.center_pole_module import CenterPoleModule
        print("PASS: Center pole module import successful")

        from modules.handrail_module import HandrailModule
        print("PASS: Handrail module import successful")

        from modules.landing_module import LandingModule
        print("PASS: Landing module import successful")

        from modules.ibc_compliance_module import IBCComplianceModule
        print("PASS: IBC compliance module import successful")

        return True
    except Exception as e:
        print(f"FAIL: Module imports failed: {e}")
        return False

def test_ui_component_imports():
    """Test that UI components can be imported without creating objects"""
    try:
        print("\nTesting UI component imports...")
        from core.UI.utils.ui_helpers import CenteredComboBox
        print("PASS: CenteredComboBox import successful")

        from core.UI.basic_parameters_tab import BasicParametersTab
        print("PASS: BasicParametersTab import successful")

        from core.UI.generate_tab import GenerateTab
        print("PASS: GenerateTab import successful")

        from core.UI.main_ui import SpiralStairUI
        print("PASS: SpiralStairUI import successful")

        return True
    except Exception as e:
        print(f"FAIL: UI component imports failed: {e}")
        return False

if __name__ == "__main__":
    print("=== Testing Infrastructure Import Validation ===")

    core_ok = test_core_imports()
    module_ok = test_module_imports()
    ui_ok = test_ui_component_imports()

    print(f"\n=== Results ===")
    print(f"Core imports: {'PASS' if core_ok else 'FAIL'}")
    print(f"Module imports: {'PASS' if module_ok else 'FAIL'}")
    print(f"UI imports: {'PASS' if ui_ok else 'FAIL'}")

    if core_ok and module_ok and ui_ok:
        print("\nSUCCESS: ALL IMPORTS SUCCESSFUL - Testing infrastructure foundation is solid")
        sys.exit(0)
    else:
        print("\nFAILURE: IMPORT FAILURES DETECTED - Testing infrastructure needs repair")
        sys.exit(1)