"""
UI constants and configuration values.
"""

from PySide6.QtGui import QFont

# Default center pole sizes from center_pole_sizes.ini
DEFAULT_CENTER_POLE_SIZES = {
    "5.563\" (Default)": 5.563,
    "4.0\" Standard": 4.0,
    "6.0\" Standard": 6.0,
    "8.0\" Heavy Duty": 8.0
}

# Validation ranges for parameters
VALIDATION_RANGES = {
    'diameter': {'min': 36.0, 'max': 144.0, 'default': 72.0},
    'height': {'min': 24.0, 'max': 240.0, 'default': 144.0},
    'rotation': {'min': 90.0, 'max': 720.0, 'default': 450.0},
    'center_pole_extension': {'min': 1.0, 'max': 220.0, 'default': 0.0},
    'mid_landing_position': {'min': 1, 'max': 20, 'default': 8}
}

# Default parameter values
DEFAULT_PARAMETERS = {
    'outside_diameter': '72',
    'height': '144',
    'rotation': '450',
    'center_pole_diameter': 5.563,
    'extension_value': '0',
    'mid_landing_position': '8'
}

# Component default states
DEFAULT_COMPONENT_STATES = {
    'center_pole_enabled': True,
    'treads_enabled': True,
    'landings_enabled': True,
    'mid_landing_enabled': False,
    'ibc_compliance_enabled': True
}

# Direction button mapping
DIRECTION_MAPPING = {
    1: 'clockwise',
    2: 'counterclockwise'
}

# Direction display text
DIRECTION_DISPLAY = {
    'clockwise': 'Right Hand - Up',
    'counterclockwise': 'Left Hand - Up'
}

# Status colors and text
STATUS_COLORS = {
    'valid': '#00aa00',      # Green
    'invalid': '#ff0000',    # Red
    'warning': '#ffaa00',    # Orange
    'info': '#5a9fd4',       # Blue
    'success': '#00aa00',    # Green
    'disabled': '#888888'    # Gray
}

STATUS_TEXT = {
    'valid': 'Valid',
    'invalid': 'Invalid',
    'non_compliant': 'NON-COMPLIANT',
    'ready': 'Ready to generate...',
    'generating': 'Generating...',
    'completed': 'Generation completed successfully',
    'failed': 'Generation failed'
}

# IBC compliance thresholds
IBC_THRESHOLDS = {
    'max_riser_height': 9.5,
    'min_walkline_width': 6.75,
    'min_walk_space': 26.0,
    'max_height_without_landing': 151.0,
    'max_picket_spacing': 4.0
}

# UI styling constants
STYLES = {
    'generate_button': """
        QPushButton {
            background-color: #4CAF50;
            border: 2px solid #45a049;
            border-radius: 6px;
            color: white;
            font-weight: bold;
            font-size: 10pt;
            padding: 8px 16px;
        }
        QPushButton:hover {
            background-color: #45a049;
            border-color: #3e8e41;
        }
        QPushButton:pressed {
            background-color: #3e8e41;
        }
        QPushButton:disabled {
            background-color: #cccccc;
            border-color: #999999;
            color: #666666;
        }
    """,
    'refresh_button': """
        QPushButton {
            border: 1px solid #a8a8a8;
            border-radius: 3px;
            font-weight: normal;
            font-size: 9pt;
            padding: 6px 12px;
        }
        QPushButton:hover {
            border-color: #888888;
        }
        QPushButton:pressed {
            border-color: #666666;
        }
    """,
    'text_edit': "QTextEdit { background-color: transparent; border: 1px solid #a8a8a8; }",
    'text_edit_ibc': """
        QTextEdit {
            border: 2px solid #cccccc;
            border-radius: 5px;
            background-color: transparent;
            font-family: Arial, 'Helvetica Neue', Helvetica, sans-serif;
            font-size: 10pt;
            padding: 6px;
        }
    """
}

# Layout constants
LAYOUT_SPACING = {
    'small': 3,
    'medium': 6,
    'large': 8,
    'extra_large': 10,
    'component_spacing': 15,
    'tab_margins': (15, 15, 15, 15),
    'group_margins': (15, 10, 15, 10)
}

# Widget dimensions
WIDGET_DIMENSIONS = {
    'button_height': {
        'normal': 32,
        'generate': 36
    },
    'progress_bar': {
        'height': 24
    },
    'text_edit': {
        'ibc_min_height': 100,
        'ibc_max_height': 100,
        'ibc_min_width': 750,
        'specs_max_height': 464,
        'build_log_max_height': 250
    }
}

# Font settings
FONTS = {
    'default': QFont('Arial', 9),
    'header': QFont('Arial', 9, QFont.Bold),
    'small': QFont('Arial', 8),
    'specs': 'Arial, "Helvetica Neue", Helvetica, sans-serif'
}

# Theme colors
THEME_COLORS = {
    'dark': {
        'label_color': '#cccccc',
        'value_color': '#ffffff',
        'header_color': '#5a9fd4',
        'warning_color': '#ffaa00',
        'error_color': '#ff4444',
        'success_color': '#00aa00'
    },
    'light': {
        'label_color': 'black',
        'value_color': 'black',
        'header_color': '#0066cc',
        'warning_color': '#ff6600',
        'error_color': '#cc0000',
        'success_color': '#00aa00'
    }
}

# Progress bar colors
PROGRESS_BAR_COLORS = {
    'chunk_gradient': {
        'start': '#87CEEB',
        'end': '#4682B4'
    }
}

# Error messages
ERROR_MESSAGES = {
    'invalid_input': 'Invalid input values: {}',
    'parameter_validation': 'Parameter validation failed',
    'module_not_available': '{} module not available',
    'connection_failed': 'Failed to connect to AutoCAD interface',
    'generation_error': 'Error during generation: {}'
}

# Warning messages
WARNING_MESSAGES = {
    'configuration_unavailable': 'Unable to access configuration - showing default values',
    'refresh_error': 'Error refreshing specifications: {}'
}

# Success messages
SUCCESS_MESSAGES = {
    'specifications_refreshed': '✓ Specifications refreshed successfully',
    'generation_completed': '✅ Stair generation completed successfully!',
    'module_generated': '✅ {} created successfully'
}

# Component names for display
COMPONENT_DISPLAY_NAMES = {
    'center_pole_enabled': 'Center Pole',
    'treads_enabled': 'Treads',
    'landings_enabled': 'Landings',
    'vertical_pickets': 'Vertical Pickets',
    'handrail': 'Handrail'
}

# File paths
CONFIG_PATHS = {
    'center_pole_sizes': 'center_pole_sizes.ini',
    'default_config': 'config/default_config.json'
}

# Environment variable names
ENV_VARS = {
    'mock_mode': 'AUTOCAD_MOCK_MODE'
}