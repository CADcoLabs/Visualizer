"""
Post-generation processing utilities for AutoCAD operations.
Extracted from generate_tab.py for better code organization.
"""

import time


class PostGenerationProcessor:
    """Utility class for post-generation AutoCAD processing."""
    
    @staticmethod
    def execute_post_generation_commands(autocad_interface, build_details_text, status_signal):
        """Execute post-generation AutoCAD commands based on user preferences."""
        try:
            # Import preferences dialog to access settings
            from ..preferences_dialog import PreferencesDialog

            # Check if isometric view is enabled
            isometric_enabled = PreferencesDialog.get_isometric_view_enabled()

            # Check if zoom extents is enabled
            zoom_enabled = PreferencesDialog.get_zoom_extents_enabled()

            # If neither is enabled, skip
            if not isometric_enabled and not zoom_enabled:
                return

            # Add delay to ensure previous operations are completed
            time.sleep(0.5)

            # Create AutoCAD interface to send commands if not provided
            if not autocad_interface:
                from core.autocad_interface import create_autocad_interface
                autocad_interface = create_autocad_interface()

            if not autocad_interface.connect():
                build_details_text.append("⚠️ Post-generation commands skipped: Failed to connect to AutoCAD")
                return

            # Execute isometric view command if enabled
            if isometric_enabled:
                build_details_text.append("📐 Setting SE isometric view...")
                PostGenerationProcessor.set_se_isometric_view(autocad_interface, build_details_text)
                status_signal.emit("📐 SE isometric view applied")

            # Execute zoom extents command if enabled
            if zoom_enabled:
                build_details_text.append("🔍 Executing zoom extents...")
                autocad_interface.send_command("zoom extents\n")
                status_signal.emit("🔍 Zoom extents applied")

        except Exception as e:
            # Log error but don't fail the generation
            error_msg = f"⚠️ Post-generation commands failed: {str(e)}"
            build_details_text.append(error_msg)
            status_signal.emit(error_msg)
    
    @staticmethod
    def set_se_isometric_view(autocad_interface, build_details_text):
        """
        Set AutoCAD view to SE Isometric using multiple fallback methods.

        Args:
            autocad_interface: AutoCAD interface object
            build_details_text: Text widget for logging status messages
        """
        try:
            # Method 1: Direct COM API (BEST - zero-interaction automation)
            if hasattr(autocad_interface, 'acad_doc') and autocad_interface.acad_doc:
                doc = autocad_interface.acad_doc
                vport = doc.ActiveViewport
                vport.Direction = [1, -1, 1]  # SE Isometric (X, Y, Z)
                doc.ActiveViewport = vport  # Commit changes
                return

        except Exception as e:
            # Fallback to SendCommand methods
            try:
                # Method 2: Named view shortcut (SIMPLEST SendCommand)
                autocad_interface.send_command("_-VIEW _SEISO\n")
                return

            except Exception as e2:
                try:
                    # Method 3: VPOINT with hyphen prefix (prevents interactive prompts)
                    autocad_interface.send_command("_-VPOINT 1,-1,1\n")
                    return

                except Exception as e3:
                    # Log all errors but don't fail
                    build_details_text.append(f"⚠️ All isometric view methods failed: {e}, {e2}, {e3}")
