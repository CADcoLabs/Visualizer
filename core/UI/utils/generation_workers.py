"""
Background worker threads for spiral stair generation operations.
Extracted from generate_tab.py for better code organization.
"""

import os
from PySide6.QtCore import QThread, Signal

# Module integrations
try:
    from modules.center_pole_module import CenterPoleModule
    from modules.tread_module import TreadModule
    from core.orchestrator import MasterStairOrchestrator
    from core.autocad_interface import create_autocad_interface
    CENTER_POLE_AVAILABLE = True
    TREAD_MODULE_AVAILABLE = True
except ImportError as e:
    print(f"Module availability check: {e}")
    CENTER_POLE_AVAILABLE = False
    TREAD_MODULE_AVAILABLE = False


class CenterPoleGenerationWorker(QThread):
    """Worker thread for center pole generation to avoid blocking the UI."""
    
    # Signals for communication with main UI thread
    progress_updated = Signal(int)  # Progress percentage (0-100)
    status_updated = Signal(str)    # Status message
    generation_completed = Signal(bool, str)  # Success flag and message
    
    def __init__(self, config_dict, mock_mode=True):
        super().__init__()
        self.config_dict = config_dict
        self.mock_mode = mock_mode
        
    def run(self):
        """Run the center pole generation in background thread."""
        try:
            self.status_updated.emit("Initializing center pole generation...")
            self.progress_updated.emit(10)
            
            # Set environment for mock mode
            if self.mock_mode:
                os.environ['AUTOCAD_MOCK_MODE'] = 'true'
            else:
                os.environ['AUTOCAD_MOCK_MODE'] = 'false'
            
            self.status_updated.emit("Creating center pole module...")
            self.progress_updated.emit(20)
            
            # Create center pole module instance
            center_pole_module = CenterPoleModule()
            
            self.status_updated.emit("Validating parameters...")
            self.progress_updated.emit(30)
            
            # Validate parameters
            if not center_pole_module.validate_parameters(self.config_dict):
                self.generation_completed.emit(False, "Parameter validation failed")
                return
            
            self.status_updated.emit("Connecting to AutoCAD interface...")
            self.progress_updated.emit(50)
            
            # Create AutoCAD interface
            autocad_interface = create_autocad_interface()
            
            if not autocad_interface.connect():
                self.generation_completed.emit(False, "Failed to connect to AutoCAD interface")
                return
            
            self.status_updated.emit("Generating center pole geometry...")
            self.progress_updated.emit(70)
            
            # Generate the center pole
            success = center_pole_module.generate_geometry(autocad_interface, self.config_dict)
            
            self.progress_updated.emit(90)
            
            # Get geometry info for confirmation
            geometry_info = center_pole_module.get_geometry_info()
            
            self.status_updated.emit("Center pole generation completed")
            self.progress_updated.emit(100)
            
            if success:
                message = f"Center pole created successfully! Diameter: {geometry_info.get('diameter', 'N/A')}\", Height: {geometry_info.get('height', 'N/A')}\""
                self.generation_completed.emit(True, message)
            else:
                self.generation_completed.emit(False, "Center pole generation failed")
                
        except Exception as e:
            self.generation_completed.emit(False, f"Error during generation: {str(e)}")
        finally:
            # Clean up environment
            if 'AUTOCAD_MOCK_MODE' in os.environ:
                del os.environ['AUTOCAD_MOCK_MODE']


class OrchestratorGenerationWorker(QThread):
    """Worker thread for orchestrator-based generation to avoid blocking the UI."""

    generation_completed = Signal(bool, str)  # Success flag and message
    progress_updated = Signal(int)  # Progress percentage (0-100)
    status_updated = Signal(str)    # Status message
    log_updated = Signal(str)       # Log message

    def __init__(self, config_dict):
        super().__init__()
        self.config_dict = config_dict

    def run(self):
        """Run the orchestrated generation in background thread."""
        try:
            # Create orchestrator without UI callbacks to avoid threading issues
            orchestrator = MasterStairOrchestrator()

            # Set thread-safe callbacks that emit signals
            orchestrator.set_callbacks(
                progress_callback=self._emit_progress,
                status_callback=self._emit_status,
                log_callback=self._emit_log
            )

            # Generate stair using orchestrator
            success = orchestrator.generate_stair(self.config_dict)

            if success:
                self.generation_completed.emit(True, "All enabled components generated successfully")
            else:
                # Get status for detailed error info
                status = orchestrator.get_generation_status()
                error_details = []
                for name, comp_status in status.get('components', {}).items():
                    if comp_status.get('error'):
                        error_details.append(f"{name}: {comp_status['error']}")

                error_msg = "; ".join(error_details) if error_details else "Generation failed for unknown reasons"
                self.generation_completed.emit(False, error_msg)

        except Exception as e:
            self.generation_completed.emit(False, f"Generation error: {str(e)}")

    def _emit_progress(self, progress):
        """Thread-safe progress callback that emits signal."""
        if isinstance(progress, (int, float)):
            self.progress_updated.emit(int(progress))

    def _emit_status(self, status):
        """Thread-safe status callback that emits signal."""
        if isinstance(status, str):
            self.status_updated.emit(status)

    def _emit_log(self, message):
        """Thread-safe log callback that emits signal."""
        if isinstance(message, str):
            self.log_updated.emit(message)


class TreadGenerationWorker(QThread):
    """Worker thread for tread generation to avoid blocking the UI."""
    
    # Signals for communication with main UI thread
    progress_updated = Signal(int)  # Progress percentage (0-100)
    status_updated = Signal(str)    # Status message
    generation_completed = Signal(bool, str)  # Success flag and message
    
    def __init__(self, config_dict, mock_mode=True):
        super().__init__()
        self.config_dict = config_dict
        self.mock_mode = mock_mode
        
    def run(self):
        """Run the tread generation in background thread."""
        try:
            self.status_updated.emit("Initializing tread generation...")
            self.progress_updated.emit(10)
            
            # Set environment for mock mode
            if self.mock_mode:
                os.environ['AUTOCAD_MOCK_MODE'] = 'true'
            else:
                os.environ['AUTOCAD_MOCK_MODE'] = 'false'
            
            self.status_updated.emit("Creating tread module...")
            self.progress_updated.emit(20)
            
            # Create tread module instance
            tread_module = TreadModule()
            
            self.status_updated.emit("Validating tread parameters...")
            self.progress_updated.emit(30)
            
            # Validate parameters
            if not tread_module.validate_parameters(self.config_dict):
                self.generation_completed.emit(False, "Tread parameter validation failed")
                return
            
            self.status_updated.emit("Connecting to AutoCAD interface...")
            self.progress_updated.emit(40)
            
            # Create AutoCAD interface
            autocad_interface = create_autocad_interface()
            
            if not autocad_interface.connect():
                self.generation_completed.emit(False, "Failed to connect to AutoCAD interface")
                return
            
            self.status_updated.emit("Calculating tread geometry...")
            self.progress_updated.emit(50)
            
            self.status_updated.emit("Generating tread geometries...")
            self.progress_updated.emit(70)
            
            # Generate the treads
            success = tread_module.generate_geometry(autocad_interface, self.config_dict)
            
            self.progress_updated.emit(90)
            
            # Get geometry info for confirmation
            geometry_info = tread_module.get_geometry_info()
            
            self.status_updated.emit("Tread generation completed")
            self.progress_updated.emit(100)
            
            if success:
                tread_count = geometry_info.get('tread_count', 'N/A')
                riser_height = geometry_info.get('riser_height', 'N/A')
                mid_landing_info = ""
                if geometry_info.get('mid_landing_index', -1) >= 0:
                    mid_landing_info = f", Mid-landing at step #{geometry_info.get('mid_landing_index', 0) + 1}"
                message = f"Treads created successfully! Count: {tread_count}, Riser: {riser_height:.3f}\"{mid_landing_info}"
                self.generation_completed.emit(True, message)
            else:
                error_msg = tread_module.last_error or "Tread generation failed"
                self.generation_completed.emit(False, error_msg)
                
        except Exception as e:
            self.generation_completed.emit(False, f"Error during tread generation: {str(e)}")
        finally:
            # Clean up environment
            if 'AUTOCAD_MOCK_MODE' in os.environ:
                del os.environ['AUTOCAD_MOCK_MODE']
