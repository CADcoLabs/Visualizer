import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit,
                               QProgressBar, QGroupBox, QFrame, QMessageBox)
from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QFont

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

# UI utilities
from .utils import UIHelpers, THEME_COLORS, STATUS_COLORS, STYLES, LAYOUT_SPACING, WIDGET_DIMENSIONS
from .utils.generation_workers import (
    CenterPoleGenerationWorker,
    OrchestratorGenerationWorker,
    TreadGenerationWorker
)
from .utils.post_generation_processor import PostGenerationProcessor



class GenerateTab(QWidget):
    """Generate tab component for the Spiral Stair UI."""

    # Signals for communicating with main UI
    generation_requested = Signal(dict)  # Emitted when generation is requested with config
    status_message_sent = Signal(str)  # Emitted when status messages are generated

    def __init__(self, parent=None):
        super().__init__(parent)

        # Generation worker threads
        self.center_pole_worker = None
        self.tread_worker = None

        # Mock mode default state
        self.mock_mode = True

        self.setup_ui()
        self.connect_signals()

    def get_theme_aware_colors(self):
        """Get text colors that work well with current theme."""
        try:
            from .theme_manager import ThemeManager
            return THEME_COLORS['dark'] if ThemeManager.is_dark_mode() else THEME_COLORS['light']
        except ImportError:
            # Fallback to light mode colors if theme manager not available
            return THEME_COLORS['light']
    
    def setup_ui(self):
        """Setup the Generate tab UI."""
        # Main layout with proper margins
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(*LAYOUT_SPACING['tab_margins'])
        main_layout.setSpacing(LAYOUT_SPACING['component_spacing'])

        # Left: Specification Review
        left_frame = QFrame()
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(0, 0, 0, 0)

        review_group = QGroupBox("Specification Review")
        review_layout = QVBoxLayout(review_group)

        # Refresh Specifications button at top - proper button styling
        self.refresh_specs_btn = QPushButton("Refresh Specifications")
        self.refresh_specs_btn.setFixedHeight(WIDGET_DIMENSIONS['button_height']['normal'])
        self.refresh_specs_btn.setStyleSheet(STYLES['refresh_button'])
        review_layout.addWidget(self.refresh_specs_btn)

        # Add small spacing between button and textbox
        review_layout.addSpacing(LAYOUT_SPACING['medium'])

        # Create rich text document with HTML formatting and tighter spacing
        self.review_text = QTextEdit()
        # Get theme-aware colors
        colors = self.get_theme_aware_colors()
        self.review_text.setHtml(f"""
<div style="font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif; font-size: 8.5pt; line-height: 1.1; margin: 0; padding: 0;">
<p style="color: {colors['header_color']}; font-weight: bold; font-size: 9pt; margin: 0 0 2px 0;">PRELIMINARY SPECIFICATIONS - PRE GENERATION</p>
<p style="color: {colors['header_color']}; margin: 0 0 4px 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
<p style="color: {colors['warning_color']}; margin: 0 0 1px 0;">⚠ These are PRELIMINARY estimates based on configuration</p>
<p style="color: {colors['warning_color']}; margin: 0 0 4px 0;">⚠ Actual measurements will be displayed after generation</p>
<p style="color: {colors['header_color']}; font-weight: bold; margin: 0 0 1px 0;">MAIN SPECIFICATIONS:</p>
<p style="color: {colors['header_color']}; margin: 0 0 3px 0;">────────────────────────────────────────────────</p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Center Pole Diameter: </span><span style="color: #cc0000; font-weight: bold;">5.560"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Overall Height: </span><span style="color: #cc0000; font-weight: bold;">144.000"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Outside Diameter: </span><span style="color: #cc0000; font-weight: bold;">72.000"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Total Rotation: </span><span style="color: #cc0000; font-weight: bold;">450.0°</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Number of Treads: </span><span style="color: #cc0000; font-weight: bold;">16</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Riser Height: </span><span style="color: #cc0000; font-weight: bold;">9.000"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Tread Angle: </span><span style="color: #cc0000; font-weight: bold;">30.000°</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Walkline Width: </span><span style="color: #cc0000; font-weight: bold;">7.739"</span></p>
<p style="margin: 0 0 4px 0;"><span style="color: {colors['label_color']};">Walk Space: </span><span style="color: #cc0000; font-weight: bold;">31.17"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Mid-Landing: </span><span style="color: #cc0000; font-weight: bold;">Yes</span></p>
<p style="margin: 0 0 4px 0;"><span style="color: {colors['label_color']};">Rotation Direction: </span><span style="color: #cc0000; font-weight: bold;">Right Hand - Up</span></p>
<p style="color: {colors['header_color']}; font-weight: bold; margin: 0 0 1px 0;">ENABLED COMPONENTS:</p>
<p style="color: {colors['header_color']}; margin: 0 0 3px 0;">────────────────────────────────────────────────</p>
<p style="margin: 0 0 4px 0; color: {colors['value_color']};">Center Pole, Treads, Landings, Vertical Pickets, Handrail</p>
<p style="color: {colors['header_color']}; font-weight: bold; margin: 0 0 1px 0;">PICKETS:</p>
<p style="color: {colors['header_color']}; margin: 0 0 3px 0;">────────────────────────────────────────────────</p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Qty: </span><span style="color: #cc0000; font-weight: bold;">12</span><span style="color: {colors['label_color']};"> | Style: </span><span style="color: #cc0000; font-weight: bold;">vertical</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Position: </span><span style="color: #cc0000; font-weight: bold;">under_handrail</span></p>
<p style="margin: 0 0 4px 0;"><span style="color: {colors['label_color']};">Material: </span><span style="color: #cc0000; font-weight: bold;">aluminum</span></p>
<p style="color: {colors['header_color']}; margin: 0 0 2px 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
<p style="color: {colors['success_color']}; font-weight: bold; margin: 0 0 2px 0;">✓ READY TO GENERATE - PRELIMINARY ESTIMATES</p>
<p style="color: {colors['header_color']}; margin: 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
</div>
        """)
        self.review_text.setReadOnly(True)
        # Set height
        self.review_text.setMaximumHeight(WIDGET_DIMENSIONS['text_edit']['specs_max_height'])
        # Set transparent background to inherit theme colors
        self.review_text.setStyleSheet(STYLES['text_edit'])
        review_layout.addWidget(self.review_text)

        left_layout.addWidget(review_group)
        main_layout.addWidget(left_frame, 1)

        # Right: Progress and Details
        right_frame = QFrame()
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Progress group with improved styling
        progress_group = QGroupBox("Generation Progress")
        progress_layout = QVBoxLayout(progress_group)
        progress_layout.setSpacing(12)

        # Progress bar with enhanced styling
        self.generate_progress_bar = UIHelpers.create_progress_bar()
        progress_layout.addWidget(self.generate_progress_bar)

        # Status and percentage in a horizontal layout
        status_layout, self.progress_label, self.progress_percent_label = UIHelpers.create_status_and_percentage_layout()
        progress_layout.addLayout(status_layout)

        # Generate button with improved styling
        self.generate_btn = QPushButton("GENERATE STAIR")
        self.generate_btn.setFixedHeight(WIDGET_DIMENSIONS['button_height']['generate'])
        self.generate_btn.setStyleSheet(STYLES['generate_button'])
        progress_layout.addWidget(self.generate_btn, 0, Qt.AlignCenter)

        right_layout.addWidget(progress_group)

        # Build Logging group
        details_group = QGroupBox("Build Logging")
        details_layout = QVBoxLayout(details_group)

        self.build_details_text = QTextEdit()
        self.build_details_text.setPlainText("Build logging will appear here...")
        self.build_details_text.setReadOnly(True)
        self.build_details_text.setMaximumHeight(WIDGET_DIMENSIONS['text_edit']['build_log_max_height'])
        self.build_details_text.setStyleSheet(STYLES['text_edit'])
        details_layout.addWidget(self.build_details_text)

        right_layout.addWidget(details_group, 1)

        main_layout.addWidget(right_frame, 1)
    
    def connect_signals(self):
        """Connect signals for the Generate tab."""
        self.generate_btn.clicked.connect(self.on_generate_clicked)
        self.refresh_specs_btn.clicked.connect(self.refresh_specifications)
    
    def set_mock_mode(self, mock_mode):
        """Set the mock mode for generation."""
        self.mock_mode = mock_mode
    
    def refresh_specifications(self):
        """Refresh the specifications display with current configuration."""
        try:
            # Get the main window instance to collect configuration
            main_window = self.parent()
            while main_window and not hasattr(main_window, 'get_full_configuration'):
                main_window = main_window.parent()

            if main_window and hasattr(main_window, 'get_full_configuration'):
                # Get current configuration from all tabs
                config = main_window.get_full_configuration()

                # Use orchestrator to calculate full specification with derived values and compliance
                from core.orchestrator import MasterStairOrchestrator
                orchestrator = MasterStairOrchestrator()
                full_spec = orchestrator.calculate_full_specification(config)

                # Update the specifications display with calculated config
                self.update_specifications_display(full_spec)

                # Log the refresh action
                self.build_details_text.append("✓ Specifications refreshed successfully")
            else:
                # Fallback: just show a refresh message
                self.build_details_text.append("⚠ Unable to access configuration - showing default values")

        except Exception as e:
            self.build_details_text.append(f"✗ Error refreshing specifications: {str(e)}")
    
    def update_specifications_display(self, spec: dict):
        """
        Renders the pre-calculated specification data into the HTML display.
        This method contains NO calculation logic.
        """
        # Get theme-aware colors
        colors = self.get_theme_aware_colors()

        if spec.get('error'):
            # Display an error if calculation failed
            self.review_text.setHtml(f'''<div style="font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif; font-size: 8.5pt; line-height: 1.1; margin: 0; padding: 0;">
<p style="color: #cc0000; font-weight: bold; font-size: 9pt; margin: 0 0 2px 0;">ERROR CALCULATING SPECIFICATIONS</p>
<p style="color: #cc0000; margin: 0 0 4px 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
<p style="color: #cc0000; margin: 0 0 4px 0;">✗ {spec["error"]}</p>
<p style="color: #cc0000; margin: 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
</div>''')
            return

        # Extract pre-calculated values from the spec dictionary
        basic_params = spec.get('basic_parameters', {})
        calculated = spec.get('calculated_parameters', {})
        compliance = spec.get('compliance_report', {})
        components = spec.get('component_settings', {})
        picket_config = spec.get('pickets', {})

        # Raw values
        center_pole_diameter = basic_params.get('center_pole_diameter', 0)
        overall_height = basic_params.get('overall_height', 0)
        outside_diameter = basic_params.get('outside_diameter', 0)
        total_rotation = basic_params.get('total_rotation', 0)
        direction = basic_params.get('direction', 'clockwise')
        mid_landing_enabled = basic_params.get('mid_landing_enabled', False)

        # Calculated values
        number_of_treads = calculated.get('number_of_treads', 0)
        riser_height = calculated.get('riser_height', 0)
        tread_angle = calculated.get('tread_angle', 0)
        walkline_width = calculated.get('walkline_width', 0)
        walk_space = calculated.get('walk_space', 0)

        # Compliance values - Create Generate tab specific summary
        is_compliant = compliance.get('is_compliant', False)

        # Create Generate tab specific compliance summary instead of using IBC raw text
        compliance_items = []

        # Check key compliance metrics
        if walk_space >= 26.0:
            compliance_items.append(f"✅ Walk Space: {walk_space:.1f}\"")
        else:
            compliance_items.append(f"❌ Walk Space: {walk_space:.1f}\" (< 26.0\" required)")

        if walkline_width >= 6.75:
            compliance_items.append(f"✅ Walkline: {walkline_width:.1f}\"")
        else:
            compliance_items.append(f"❌ Walkline: {walkline_width:.1f}\" (< 6.75\" required)")

        if overall_height <= 151.0 or mid_landing_enabled:
            compliance_items.append(f"✅ Height: {overall_height:.0f}\"")
        else:
            compliance_items.append(f"❌ Height: {overall_height:.0f}\" > 151\" (Mid-landing required)")

        if riser_height <= 9.5:
            compliance_items.append(f"✅ Riser: {riser_height:.1f}\"")
        else:
            compliance_items.append(f"❌ Riser: {riser_height:.1f}\" (> 9.5\" max)")

        # Generate overall status
        if is_compliant:
            compliance_status = "✅ SPECIFICATIONS MEET IBC REQUIREMENTS"
            status_color = colors['success_color']
        else:
            compliance_status = "⚠ SPECIFICATIONS REQUIRE ATTENTION"
            status_color = "#cc0000"

        # Format rotation direction for display
        rotation_direction = 'Right Hand - Up' if direction == 'clockwise' else 'Left Hand - Up'

        # Build enabled components list
        enabled_components = []
        if components.get('center_pole_enabled', True): enabled_components.append('Center Pole')
        if components.get('treads_enabled', True): enabled_components.append('Treads')
        if components.get('landings_enabled', True): enabled_components.append('Landings')
        if picket_config.get('enabled', True): enabled_components.append('Vertical Pickets')
        enabled_components.append('Handrail')
        components_text = ', '.join(enabled_components) if enabled_components else 'None selected'

        # Compliance Coloring - Use theme-aware success color
        compliant_color = colors['success_color']
        non_compliant_color = "#cc0000"
        riser_color = compliant_color if riser_height <= 9.5 else non_compliant_color
        walkline_color = compliant_color if walkline_width >= 6.75 else non_compliant_color
        walk_space_color = compliant_color if walk_space >= 26.0 else non_compliant_color
        height_color = compliant_color if overall_height <= 151.0 or mid_landing_enabled else non_compliant_color
        # Mid-landing color: Green if enabled, OR if disabled but height ≤151" (not required)
        mid_landing_color = compliant_color if mid_landing_enabled or overall_height <= 151.0 else non_compliant_color

        # Colors already obtained at the beginning of the method - no need to get them again

        # Build the HTML string using ONLY the values from the spec dictionary
        html_content = f'''
<div style="font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif; font-size: 9.5pt; line-height: 1.2; margin: 0; padding: 0;">
<p style="color: {colors['header_color']}; font-weight: bold; font-size: 10pt; margin: 0 0 2px 0;">CURRENT SPECIFICATIONS - REFRESHED</p>
<p style="color: {colors['header_color']}; margin: 0 0 4px 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
<p style="color: {colors['header_color']}; font-weight: bold; margin: 0 0 1px 0;">MAIN SPECIFICATIONS:</p>
<p style="color: {colors['header_color']}; margin: 0 0 3px 0;">─────────────────────────────────────────</p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Center Pole Diameter: </span><span style="color: {compliant_color}; font-weight: bold;">{center_pole_diameter:.3f}"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Overall Height: </span><span style="color: {height_color}; font-weight: bold;">{overall_height:.3f}"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Outside Diameter: </span><span style="color: {compliant_color}; font-weight: bold;">{outside_diameter:.3f}"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Total Rotation: </span><span style="color: {compliant_color}; font-weight: bold;">{total_rotation:.1f}°</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Number of Rises: </span><span style="color: {compliant_color}; font-weight: bold;">{number_of_treads}</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Riser Height: </span><span style="color: {riser_color}; font-weight: bold;">{riser_height:.3f}"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Tread Angle: </span><span style="color: {compliant_color}; font-weight: bold;">{tread_angle:.3f}°</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Walkline Width: </span><span style="color: {walkline_color}; font-weight: bold;">{walkline_width:.3f}"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Walk Space: </span><span style="color: {walk_space_color}; font-weight: bold;">{walk_space:.2f}"</span></p>
<p style="margin: 0;"><span style="color: {colors['label_color']};">Mid-Landing: </span><span style="color: {mid_landing_color}; font-weight: bold;">{"Yes" if mid_landing_enabled else "No"}</span></p>
<p style="margin: 0 0 6px 0;"><span style="color: {colors['label_color']};">Rotation Direction: </span><span style="color: {compliant_color}; font-weight: bold;">{rotation_direction}</span></p>
<p style="color: {colors['header_color']}; font-weight: bold; margin: 0 0 1px 0;">ENABLED COMPONENTS:</p>
<p style="color: {colors['header_color']}; margin: 0 0 3px 0;">─────────────────────────────────────────</p>
<p style="margin: 0 0 4px 0; color: {colors['value_color']};">{components_text}</p>
<p style="color: {colors['header_color']}; font-weight: bold; margin: 0 0 1px 0;">IBC COMPLIANCE SUMMARY:</p>
<p style="color: {colors['header_color']}; margin: 0 0 3px 0;">─────────────────────────────────────────</p>
<p style="color: {colors['value_color']}; font-size: 8.5pt; margin: 0 0 1px 0; line-height: 1.2;">{"  |  ".join(compliance_items)}</p>
<p style="color: {colors['header_color']}; margin: 0 0 2px 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
<p style="color: {status_color}; font-weight: bold; font-size: 9pt; margin: 0 0 2px 0;">{compliance_status}</p>
<p style="color: {colors['header_color']}; margin: 0;">━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━</p>
</div>
        '''
        self.review_text.setHtml(html_content)
    
    def on_generate_clicked(self):
        """Handle generate button click."""
        # Emit signal to request generation with current configuration
        # The main UI will provide the configuration data
        self.generation_requested.emit({})
    
    def start_generation(self, config_dict):
        """Start the generation process using the orchestrator."""
        try:
            # Store config for use in component chaining
            self._current_config = config_dict

            # Disable generate button during generation
            self.generate_btn.setEnabled(False)
            self.generate_btn.setText("Generating...")

            # Clear previous details
            self.build_details_text.clear()
            self.build_details_text.append("🏗️ Starting Stair Generation...")

            # Use the orchestrator for coordinated generation
            self.start_orchestrated_generation(config_dict)

        except Exception as e:
            QMessageBox.critical(self, "Generation Error", f"Failed to start generation: {str(e)}")
            self.generate_btn.setEnabled(True)
            self.generate_btn.setText("GENERATE STAIR")

    def start_orchestrated_generation(self, config_dict):
        """Start generation using the MasterStairOrchestrator."""
        try:
            # Start generation in a thread to avoid blocking UI
            # Don't set callbacks on orchestrator - use signals from worker thread instead
            self.orchestrator_worker = OrchestratorGenerationWorker(config_dict)
            self.orchestrator_worker.generation_completed.connect(self.on_orchestrated_generation_completed)
            self.orchestrator_worker.progress_updated.connect(self.update_generation_progress)
            self.orchestrator_worker.status_updated.connect(self.update_generation_status)
            self.orchestrator_worker.log_updated.connect(self.update_build_details)
            self.orchestrator_worker.start()

        except Exception as e:
            self.build_details_text.append(f"❌ Orchestrated generation failed: {str(e)}")
            self.on_generation_completed(False, f"Orchestrated generation failed: {str(e)}")

    def update_build_details(self, message):
        """Update build details text with orchestrator log messages."""
        self.build_details_text.append(message)

    def on_orchestrated_generation_completed(self, success, message):
        """Handle completion of orchestrated generation."""
        if success:
            self.build_details_text.append("✅ Stair generation completed successfully!")
            self.build_details_text.append(message)
        else:
            self.build_details_text.append(f"❌ Stair generation failed: {message}")

        self.on_generation_completed(success, message)

    def start_center_pole_generation(self, config_dict):
        """Start center pole generation."""
        if not CENTER_POLE_AVAILABLE:
            self.build_details_text.append("❌ Center pole module not available")
            # Move on to next component
            components = config_dict.get('components', {})
            if components.get('treads', True) and TREAD_MODULE_AVAILABLE:
                self.start_tread_generation(config_dict)
            else:
                self.on_generation_completed(False, "No available modules to generate")
            return
        
        try:
            # Create and configure center pole worker thread
            self.center_pole_worker = CenterPoleGenerationWorker(config_dict, self.mock_mode)
            
            # Connect worker signals to UI update methods
            self.center_pole_worker.progress_updated.connect(self.update_generation_progress)
            self.center_pole_worker.status_updated.connect(self.update_generation_status)
            self.center_pole_worker.generation_completed.connect(self.on_center_pole_completed)
            
            # Start generation
            self.center_pole_worker.start()
            
        except Exception as e:
            self.build_details_text.append(f"❌ Center pole generation failed: {str(e)}")
            # Move on to next component
            components = config_dict.get('components', {})
            if components.get('treads', True) and TREAD_MODULE_AVAILABLE:
                self.start_tread_generation(config_dict)
            else:
                self.on_generation_completed(False, f"Center pole generation failed: {str(e)}")
    
    def start_tread_generation(self, config_dict):
        """Start tread generation."""
        if not TREAD_MODULE_AVAILABLE:
            self.build_details_text.append("❌ Tread module not available")
            self.on_generation_completed(False, "Tread module not available")
            return
        
        try:
            # Create and configure tread worker thread
            self.tread_worker = TreadGenerationWorker(config_dict, self.mock_mode)
            
            # Connect worker signals to UI update methods
            self.tread_worker.progress_updated.connect(self.update_generation_progress)
            self.tread_worker.status_updated.connect(self.update_generation_status)
            self.tread_worker.generation_completed.connect(self.on_tread_completed)
            
            # Start generation
            self.tread_worker.start()
            
        except Exception as e:
            self.build_details_text.append(f"❌ Tread generation failed: {str(e)}")
            self.on_generation_completed(False, f"Tread generation failed: {str(e)}")
    
    def on_center_pole_completed(self, success, message):
        """Handle center pole generation completion."""
        if success:
            self.build_details_text.append(f"✅ Center Pole: {message}")
            self.status_message_sent.emit(f"✅ Center Pole: {message}")
            
            # Check if we need to generate treads next
            if hasattr(self, '_current_config'):
                components = self._current_config.get('components', {})
                if components.get('treads', True) and TREAD_MODULE_AVAILABLE:
                    self.build_details_text.append("🏗️ Moving to Tread Generation...")
                    self.start_tread_generation(self._current_config)
                    return
            
            # No more components to generate
            self.on_generation_completed(True, "Center pole generation completed successfully")
        else:
            self.build_details_text.append(f"❌ Center Pole Failed: {message}")
            self.status_message_sent.emit(f"❌ Center Pole Failed: {message}")
            
            # Check if we should continue with treads despite center pole failure
            if hasattr(self, '_current_config'):
                components = self._current_config.get('components', {})
                if components.get('treads', True) and TREAD_MODULE_AVAILABLE:
                    self.build_details_text.append("⚠️ Continuing with Tread Generation despite center pole failure...")
                    self.start_tread_generation(self._current_config)
                    return
            
            # No more components and center pole failed
            self.on_generation_completed(False, f"Center pole generation failed: {message}")
        
        # Clean up worker
        if self.center_pole_worker:
            self.center_pole_worker.deleteLater()
            self.center_pole_worker = None
    
    def on_tread_completed(self, success, message):
        """Handle tread generation completion."""
        if success:
            self.build_details_text.append(f"✅ Treads: {message}")
            self.status_message_sent.emit(f"✅ Treads: {message}")
            self.on_generation_completed(True, "Stair generation completed successfully")
        else:
            self.build_details_text.append(f"❌ Treads Failed: {message}")
            self.status_message_sent.emit(f"❌ Treads Failed: {message}")
            self.on_generation_completed(False, f"Tread generation failed: {message}")
        
        # Clean up worker
        if self.tread_worker:
            self.tread_worker.deleteLater()
            self.tread_worker = None
    
    def update_generation_progress(self, percentage):
        """Update the progress bar with generation progress."""
        self.generate_progress_bar.setValue(percentage)
        self.progress_percent_label.setText(f"{percentage}%")
    
    def update_generation_status(self, status_message):
        """Update the status label with current generation step."""
        self.progress_label.setText(status_message)
        # Also update the build details text area
        self.build_details_text.append(f"[{status_message}]")
        # Forward status message to main UI for advanced settings logging
        self.status_message_sent.emit(status_message)
    
    def on_generation_completed(self, success, message):
        """Handle generation completion (success or failure)."""
        # Re-enable generate button
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("GENERATE STAIR")

        # Update progress to 100% if successful
        if success:
            self.generate_progress_bar.setValue(100)
            self.progress_percent_label.setText("100%")
            self.progress_label.setText("Generation completed successfully")
            self.build_details_text.append(f"✓ SUCCESS: {message}")
            self.status_message_sent.emit(f"✓ SUCCESS: {message}")

            # Execute post-generation AutoCAD commands if enabled
            PostGenerationProcessor.execute_post_generation_commands(
                None, self.build_details_text, self.status_message_sent
            )

            QMessageBox.information(self, "Generation Complete", message)
        else:
            self.progress_label.setText("Generation failed")
            self.build_details_text.append(f"✗ FAILED: {message}")
            self.status_message_sent.emit(f"✗ FAILED: {message}")

            QMessageBox.warning(self, "Generation Failed", message)

        # Clean up worker threads
        if hasattr(self, 'center_pole_worker') and self.center_pole_worker:
            self.center_pole_worker.deleteLater()
            self.center_pole_worker = None
        if hasattr(self, 'tread_worker') and self.tread_worker:
            self.tread_worker.deleteLater()
            self.tread_worker = None

    

    def reset_to_defaults(self):
        """
        Reset the Generate tab to a clean state as if the app was just started.
        Clears all text areas, resets progress bar, and returns to initial state.
        """
        # Reset progress bar to 0
        self.generate_progress_bar.setValue(0)

        # Reset progress labels
        if hasattr(self, 'progress_percent_label'):
            self.progress_percent_label.setText("0%")
        if hasattr(self, 'progress_label'):
            self.progress_label.setText("Ready to generate")

        # Clear build details text area
        if hasattr(self, 'build_details_text'):
            self.build_details_text.clear()
            self.build_details_text.setPlainText("Build logging will appear here...")

        # Reset specifications display to default state
        if hasattr(self, 'review_text'):
            self.review_text.setHtml(f"""
<div style="font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif; font-size: 8.5pt; line-height: 1.1; margin: 0; padding: 0;">
<h2 style="font-size: 10.5pt; margin: 0 0 6px 0; color: #2E7D32; text-decoration: underline; font-weight: bold;">Spiral Stair Specifications</h2>
<p style="margin: 0 0 6px 0; color: #555;">Configuration will be displayed here when parameters are set.</p>
<p style="margin: 0 0 6px 0; color: #555;"><i>Switch to any parameter tab to update specifications automatically.</i></p>
</div>
""")

        # Clean up any running worker threads
        if hasattr(self, 'center_pole_worker') and self.center_pole_worker:
            self.center_pole_worker.deleteLater()
            self.center_pole_worker = None
        if hasattr(self, 'tread_worker') and self.tread_worker:
            self.tread_worker.deleteLater()
            self.tread_worker = None
        if hasattr(self, 'orchestrator_worker') and self.orchestrator_worker:
            self.orchestrator_worker.deleteLater()
            self.orchestrator_worker = None