"""
Custom Tooltip Manager - Loads tooltips from JSON configuration file.
Provides centralized, customizable tooltip management for the entire application.
"""

import json
import os
from typing import Dict, Optional


class CustomTooltipManager:
    """
    Manages customizable tooltips loaded from JSON configuration.

    This provides a centralized way to manage all UI tooltips in the application,
    making them easily customizable by editing the tooltips.json file.
    """

    _instance = None
    _tooltips = {}

    def __new__(cls):
        """Singleton pattern to ensure single tooltip manager instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_tooltips()
        return cls._instance

    def _load_tooltips(self):
        """Load tooltips from the JSON configuration file."""
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
            'config', 'tooltips.json'
        )

        try:
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    self._tooltips = json.load(f)
                print(f"[TOOLTIP] Loaded tooltips from: {config_path}")
            else:
                print(f"[TOOLTIP] Configuration file not found: {config_path}")
                self._tooltips = {}
        except Exception as e:
            print(f"[TOOLTIP] Error loading tooltips: {e}")
            self._tooltips = {}

    def get_tooltip(self, category: str, key: str) -> Optional[str]:
        """
        Get a tooltip by category and key.

        Args:
            category: Category (e.g., 'ui_tooltips', 'menu_tooltips', 'button_tooltips')
            key: Specific tooltip key within the category

        Returns:
            Tooltip text if found, None otherwise
        """
        return self._tooltips.get(category, {}).get(key)

    def get_ui_tooltip(self, key: str) -> Optional[str]:
        """Get a UI tooltip by key."""
        return self.get_tooltip('ui_tooltips', key)

    def get_menu_tooltip(self, key: str) -> Optional[str]:
        """Get a menu tooltip by key."""
        return self.get_tooltip('menu_tooltips', key)

    def get_button_tooltip(self, key: str) -> Optional[str]:
        """Get a button tooltip by key."""
        return self.get_tooltip('button_tooltips', key)

    def set_tooltip_if_available(self, widget, category: str, key: str):
        """
        Set tooltip on a widget if available in configuration.

        Args:
            widget: Qt widget to set tooltip on
            category: Tooltip category
            key: Tooltip key
        """
        tooltip_text = self.get_tooltip(category, key)
        if tooltip_text and hasattr(widget, 'setToolTip'):
            widget.setToolTip(tooltip_text)

    def set_ui_tooltip(self, widget, key: str):
        """Set UI tooltip on widget if available."""
        self.set_tooltip_if_available(widget, 'ui_tooltips', key)

    def set_menu_tooltip(self, widget, key: str):
        """Set menu tooltip on widget if available."""
        self.set_tooltip_if_available(widget, 'menu_tooltips', key)

    def set_button_tooltip(self, widget, key: str):
        """Set button tooltip on widget if available."""
        self.set_tooltip_if_available(widget, 'button_tooltips', key)

    def reload_tooltips(self):
        """Reload tooltips from configuration file."""
        self._load_tooltips()

    def list_available_tooltips(self) -> Dict:
        """Return all available tooltips for debugging/inspection."""
        return self._tooltips.copy()


# Global instance for easy access
tooltip_manager = CustomTooltipManager()