"""
User Preferences Manager
Handles loading, saving, and managing user preferences for the VISUALIZER application.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional
from PySide6.QtCore import QObject, Signal


class UserPreferencesManager(QObject):
    """
    Manages user preferences for the application.

    Preferences are stored in config/user_preferences.json and include:
    - Window geometry (size, position, maximized state)
    - Splitter positions
    - Viewer visibility and settings
    - Update mode (real-time vs manual)
    """

    # Signal emitted when preferences are loaded or saved
    preferences_changed = Signal(dict)

    def __init__(self, preferences_file: Optional[str] = None):
        """
        Initialize the preferences manager.

        Args:
            preferences_file: Path to preferences JSON file.
                            If None, uses default 'config/user_preferences.json'
        """
        super().__init__()

        if preferences_file is None:
            # Default to config/user_preferences.json
            base_dir = Path(__file__).resolve().parent.parent  # Go up to project root
            self.preferences_file = base_dir / "config" / "user_preferences.json"
        else:
            self.preferences_file = Path(preferences_file)

        # Ensure config directory exists
        self.preferences_file.parent.mkdir(parents=True, exist_ok=True)

        # Internal preferences storage
        self._preferences = self._get_default_preferences()

        # Load existing preferences if file exists
        if self.preferences_file.exists():
            self.load_preferences()

    def _get_default_preferences(self) -> Dict[str, Any]:
        """
        Get default preferences.

        Returns:
            Dictionary of default preferences
        """
        return {
            "window": {
                "width": 1400,
                "height": 800,
                "x": 100,
                "y": 100,
                "maximized": False
            },
            "splitter": {
                "ui_panel_width": 560,
                "viewer_panel_width": 840
            },
            "viewer": {
                "visible": True,
                "realtime_updates": False,
                "material": "Brushed Aluminum",
                "lighting": "Studio",
                "camera_view": "Isometric",
                "enable_shadows": False  # Shadows disabled by default (can cause GPU compatibility issues)
            },
            "appearance": {
                "dark_mode": False
            }
        }

    def load_preferences(self) -> Dict[str, Any]:
        """
        Load preferences from JSON file.

        Returns:
            Dictionary of loaded preferences
        """
        try:
            with open(self.preferences_file, 'r') as f:
                loaded = json.load(f)

            # Merge with defaults (in case new preferences were added)
            self._preferences = self._merge_preferences(self._get_default_preferences(), loaded)

            self.preferences_changed.emit(self._preferences)
            return self._preferences

        except (FileNotFoundError, json.JSONDecodeError) as e:
            # File doesn't exist or is corrupted, use defaults
            print(f"Could not load preferences: {e}. Using defaults.")
            self._preferences = self._get_default_preferences()
            return self._preferences

    def save_preferences(self) -> bool:
        """
        Save current preferences to JSON file.

        Returns:
            True if save successful, False otherwise
        """
        try:
            with open(self.preferences_file, 'w') as f:
                json.dump(self._preferences, f, indent=2)

            self.preferences_changed.emit(self._preferences)
            return True

        except Exception as e:
            print(f"Error saving preferences: {e}")
            return False

    def get_preference(self, key: str, default: Any = None) -> Any:
        """
        Get a preference value using dot notation.

        Args:
            key: Dot-separated key (e.g., "window.width" or "viewer.visible")
            default: Default value if key not found

        Returns:
            Preference value or default
        """
        keys = key.split('.')
        value = self._preferences

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set_preference(self, key: str, value: Any) -> None:
        """
        Set a preference value using dot notation.

        Args:
            key: Dot-separated key (e.g., "window.width" or "viewer.visible")
            value: Value to set
        """
        keys = key.split('.')
        target = self._preferences

        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]

        # Set the final key
        target[keys[-1]] = value

    def get_all_preferences(self) -> Dict[str, Any]:
        """
        Get all preferences.

        Returns:
            Dictionary of all preferences
        """
        return self._preferences.copy()

    def reset_to_defaults(self) -> None:
        """Reset all preferences to defaults."""
        self._preferences = self._get_default_preferences()
        self.save_preferences()

    def _merge_preferences(self, defaults: Dict, loaded: Dict) -> Dict:
        """
        Merge loaded preferences with defaults.

        This ensures that new preferences added in updates are included
        even if the user's saved preferences don't have them yet.

        Args:
            defaults: Default preferences dictionary
            loaded: Loaded preferences dictionary

        Returns:
            Merged preferences dictionary
        """
        merged = defaults.copy()

        for key, value in loaded.items():
            if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
                # Recursively merge nested dictionaries
                merged[key] = self._merge_preferences(merged[key], value)
            else:
                # Overwrite with loaded value
                merged[key] = value

        return merged
