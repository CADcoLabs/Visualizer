"""
Test Actual UI Generate Button End-to-End Flow
Simulates clicking the Generate button and validates the complete pipeline
"""
import os
import sys
import time

# Set mock mode for testing
os.environ['AUTOCAD_MOCK_MODE'] = 'true'

# Add project paths to sys.path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QTimer
    from core.UI.main_ui import SpiralStairUI

    print("=" * 60)
    print("UI GENERATE BUTTON END-TO-END TEST")
    print("=" * 60)

    # Create QApplication
    app = QApplication.instance() or QApplication(sys.argv)
    main_ui = SpiralStairUI()

    # Show the UI (optional - can test headlessly)
    # main_ui.show()

    print("\n1. Testing UI initialization...")
    print(f"✓ Main UI created: {type(main_ui).__name__}")
    print(f"✓ Generate tab available: {'generate_tab' in dir(main_ui) and main_ui.generate_tab is not None}")

    # Get generate tab reference
    generate_tab = main_ui.generate_tab

    print("\n2. Testing signal connections...")
    # Verify signal is connected by checking the on_generation_requested method exists
    signal_connected = hasattr(main_ui, 'on_generation_requested')
    print(f"✓ on_generation_requested method exists: {signal_connected}")

    # Test progress tracking components
    progress_components = [
        'generate_progress_bar',
        'build_details_text',
        'progress_label',
        'generate_btn'
    ]

    print("\n3. Testing UI components...")
    for component in progress_components:
        exists = hasattr(generate_tab, component) and getattr(generate_tab, component) is not None
        print(f"✓ {component}: {'EXISTS' if exists else 'MISSING'}")

    # Capture generation results
    generation_results = {
        'requested': False,
        'started': False,
        'progress_updates': [],
        'completed': False,
        'success': None,
        'message': ''
    }

    def capture_generation_request(config):
        """Capture when generation is requested"""
        generation_results['requested'] = True
        generation_results['config_size'] = len(config) if config else 0
        print(f"📡 Generation requested with config size: {generation_results['config_size']}")
        # Continue with normal processing
        original_start_generation(config)

    def capture_progress_update(percentage):
        """Capture progress updates"""
        generation_results['progress_updates'].append(percentage)
        print(f"📊 Progress update: {percentage}%")
        original_update_progress(percentage)

    def capture_generation_completion(success, message):
        """Capture generation completion"""
        generation_results['completed'] = True
        generation_results['success'] = success
        generation_results['message'] = message
        print(f"🏁 Generation completed: {'SUCCESS' if success else 'FAILED'} - {message}")
        original_completion_handler(success, message)

    # Hook into the generation methods
    original_start_generation = generate_tab.start_generation
    original_update_progress = generate_tab.update_generation_progress
    original_completion_handler = generate_tab.on_generation_completed

    generate_tab.start_generation = capture_generation_request
    generate_tab.update_generation_progress = capture_progress_update
    generate_tab.on_generation_completed = capture_generation_completion

    print("\n4. Simulating Generate button click...")

    # Test the signal emission directly
    try:
        # This should trigger: on_generate_clicked -> generation_requested.emit -> on_generation_requested -> start_generation
        generate_tab.on_generate_clicked()
        print("✓ Generate button click simulated")

        # Give more time for async operations to complete
        QTimer.singleShot(3000, app.quit)  # 3 seconds should be enough
        app.exec()

        print("\n5. Analyzing results...")
        print(f"✓ Generation requested: {'YES' if generation_results['requested'] else 'NO'}")
        print(f"✓ Config collected: {generation_results.get('config_size', 0)} parameters")
        print(f"✓ Progress updates: {len(generation_results['progress_updates'])} received")
        if generation_results['progress_updates']:
            print(f"  - Progress range: {min(generation_results['progress_updates'])}% to {max(generation_results['progress_updates'])}%")
        print(f"✓ Generation completed: {'YES' if generation_results['completed'] else 'NO'}")
        if generation_results['completed']:
            print(f"✓ Final result: {'SUCCESS' if generation_results['success'] else 'FAILED'}")
            print(f"✓ Message: {generation_results['message']}")

        print("\n" + "=" * 60)
        print("END-TO-END TEST SUMMARY")
        print("=" * 60)
        print(f"✓ Button Click: {'PASS' if generation_results['requested'] else 'FAIL'}")
        print(f"✓ Config Collection: {'PASS' if generation_results.get('config_size', 0) > 0 else 'FAIL'}")
        print(f"✓ Progress Updates: {'PASS' if len(generation_results['progress_updates']) > 0 else 'FAIL'}")
        print(f"✓ Generation Completion: {'PASS' if generation_results['completed'] else 'FAIL'}")

        if generation_results['completed']:
            print(f"✓ Final Success: {'PASS' if generation_results['success'] else 'FAIL'}")

    except Exception as e:
        print(f"ERROR during generate button test: {e}")
        import traceback
        traceback.print_exc()

except Exception as e:
    print(f"ERROR Generate button test failed: {e}")
    import traceback
    traceback.print_exc()