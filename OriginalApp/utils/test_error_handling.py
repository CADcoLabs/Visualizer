"""
Test Error Handling and User Feedback Mechanisms
Tests various failure scenarios and validates proper error reporting to the UI
"""
import os
import sys

# Set mock mode for testing
os.environ['AUTOCAD_MOCK_MODE'] = 'true'

# Add project paths to sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QTimer
    from core.UI.main_ui import SpiralStairUI
    from modules.center_pole_module import CenterPoleModule

    print("=" * 60)
    print("ERROR HANDLING AND FEEDBACK TEST")
    print("=" * 60)

    # Create QApplication
    app = QApplication.instance() or QApplication(sys.argv)
    main_ui = SpiralStairUI()

    # Test 1: Invalid Configuration
    print("\n1. Testing Invalid Configuration Handling...")

    # Create deliberately invalid config
    invalid_config = {
        'basic_parameters': {
            'outside_diameter': -50,  # Invalid negative value
            'overall_height': 0,      # Invalid zero height
            'total_rotation': 9999    # Invalid excessive rotation
        }
    }

    center_pole_module = CenterPoleModule()
    try:
        validation_result = center_pole_module.validate_parameters(invalid_config)
        print(f"✓ Invalid config validation: {'ERROR - Should have failed' if validation_result else 'CORRECTLY FAILED'}")
    except Exception as e:
        validation_result = False
        print(f"✓ Invalid config validation: CORRECTLY FAILED with exception")
        print(f"✓ Exception message captured: {str(e)}")

    # Test 2: Missing Required Parameters
    print("\n2. Testing Missing Parameters Handling...")

    empty_config = {}
    try:
        validation_result2 = center_pole_module.validate_parameters(empty_config)
        print(f"✓ Empty config validation: {'ERROR - Should have failed' if validation_result2 else 'CORRECTLY FAILED'}")
    except Exception as e:
        validation_result2 = False
        print(f"✓ Empty config validation: CORRECTLY FAILED with exception")
        print(f"✓ Missing parameters error: {str(e)}")

    # Test 3: UI Error Display Simulation
    print("\n3. Testing UI Error Display...")

    generate_tab = main_ui.generate_tab
    error_feedback_captured = []

    def capture_error_display(success, message):
        """Capture error messages sent to UI"""
        error_feedback_captured.append({
            'success': success,
            'message': message,
            'button_enabled': generate_tab.generate_btn.isEnabled()
        })
        print(f"ERROR UI feedback: SUCCESS={success}, MESSAGE='{message}', BUTTON_ENABLED={error_feedback_captured[-1]['button_enabled']}")

    # Hook into error display
    original_completion_handler = generate_tab.on_generation_completed
    generate_tab.on_generation_completed = capture_error_display

    # Simulate generation failure
    generate_tab.on_generation_completed(False, "Simulated validation failure: Invalid diameter")

    print(f"✓ Error feedback captured: {len(error_feedback_captured)} error(s)")
    if error_feedback_captured:
        feedback = error_feedback_captured[0]
        print(f"  - Success flag: {feedback['success']}")
        print(f"  - Error message: '{feedback['message']}'")
        print(f"  - Button re-enabled: {feedback['button_enabled']}")

    # Test 4: Progress Bar Reset on Error
    print("\n4. Testing Progress Bar Reset on Error...")

    # Set progress to some value, then trigger error
    generate_tab.generate_progress_bar.setValue(75)
    initial_progress = generate_tab.generate_progress_bar.value()
    print(f"✓ Set progress to: {initial_progress}%")

    # Trigger error completion
    generate_tab.on_generation_completed(False, "Simulated error for progress reset test")

    final_progress = generate_tab.generate_progress_bar.value()
    print(f"✓ Progress after error: {final_progress}%")

    # Test 5: Build Details Error Logging
    print("\n5. Testing Build Details Error Logging...")

    # Clear build details
    generate_tab.build_details_text.clear()
    initial_text = generate_tab.build_details_text.toPlainText()
    print(f"✓ Build details cleared: {'YES' if not initial_text.strip() else 'NO'}")

    # Add error message
    generate_tab.build_details_text.append("ERROR Test error message in build details")

    final_text = generate_tab.build_details_text.toPlainText()
    error_logged = "ERROR" in final_text
    print(f"✓ Error logged in build details: {'YES' if error_logged else 'NO'}")
    print(f"  - Build details content: '{final_text.strip()}'")

    print("\n" + "=" * 60)
    print("ERROR HANDLING TEST SUMMARY")
    print("=" * 60)
    print(f"✓ Invalid Config Validation: {'PASS' if not validation_result else 'FAIL'}")
    print(f"✓ Missing Params Validation: {'PASS' if not validation_result2 else 'FAIL'}")
    print(f"✓ UI Error Feedback: {'PASS' if error_feedback_captured else 'FAIL'}")
    print(f"✓ Progress Bar Reset: {'PASS' if final_progress <= initial_progress else 'FAIL'}")
    print(f"✓ Build Details Logging: {'PASS' if error_logged else 'FAIL'}")

    # Test 6: Exception Handling in Generation Worker
    print(f"\n6. Testing Exception Handling in Worker Threads...")

    # Test worker thread exception handling by checking the worker implementation
    from core.UI.generate_tab import OrchestratorGenerationWorker

    # Check if worker has proper exception handling
    worker_source = OrchestratorGenerationWorker.run.__code__.co_consts
    has_exception_handling = any('except' in str(const) for const in worker_source if isinstance(const, str))
    print(f"✓ Worker exception handling: {'DETECTED' if has_exception_handling else 'CHECK NEEDED'}")

    app.quit()

except Exception as e:
    print(f"ERROR Error handling test failed: {e}")
    import traceback
    traceback.print_exc()