"""
Connection Management Component for Spiral Stair Creator System.

This component handles AutoCAD connection lifecycle with retry logic, health checking,
and comprehensive error handling following the Coordinated Component Pattern.

Author: System
Date: 2025-09-03
"""

import os
import time
import uuid
from dataclasses import dataclass, field
from typing import Optional, Any, List, Dict
from datetime import datetime

# Core imports - existing system components only
from ..logging_config import get_logger
from ..exceptions import AutoCADConnectionError, SpiralStairException
from ..autocad_connection import AutoCADConnectionManager


@dataclass
class ConnectionConfigDTO:
    """Configuration for AutoCAD connection operations."""
    max_retries: int = 3
    retry_delay: float = 1.0
    timeout_seconds: int = 30
    auto_start_autocad: bool = True
    make_visible: bool = True


@dataclass 
class ConnectionResultDTO:
    """Result of connection establishment operations."""
    success: bool = field()
    connection_id: str = field()
    autocad_version: Optional[str] = None
    error_message: Optional[str] = None
    retry_count: int = 0
    connection_time: float = 0.0


@dataclass
class DisconnectionResultDTO:
    """Result of disconnection operations."""
    success: bool = field()
    connection_id: str = field()
    error_message: Optional[str] = None
    cleanup_performed: bool = False


@dataclass
class HealthStatusDTO:
    """Health status of AutoCAD connection."""
    is_connected: bool = field()
    is_responsive: bool = field()
    last_check_time: float = field()
    error_count: int = 0
    warnings: List[str] = None
    connection_duration: float = 0.0
    
    def __post_init__(self):
        if self.warnings is None:
            self.warnings = []


@dataclass
class AutoCADObjectsDTO:
    """Container for AutoCAD COM objects."""
    application: Optional[Any] = None
    document: Optional[Any] = None
    model_space: Optional[Any] = None
    connection_time: float = 0.0
    connection_id: str = ""


class ConnectionManagementComponent:
    """
    Manages AutoCAD connection lifecycle with retry logic and health monitoring.
    
    This component provides connection establishment, health checking, and
    disconnection operations with comprehensive error handling and logging.
    Supports both Real and Mock modes for testing.
    """
    
    def __init__(self, autocad_interface=None):
        """Initialize the connection management component."""
        self.logger = get_logger(__name__)
        self.autocad_interface = autocad_interface
        self.connection_manager: Optional[AutoCADConnectionManager] = None
        self.connection_id: Optional[str] = None
        self.connection_start_time: Optional[float] = None
        self.error_count: int = 0
        self.is_mock_mode: bool = os.getenv('AUTOCAD_MOCK_MODE', '').lower() == 'true'
        self.last_health_check: float = 0.0
        self.connection_warnings: List[str] = []
        
        self.logger.info(f"ConnectionManagementComponent initialized (mock_mode={self.is_mock_mode})")
    
    def establish_connection(self, connection_config: ConnectionConfigDTO) -> ConnectionResultDTO:
        """
        Establish connection to AutoCAD with retry logic.
        
        Args:
            connection_config: Configuration parameters for connection
            
        Returns:
            ConnectionResultDTO with connection results
        """
        connection_start = time.time()
        connection_id = str(uuid.uuid4())
        
        self.logger.info(f"Attempting to establish AutoCAD connection (ID: {connection_id})")
        self.logger.debug(f"Connection config: retries={connection_config.max_retries}, "
                         f"delay={connection_config.retry_delay}s, "
                         f"timeout={connection_config.timeout_seconds}s")
        
        if self.is_mock_mode:
            return self._establish_mock_connection(connection_id, connection_start)
        
        # Real connection logic
        try:
            # Initialize connection manager
            self.connection_manager = AutoCADConnectionManager(
                max_retries=connection_config.max_retries,
                retry_delay=connection_config.retry_delay
            )
            
            # Attempt connection with timeout handling
            connection_successful = False
            retry_count = 0
            last_error = None
            
            for attempt in range(connection_config.max_retries):
                try:
                    self.logger.debug(f"Connection attempt {attempt + 1}/{connection_config.max_retries}")
                    
                    # Set timeout for this attempt
                    attempt_start = time.time()
                    
                    # Perform connection
                    connection_successful = self.connection_manager.connect()
                    
                    if connection_successful:
                        # Verify connection is working
                        if not self.connection_manager.is_connected():
                            raise AutoCADConnectionError("Connection established but not responsive")
                        
                        # Set visibility if requested
                        if connection_config.make_visible:
                            try:
                                app = self.connection_manager.get_application()
                                if app:
                                    app.Visible = True
                                    self.logger.debug("AutoCAD visibility set to True")
                            except Exception as visibility_error:
                                warning_msg = f"Failed to set AutoCAD visibility: {visibility_error}"
                                self.logger.warning(warning_msg)
                                self.connection_warnings.append(warning_msg)
                        
                        break
                    
                except Exception as attempt_error:
                    last_error = attempt_error
                    retry_count = attempt + 1
                    
                    # Check for timeout
                    if time.time() - attempt_start > connection_config.timeout_seconds:
                        self.logger.warning(f"Connection attempt {attempt + 1} timed out")
                        last_error = AutoCADConnectionError(
                            f"Connection timeout after {connection_config.timeout_seconds} seconds"
                        )
                    
                    if attempt < connection_config.max_retries - 1:
                        self.logger.warning(f"Connection attempt {attempt + 1} failed: {attempt_error}")
                        self.logger.info(f"Retrying in {connection_config.retry_delay} seconds...")
                        time.sleep(connection_config.retry_delay)
                    else:
                        self.logger.error(f"All connection attempts failed: {attempt_error}")
            
            # Process results
            connection_time = time.time() - connection_start
            
            if connection_successful:
                self.connection_id = connection_id
                self.connection_start_time = connection_start
                self.error_count = 0
                
                # Get AutoCAD version
                autocad_version = None
                try:
                    autocad_version = self.connection_manager.get_autocad_version()
                except Exception as version_error:
                    warning_msg = f"Could not retrieve AutoCAD version: {version_error}"
                    self.logger.warning(warning_msg)
                    self.connection_warnings.append(warning_msg)
                
                self.logger.info(f"AutoCAD connection established successfully "
                               f"(ID: {connection_id}, time: {connection_time:.2f}s, version: {autocad_version})")
                
                return ConnectionResultDTO(
                    success=True,
                    connection_id=connection_id,
                    autocad_version=autocad_version,
                    retry_count=retry_count,
                    connection_time=connection_time
                )
            else:
                self.error_count += 1
                error_msg = f"Failed to establish AutoCAD connection after {connection_config.max_retries} attempts"
                if last_error:
                    error_msg += f": {str(last_error)}"
                
                self.logger.error(error_msg)
                
                return ConnectionResultDTO(
                    success=False,
                    connection_id=connection_id,
                    error_message=error_msg,
                    retry_count=retry_count,
                    connection_time=connection_time
                )
                
        except Exception as e:
            self.error_count += 1
            connection_time = time.time() - connection_start
            error_msg = f"Connection establishment failed with exception: {str(e)}"
            self.logger.error(error_msg)
            
            return ConnectionResultDTO(
                success=False,
                connection_id=connection_id,
                error_message=error_msg,
                connection_time=connection_time
            )
    
    def _establish_mock_connection(self, connection_id: str, connection_start: float) -> ConnectionResultDTO:
        """Establish mock connection for testing."""
        self.logger.info("Establishing mock AutoCAD connection")
        
        # Simulate connection time
        time.sleep(0.1)
        
        connection_time = time.time() - connection_start
        self.connection_id = connection_id
        self.connection_start_time = connection_start
        self.error_count = 0
        
        self.logger.info(f"Mock AutoCAD connection established (ID: {connection_id})")
        
        return ConnectionResultDTO(
            success=True,
            connection_id=connection_id,
            autocad_version="Mock AutoCAD 2025",
            retry_count=0,
            connection_time=connection_time
        )
    
    def disconnect_from_autocad(self) -> DisconnectionResultDTO:
        """
        Disconnect from AutoCAD and cleanup resources.
        
        Returns:
            DisconnectionResultDTO with disconnection results
        """
        if not self.connection_id:
            self.logger.warning("No active connection to disconnect")
            return DisconnectionResultDTO(
                success=False,
                connection_id="none",
                error_message="No active connection found"
            )
        
        connection_id = self.connection_id
        self.logger.info(f"Disconnecting from AutoCAD (ID: {connection_id})")
        
        if self.is_mock_mode:
            return self._disconnect_mock_connection(connection_id)
        
        # Real disconnection logic
        cleanup_performed = False
        error_message = None
        
        try:
            if self.connection_manager:
                self.connection_manager.disconnect()
                cleanup_performed = True
                self.logger.info("AutoCAD connection manager disconnected")
        except Exception as disconnect_error:
            error_message = f"Error during disconnection: {str(disconnect_error)}"
            self.logger.warning(error_message)
        
        # Reset component state
        self.connection_manager = None
        self.connection_id = None
        self.connection_start_time = None
        self.last_health_check = 0.0
        self.connection_warnings.clear()
        
        success = error_message is None
        self.logger.info(f"AutoCAD disconnection completed (success: {success})")
        
        return DisconnectionResultDTO(
            success=success,
            connection_id=connection_id,
            error_message=error_message,
            cleanup_performed=cleanup_performed
        )
    
    def _disconnect_mock_connection(self, connection_id: str) -> DisconnectionResultDTO:
        """Disconnect mock connection."""
        self.logger.info(f"Disconnecting mock AutoCAD connection (ID: {connection_id})")
        
        # Reset component state
        self.connection_id = None
        self.connection_start_time = None
        self.last_health_check = 0.0
        self.connection_warnings.clear()
        
        return DisconnectionResultDTO(
            success=True,
            connection_id=connection_id,
            cleanup_performed=True
        )
    
    def check_health_status(self) -> HealthStatusDTO:
        """
        Check the health status of the AutoCAD connection.
        
        Returns:
            HealthStatusDTO with current health information
        """
        check_time = time.time()
        self.last_health_check = check_time
        
        if not self.connection_id:
            return HealthStatusDTO(
                is_connected=False,
                is_responsive=False,
                last_check_time=check_time,
                error_count=self.error_count,
                warnings=["No active connection"]
            )
        
        if self.is_mock_mode:
            return self._check_mock_health_status(check_time)
        
        # Real health check
        is_connected = False
        is_responsive = False
        warnings = list(self.connection_warnings)  # Copy existing warnings
        
        try:
            if self.connection_manager:
                is_connected = self.connection_manager.is_connected()
                
                if is_connected:
                    # Test responsiveness
                    try:
                        app = self.connection_manager.get_application()
                        if app:
                            # Try to access a property to test responsiveness
                            _ = app.Name
                            is_responsive = True
                            self.logger.debug("AutoCAD health check passed")
                        else:
                            warnings.append("Application object not available")
                    except Exception as responsiveness_error:
                        warnings.append(f"AutoCAD not responsive: {responsiveness_error}")
                        self.logger.warning(f"AutoCAD responsiveness check failed: {responsiveness_error}")
                else:
                    warnings.append("AutoCAD connection lost")
                    self.logger.warning("AutoCAD connection check failed")
                    
        except Exception as health_error:
            self.error_count += 1
            warnings.append(f"Health check error: {str(health_error)}")
            self.logger.error(f"Health check failed with exception: {health_error}")
        
        # Calculate connection duration
        connection_duration = 0.0
        if self.connection_start_time:
            connection_duration = check_time - self.connection_start_time
        
        return HealthStatusDTO(
            is_connected=is_connected,
            is_responsive=is_responsive,
            last_check_time=check_time,
            error_count=self.error_count,
            warnings=warnings,
            connection_duration=connection_duration
        )
    
    def _check_mock_health_status(self, check_time: float) -> HealthStatusDTO:
        """Check mock health status."""
        connection_duration = 0.0
        if self.connection_start_time:
            connection_duration = check_time - self.connection_start_time
        
        return HealthStatusDTO(
            is_connected=True,
            is_responsive=True,
            last_check_time=check_time,
            error_count=self.error_count,
            warnings=["Mock mode active"],
            connection_duration=connection_duration
        )
    
    def get_autocad_objects(self) -> AutoCADObjectsDTO:
        """
        Get AutoCAD COM objects for direct use.
        
        Returns:
            AutoCADObjectsDTO with available objects
        """
        if not self.connection_id:
            self.logger.warning("No active connection for object retrieval")
            return AutoCADObjectsDTO()
        
        if self.is_mock_mode:
            return self._get_mock_autocad_objects()
        
        # Real object retrieval
        connection_time = 0.0
        if self.connection_start_time:
            connection_time = self.connection_start_time
        
        try:
            if self.connection_manager:
                application = self.connection_manager.get_application()
                document = self.connection_manager.get_document()
                model_space = self.connection_manager.get_model_space()
                
                self.logger.debug("AutoCAD objects retrieved successfully")
                
                return AutoCADObjectsDTO(
                    application=application,
                    document=document,
                    model_space=model_space,
                    connection_time=connection_time,
                    connection_id=self.connection_id
                )
            else:
                self.logger.warning("No connection manager available for object retrieval")
                return AutoCADObjectsDTO()
                
        except Exception as objects_error:
            self.error_count += 1
            self.logger.error(f"Failed to retrieve AutoCAD objects: {objects_error}")
            return AutoCADObjectsDTO()
    
    def _get_mock_autocad_objects(self) -> AutoCADObjectsDTO:
        """Get mock AutoCAD objects."""
        connection_time = 0.0
        if self.connection_start_time:
            connection_time = self.connection_start_time
        
        # Return mock objects (None values indicate mock mode)
        return AutoCADObjectsDTO(
            application=None,  # Mock applications return None
            document=None,
            model_space=None,
            connection_time=connection_time,
            connection_id=self.connection_id or "mock"
        )
    
    def reinitialize_connection(self) -> ConnectionResultDTO:
        """
        Reinitialize the AutoCAD connection with current settings.
        
        Returns:
            ConnectionResultDTO with reinitialization results
        """
        self.logger.info("Reinitializing AutoCAD connection")
        
        # Disconnect current connection
        disconnect_result = self.disconnect_from_autocad()
        if not disconnect_result.success:
            self.logger.warning(f"Disconnection during reinitialize had issues: {disconnect_result.error_message}")
        
        # Use default configuration for reinitialization
        default_config = ConnectionConfigDTO()
        
        # Establish new connection
        return self.establish_connection(default_config)
    
    def validate_connection_state(self) -> bool:
        """
        Validate the current connection state.
        
        Returns:
            bool: True if connection is valid and responsive
        """
        if not self.connection_id:
            self.logger.debug("Connection validation failed: no active connection")
            return False
        
        if self.is_mock_mode:
            self.logger.debug("Connection validation passed: mock mode active")
            return True
        
        # Real validation
        try:
            if self.connection_manager and self.connection_manager.is_connected():
                # Additional responsiveness test
                app = self.connection_manager.get_application()
                if app:
                    # Try to access a property
                    _ = app.Name
                    self.logger.debug("Connection validation passed")
                    return True
                else:
                    self.logger.debug("Connection validation failed: no application object")
                    return False
            else:
                self.logger.debug("Connection validation failed: not connected")
                return False
                
        except Exception as validation_error:
            self.logger.debug(f"Connection validation failed: {validation_error}")
            return False
    
    def get_connection_diagnostics(self) -> Dict[str, Any]:
        """
        Get comprehensive connection diagnostics.
        
        Returns:
            dict: Diagnostic information about the connection
        """
        diagnostics = {
            "component_name": "ConnectionManagementComponent",
            "connection_id": self.connection_id,
            "is_mock_mode": self.is_mock_mode,
            "error_count": self.error_count,
            "last_health_check": self.last_health_check,
            "connection_warnings": list(self.connection_warnings),
            "connection_start_time": self.connection_start_time
        }
        
        # Add connection duration if available
        if self.connection_start_time:
            diagnostics["connection_duration"] = time.time() - self.connection_start_time
        
        # Add real-mode specific diagnostics
        if not self.is_mock_mode and self.connection_manager:
            try:
                test_result = self.connection_manager.test_connection()
                diagnostics["autocad_test"] = test_result
            except Exception as test_error:
                diagnostics["autocad_test_error"] = str(test_error)
        
        return diagnostics