"""
Mock AutoCAD Interface for VISUALIZER Project.

This is a stub interface that allows the UI to function without AutoCAD.
All methods return success but perform no actual AutoCAD operations.
This enables input validation and IBC compliance checking without graphics output.
"""

import logging
from typing import Dict, Any, Optional


class MockAutoCADInterface:
    """Mock interface that mimics AutoCAD interface but does nothing."""

    def __init__(self):
        """Initialize mock AutoCAD interface."""
        self.logger = logging.getLogger("mock.autocad_interface")
        self.logger.info("Mock AutoCAD interface initialized - no actual AutoCAD connection")
        self.connected = True  # Always "connected" in mock mode

    def connect(self) -> bool:
        """Mock connection always succeeds."""
        self.logger.info("Mock AutoCAD connection (no real connection)")
        return True

    def disconnect(self):
        """Mock disconnection."""
        self.logger.info("Mock AutoCAD disconnection")
        self.connected = False

    def is_connected(self) -> bool:
        """Mock connection status."""
        return self.connected

    def create_entity(self, entity_type: str, params: Dict[str, Any]) -> bool:
        """Mock entity creation - logs but does nothing."""
        self.logger.debug(f"Mock: Would create {entity_type} with params: {params}")
        return True

    def get_document(self):
        """Mock document retrieval."""
        self.logger.debug("Mock: Returning mock document")
        return MockDocument()

    def execute_command(self, command: str) -> bool:
        """Mock command execution."""
        self.logger.debug(f"Mock: Would execute command: {command}")
        return True


class MockDocument:
    """Mock AutoCAD document object."""

    def __init__(self):
        """Initialize mock document."""
        self.modelspace = MockModelSpace()

    def save(self, filename: Optional[str] = None) -> bool:
        """Mock save operation."""
        return True


class MockModelSpace:
    """Mock AutoCAD model space."""

    def __init__(self):
        """Initialize mock model space."""
        self.entities = []

    def add_entity(self, entity_type: str, *args, **kwargs):
        """Mock entity addition."""
        self.entities.append({"type": entity_type, "args": args, "kwargs": kwargs})
        return MockEntity()


class MockEntity:
    """Mock AutoCAD entity."""

    def __init__(self):
        """Initialize mock entity."""
        self.properties = {}

    def __setitem__(self, key, value):
        """Mock property setting."""
        self.properties[key] = value

    def __getitem__(self, key):
        """Mock property getting."""
        return self.properties.get(key)


def create_autocad_interface() -> MockAutoCADInterface:
    """
    Factory function to create AutoCAD interface.

    In VISUALIZER, this always returns a mock interface since there's
    no AutoCAD integration in this project.

    Returns:
        MockAutoCADInterface instance
    """
    logger = logging.getLogger("autocad_interface")
    logger.info("Creating mock AutoCAD interface (VISUALIZER has no AutoCAD integration)")
    return MockAutoCADInterface()


# Convenience function for compatibility
def get_autocad_interface() -> MockAutoCADInterface:
    """Get AutoCAD interface instance."""
    return create_autocad_interface()


# Alias for compatibility with OriginalApp orchestrator
AutoCADInterface = MockAutoCADInterface
