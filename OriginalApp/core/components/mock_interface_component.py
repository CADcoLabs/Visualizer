"""
Refactored Mock Interface Component for Spiral Stair Creator System.

Key refactoring improvements:
- Logical method grouping with alphabetical sorting for navigation
- Improved readability with proper line breaking and formatting
- PEP 8 compliant indentation and spacing
- Preserved essential functionality without additions or removals
- Maintained full compatibility with original implementation
"""
"""
Mock Interface Component for Spiral Stair Creator System.

This component provides complete mock simulation for all AutoCAD operations with comprehensive
testing support, error injection, and development mode capabilities following the 
Coordinated Component Pattern.

Author: System  
Date: 2025-09-03
"""

import os
import time
import uuid
import random
from dataclasses import dataclass, field
from typing import Optional, Any, List, Tuple, Dict, Union
from datetime import datetime

# Core imports - existing system components only
from ..logging_config import get_logger
from ..exceptions import (
    AutoCADConnectionError, GeometryError, GenerationError, 
    SpiralStairException, ValidationError
)


@dataclass
class MockConnectionDTO:
    """Configuration for mock connection operations."""
    simulate_delay: bool = True
    connection_delay: float = 0.1
    failure_probability: float = 0.0
    auto_increment_version: bool = True


@dataclass
class MockEntityDTO:
    """Parameters for mock entity creation operations."""
    entity_type: str = field()
    parameters: Dict[str, Any] = field()
    should_fail: bool = False
    failure_reason: Optional[str] = None
    layer_name: Optional[str] = None
    color: Optional[int] = None


@dataclass
class MockResultDTO:
    """Result of mock operations."""
    success: bool = field()
    mock_entity_id: int = field()
    operation_time: float = field()
    mock_data: Dict[str, Any] = field()
    error_message: Optional[str] = None


@dataclass
class MockEntitiesDTO:
    """Collection of mock entities with metadata."""
    entities: List[Dict[str, Any]] = field()
    entity_count: int = field()
    last_operation: Optional[str] = None
    creation_time: float = 0.0


@dataclass
class TestDataConfigDTO:
    """Configuration for test data generation."""
    entity_types: List[str] = field()
    count_per_type: int = 5
    include_invalid: bool = False
    coordinate_range: Tuple[float, float] = (-100.0, 100.0)


@dataclass
class TestDataDTO:
    """Generated test data with validation results."""
    test_entities: List[Dict[str, Any]] = field()
    valid_count: int = field()
    invalid_count: int = field()
    generation_time: float = field()


@dataclass
class MockStatisticsDTO:
    """Statistics for mock operations."""
    total_operations: int = 0
    successful_operations: int = 0
    failed_operations: int = 0
    entity_counts: Dict[str, int] = field(default_factory=dict)
    average_operation_time: float = 0.0
    uptime_seconds: float = 0.0


class MockInterfaceComponent:
    """
    Mock Interface Component providing complete AutoCAD simulation.
    
    This component follows the Coordinated Component Pattern with complete independence
    and zero cross-dependencies. It provides comprehensive mock functionality for:
    - Entity creation and tracking
    - Connection simulation  
    - Error injection and testing
    - Development mode support
    - Statistics and diagnostics
    """

    def __init__(self):
        """Initialize MockInterfaceComponent with default configuration."""
        self.logger = get_logger(__name__)
        self.component_id = str(uuid.uuid4())
        self.start_time = time.time()
        
        # Mock state tracking
        self.is_connected = False
        self.mock_entities: Dict[int, Dict[str, Any]] = {}
        self.next_entity_id = 1000
        self.mock_version = "2025.0.1"
        self.operation_count = 0
        
        # Failure injection configuration
        self.failure_injections: Dict[str, float] = {}
        self.global_failure_rate = 0.0
        
        # Statistics tracking
        self.statistics = MockStatisticsDTO()
        
        # Supported entity types with parameter validation
        self.supported_entity_types = {
            'line': ['start_point', 'end_point'],
            'circle': ['center', 'radius'],
            'arc': ['center', 'radius', 'start_angle', 'end_angle'],
            'polyline': ['points'],
            'text': ['insertion_point', 'text_string', 'height'],
            'dimension': ['start_point', 'end_point', 'dimension_line_point'],
            'helix': ['center', 'base_radius', 'top_radius', 'height', 'turns'],
            'spline': ['points'],
            'region': ['source_objects'],
            'solid': ['profile_entity', 'height'],
            'layer': ['layer_name', 'color'],
            'layer_activation': ['layer_name'],
            'command': ['command']
        }
        
        self.logger.info(f"MockInterfaceComponent initialized - ID: {self.component_id}")

    def generate_test_data(self, test_config: TestDataConfigDTO) -> TestDataDTO:
        """
        Generate test data for comprehensive testing scenarios.
        
        Args:
            test_config: Configuration for test data generation
            
        Returns:
            TestDataDTO with generated test entities and statistics
        """
        start_time = time.time()
        test_entities = []
        valid_count = 0
        invalid_count = 0
        
        try:
            self.logger.info(f"Generating test data for {len(test_config.entity_types)} entity types")
            
            for entity_type in test_config.entity_types:
                if entity_type not in self.supported_entity_types:
                    self.logger.warning(f"Skipping unsupported entity type: {entity_type}")
                    continue
                
                # Generate valid entities
                for _ in range(test_config.count_per_type):
                    test_entity = self._generate_test_entity(
                        entity_type, 
                        test_config.coordinate_range, 
                        valid=True
                    )
                    test_entities.append(test_entity)
                    valid_count += 1
                
                # Generate invalid entities if requested
                if test_config.include_invalid:
                    invalid_count_per_type = test_config.count_per_type // 2
                    for _ in range(invalid_count_per_type):
                        test_entity = self._generate_test_entity(
                            entity_type, 
                            test_config.coordinate_range, 
                            valid=False
                        )
                        test_entities.append(test_entity)
                        invalid_count += 1
            
            generation_time = time.time() - start_time
            
            self.logger.info(
                f"Generated {len(test_entities)} test entities "
                f"({valid_count} valid, {invalid_count} invalid) in {generation_time:.3f}s"
            )
            
            return TestDataDTO(
                test_entities=test_entities,
                valid_count=valid_count,
                invalid_count=invalid_count,
                generation_time=generation_time
            )
            
        except Exception as e:
            self.logger.error(f"Error generating test data: {str(e)}")
            return TestDataDTO(
                test_entities=[],
                valid_count=0,
                invalid_count=0,
                generation_time=time.time() - start_time
            )

    def get_mock_entities(self) -> MockEntitiesDTO:
        """
        Retrieve all mock entities with comprehensive metadata.
        
        Returns:
            MockEntitiesDTO containing all entities and statistics
        """
        try:
            entities_list = []
            
            for entity_id, entity_data in self.mock_entities.items():
                # Create entity summary for return
                entity_summary = {
                    'entity_id': entity_id,
                    'entity_type': entity_data['entity_type'],
                    'layer_name': entity_data['layer_name'],
                    'color': entity_data['color'],
                    'creation_time': entity_data['creation_time'],
                    'is_valid': entity_data['is_valid'],
                    'parameter_count': len(entity_data['parameters'])
                }
                entities_list.append(entity_summary)
            
            return MockEntitiesDTO(
                entities=entities_list,
                entity_count=len(self.mock_entities),
                last_operation=f'get_entities_operation_{self.operation_count}',
                creation_time=0.0  # Instantaneous for query operations
            )
            
        except Exception as e:
            self.logger.error(f"Error retrieving mock entities: {str(e)}")
            return MockEntitiesDTO(
                entities=[],
                entity_count=0,
                last_operation=f'failed_get_entities_{self.operation_count}',
                creation_time=0.0
            )

    def get_mock_statistics(self) -> Dict[str, Any]:
        """
        Retrieve comprehensive mock operation statistics.
        
        Returns:
            Dictionary containing detailed statistics
        """
        try:
            current_time = time.time()
            uptime = current_time - self.start_time
            
            # Calculate average operation time
            total_operations = (
                self.statistics.successful_operations + self.statistics.failed_operations
            )
            avg_time = 0.0
            if total_operations > 0:
                # This is a simplified average - in reality would track actual times
                avg_time = 0.05  # Mock average of 50ms per operation
            
            # Update statistics
            self.statistics.total_operations = total_operations
            self.statistics.uptime_seconds = uptime
            self.statistics.average_operation_time = avg_time
            
            statistics_dict = {
                'component_id': self.component_id,
                'uptime_seconds': uptime,
                'uptime_formatted': f"{int(uptime // 60)}m {int(uptime % 60)}s",
                'is_connected': self.is_connected,
                'mock_version': self.mock_version,
                'total_operations': total_operations,
                'successful_operations': self.statistics.successful_operations,
                'failed_operations': self.statistics.failed_operations,
                'success_rate': self.statistics.successful_operations / max(total_operations, 1),
                'entity_counts': dict(self.statistics.entity_counts),
                'total_entities': len(self.mock_entities),
                'average_operation_time': avg_time,
                'failure_injections_active': (
                    len(self.failure_injections) > 0 or self.global_failure_rate > 0
                ),
                'global_failure_rate': self.global_failure_rate,
                'specific_failure_injections': dict(self.failure_injections)
            }
            
            return statistics_dict
            
        except Exception as e:
            self.logger.error(f"Error getting statistics: {str(e)}")
            return {
                'error': f"Failed to retrieve statistics: {str(e)}",
                'component_id': self.component_id,
                'uptime_seconds': 0.0
            }

    def inject_failure(self, failure_type: str, probability: float) -> None:
        """
        Configure failure injection for testing error handling.
        
        Args:
            failure_type: Type of operation to inject failures for
            probability: Failure probability (0.0 to 1.0)
        """
        try:
            if not 0.0 <= probability <= 1.0:
                raise ValueError("Failure probability must be between 0.0 and 1.0")
            
            if failure_type == 'global':
                self.global_failure_rate = probability
                self.logger.info(f"Global failure rate set to {probability}")
            else:
                self.failure_injections[failure_type] = probability
                self.logger.info(f"Failure injection configured - {failure_type}: {probability}")
            
        except Exception as e:
            self.logger.error(f"Error configuring failure injection: {str(e)}")
            raise SpiralStairException(f"Failed to configure failure injection: {str(e)}")

    def reset_mock_state(self) -> None:
        """Reset all mock state to initial conditions."""
        try:
            self.logger.info("Resetting mock state")
            
            # Clear all entities
            self.mock_entities.clear()
            
            # Reset connection state
            self.is_connected = False
            
            # Reset counters
            self.next_entity_id = 1000
            self.operation_count = 0
            
            # Reset statistics
            self.statistics = MockStatisticsDTO()
            
            # Clear failure injections
            self.failure_injections.clear()
            self.global_failure_rate = 0.0
            
            # Update start time
            self.start_time = time.time()
            
            self.logger.info("Mock state reset complete")
            
        except Exception as e:
            self.logger.error(f"Error resetting mock state: {str(e)}")
            raise SpiralStairException(f"Failed to reset mock state: {str(e)}")

    def simulate_connection(self, connection_params: MockConnectionDTO) -> MockResultDTO:
        """
        Simulate AutoCAD connection with configurable delay and failure probability.
        
        Args:
            connection_params: Connection configuration parameters
            
        Returns:
            MockResultDTO with connection results
        """
        start_time = time.time()
        operation_id = self._increment_operation_count()
        
        try:
            self.logger.debug(f"Simulating connection - Operation {operation_id}")
            
            # Simulate connection delay if enabled
            if connection_params.simulate_delay:
                time.sleep(connection_params.connection_delay)
            
            # Check for failure injection
            if self._should_inject_failure('connection', connection_params.failure_probability):
                error_msg = "Simulated connection failure for testing"
                self.statistics.failed_operations += 1
                self.logger.warning(f"Injected connection failure - Operation {operation_id}")
                
                return MockResultDTO(
                    success=False,
                    mock_entity_id=0,
                    operation_time=time.time() - start_time,
                    mock_data={},
                    error_message=error_msg
                )
            
            # Successful connection simulation
            self.is_connected = True
            if connection_params.auto_increment_version:
                # Simulate version increment for multiple connections
                version_parts = self.mock_version.split('.')
                version_parts[-1] = str(int(version_parts[-1]) + 1)
                self.mock_version = '.'.join(version_parts)
            
            operation_time = time.time() - start_time
            mock_data = {
                'connection_id': str(uuid.uuid4()),
                'autocad_version': self.mock_version,
                'connection_time': datetime.now().isoformat(),
                'mock_mode': True
            }
            
            self.statistics.successful_operations += 1
            self.logger.info(f"Mock connection established - Version: {self.mock_version}")
            
            return MockResultDTO(
                success=True,
                mock_entity_id=0,
                operation_time=operation_time,
                mock_data=mock_data,
                error_message=None
            )
            
        except Exception as e:
            self.statistics.failed_operations += 1
            error_msg = f"Unexpected error in connection simulation: {str(e)}"
            self.logger.error(error_msg)
            
            return MockResultDTO(
                success=False,
                mock_entity_id=0,
                operation_time=time.time() - start_time,
                mock_data={},
                error_message=error_msg
            )

    def simulate_entity_creation(self, entity_params: MockEntityDTO) -> MockResultDTO:
        """
        Simulate AutoCAD entity creation with comprehensive validation and tracking.
        
        Args:
            entity_params: Entity creation parameters
            
        Returns:
            MockResultDTO with creation results
        """
        start_time = time.time()
        operation_id = self._increment_operation_count()
        
        try:
            self.logger.debug(f"Simulating {entity_params.entity_type} creation - Operation {operation_id}")
            
            # Validate connection
            if not self.is_connected:
                error_msg = "Mock AutoCAD not connected"
                self.statistics.failed_operations += 1
                return MockResultDTO(
                    success=False,
                    mock_entity_id=0,
                    operation_time=time.time() - start_time,
                    mock_data={},
                    error_message=error_msg
                )
            
            # Check for explicit failure request
            if entity_params.should_fail:
                error_msg = entity_params.failure_reason or f"Requested failure for {entity_params.entity_type}"
                self.statistics.failed_operations += 1
                self.logger.warning(f"Explicit failure requested - Operation {operation_id}")
                
                return MockResultDTO(
                    success=False,
                    mock_entity_id=0,
                    operation_time=time.time() - start_time,
                    mock_data={},
                    error_message=error_msg
                )
            
            # Validate entity type and parameters
            validation_result = self._validate_entity_parameters(
                entity_params.entity_type, 
                entity_params.parameters
            )
            
            if not validation_result['valid']:
                error_msg = f"Parameter validation failed: {validation_result['error']}"
                self.statistics.failed_operations += 1
                return MockResultDTO(
                    success=False,
                    mock_entity_id=0,
                    operation_time=time.time() - start_time,
                    mock_data={},
                    error_message=error_msg
                )
            
            # Check for failure injection
            if self._should_inject_failure('entity_creation', self.global_failure_rate):
                error_msg = f"Injected failure for {entity_params.entity_type} creation"
                self.statistics.failed_operations += 1
                self.logger.warning(f"Injected entity creation failure - Operation {operation_id}")
                
                return MockResultDTO(
                    success=False,
                    mock_entity_id=0,
                    operation_time=time.time() - start_time,
                    mock_data={},
                    error_message=error_msg
                )
            
            # Create mock entity
            entity_id = self._generate_entity_id()
            creation_time = datetime.now().isoformat()
            
            # Entity-specific mock data enhancements
            additional_props = {}
            entity_type = entity_params.entity_type
            if entity_type == 'polyline':
                points = entity_params.parameters.get('points', [])
                zs = [p[2] if len(p) > 2 else 0.0 for p in points]
                if len(set(zs)) == 1:  # Constant Z, simulate lightweight
                    additional_props['polyline_type'] = 'lightweight'
                    additional_props['elevation'] = zs[0] if zs else 0.0
                    # Check closed
                    if len(points) >= 2 and points[0][:2] == points[-1][:2]:
                        additional_props['closed'] = True
                    # Simulate VARIANT flatten
                    additional_props['flattened_points'] = self._flatten_points_2d(points)
                else:  # Varying Z, simulate legacy 3D
                    additional_props['polyline_type'] = 'legacy_3d'
                    # Simulate VARIANT flatten
                    additional_props['flattened_points'] = self._flatten_points_3d(points)
            
            elif entity_type == 'helix':
                base_radius = entity_params.parameters.get('base_radius', 0.0)
                top_radius = entity_params.parameters.get('top_radius', 0.0)
                if abs(top_radius - base_radius) > 1e-6:
                    self.logger.warning(
                        f"Mock helix: Top radius {top_radius} differs from base {base_radius}; "
                        f"using {base_radius} for simulation"
                    )
                additional_props['major_radius'] = base_radius
                additional_props['minor_radius'] = base_radius  # Circular helix simulation
                # Simulate VARIANT for center
                additional_props['center_variant'] = 'simulated_variant_array'
            
            mock_entity = {
                'entity_id': entity_id,
                'entity_type': entity_type,
                'parameters': entity_params.parameters.copy(),
                'layer_name': entity_params.layer_name or 'Layer0',
                'color': entity_params.color or 256,  # ByLayer
                'creation_time': creation_time,
                'operation_id': operation_id,
                'is_valid': True,
                **additional_props
            }
            
            # Store entity in mock database
            self.mock_entities[entity_id] = mock_entity
            
            # Update statistics
            self.statistics.successful_operations += 1
            self.statistics.entity_counts[entity_type] = (
                self.statistics.entity_counts.get(entity_type, 0) + 1
            )
            
            operation_time = time.time() - start_time
            mock_data = {
                'entity_handle': f'mock_handle_{entity_id}',
                'layer_name': mock_entity['layer_name'],
                'color': mock_entity['color'],
                'creation_time': creation_time,
                'bounding_box': self._calculate_mock_bounding_box(
                    entity_type, entity_params.parameters
                ),
                **additional_props  # Include simulation-specific data
            }
            
            self.logger.info(f"Mock {entity_type} created - ID: {entity_id}")
            
            return MockResultDTO(
                success=True,
                mock_entity_id=entity_id,
                operation_time=operation_time,
                mock_data=mock_data,
                error_message=None
            )
            
        except Exception as e:
            self.statistics.failed_operations += 1
            error_msg = f"Unexpected error in entity creation: {str(e)}"
            self.logger.error(error_msg)
            
            return MockResultDTO(
                success=False,
                mock_entity_id=0,
                operation_time=time.time() - start_time,
                mock_data={},
                error_message=error_msg
            )

    def validate_mock_operation(self, operation_params: Dict[str, Any]) -> bool:
        """
        Validate mock operation parameters and state.
        
        Args:
            operation_params: Parameters to validate
            
        Returns:
            True if operation is valid, False otherwise
        """
        try:
            # Check basic operation requirements
            if not isinstance(operation_params, dict):
                self.logger.warning("Operation parameters must be a dictionary")
                return False
            
            # Validate operation type
            operation_type = operation_params.get('operation_type')
            if not operation_type:
                self.logger.warning("Operation type is required")
                return False
            
            valid_operations = [
                'connect', 'disconnect', 'create_entity', 'modify_entity',
                'delete_entity', 'query_entities', 'get_statistics'
            ]
            
            if operation_type not in valid_operations:
                self.logger.warning(f"Invalid operation type: {operation_type}")
                return False
            
            # Validate connection state for operations that require it
            connection_required_ops = [
                'create_entity', 'modify_entity', 'delete_entity', 'query_entities'
            ]
            if operation_type in connection_required_ops and not self.is_connected:
                self.logger.warning(f"Operation '{operation_type}' requires active connection")
                return False
            
            # Validate entity-specific parameters
            if operation_type == 'create_entity':
                entity_type = operation_params.get('entity_type')
                if not entity_type or entity_type not in self.supported_entity_types:
                    self.logger.warning(f"Invalid or missing entity type: {entity_type}")
                    return False
                
                parameters = operation_params.get('parameters', {})
                validation_result = self._validate_entity_parameters(entity_type, parameters)
                if not validation_result['valid']:
                    self.logger.warning(f"Parameter validation failed: {validation_result['error']}")
                    return False
            
            self.logger.debug(f"Operation validation passed for: {operation_type}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating operation: {str(e)}")
            return False

    def _calculate_mock_bounding_box(self, entity_type: str, parameters: Dict[str, Any]) -> List[float]:
        """Calculate mock bounding box for entity (simplified)."""
        try:
            if entity_type == 'circle':
                center = parameters.get('center', (0, 0, 0))
                radius = parameters.get('radius', 1.0)
                return [
                    center[0] - radius, center[1] - radius, center[2],
                    center[0] + radius, center[1] + radius, center[2]
                ]
            elif entity_type == 'line':
                start = parameters.get('start_point', (0, 0, 0))
                end = parameters.get('end_point', (1, 1, 1))
                return [
                    min(start[0], end[0]), min(start[1], end[1]), min(start[2], end[2]),
                    max(start[0], end[0]), max(start[1], end[1]), max(start[2], end[2])
                ]
            elif entity_type == 'polyline':
                points = parameters.get('points', [])
                if points:
                    xs = [p[0] for p in points]
                    ys = [p[1] for p in points]
                    zs = [p[2] if len(p) > 2 else 0.0 for p in points]
                    return [
                        min(xs), min(ys), min(zs),
                        max(xs), max(ys), max(zs)
                    ]
                else:
                    return [-1.0, -1.0, -1.0, 1.0, 1.0, 1.0]
            elif entity_type == 'helix':
                center = parameters.get('center', (0, 0, 0))
                base_radius = parameters.get('base_radius', 1.0)
                height = parameters.get('height', 1.0)
                return [
                    center[0] - base_radius, center[1] - base_radius, center[2],
                    center[0] + base_radius, center[1] + base_radius, center[2] + height
                ]
            else:
                # Default bounding box
                return [-1.0, -1.0, -1.0, 1.0, 1.0, 1.0]
        except:
            return [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

    def _flatten_points_2d(self, points: list) -> list:
        """Flatten points to 2D array for lightweight polyline simulation."""
        flattened = []
        for point in points:
            if len(point) >= 2:
                flattened.extend([float(point[0]), float(point[1])])
        return flattened

    def _flatten_points_3d(self, points: list) -> list:
        """Flatten points to 3D array for legacy polyline simulation."""
        flattened = []
        for point in points:
            x, y = float(point[0]), float(point[1])
            z = float(point[2]) if len(point) > 2 else 0.0
            flattened.extend([x, y, z])
        return flattened

    def _generate_entity_id(self) -> int:
        """Generate unique entity ID."""
        entity_id = self.next_entity_id
        self.next_entity_id += 1
        return entity_id

    def _generate_test_entity(self, entity_type: str, coord_range: Tuple[float, float], valid: bool = True) -> Dict[str, Any]:
        """Generate test entity with random parameters."""
        min_coord, max_coord = coord_range
        
        def random_coord():
            return random.uniform(min_coord, max_coord)
        
        def random_point():
            return (random_coord(), random_coord(), random_coord())
        
        try:
            base_entity = {
                'entity_type': entity_type,
                'test_id': str(uuid.uuid4()),
                'is_valid_test': valid
            }
            
            if entity_type == 'circle':
                parameters = {
                    'center': random_point(),
                    'radius': random.uniform(1.0, 50.0) if valid else -1.0  # Invalid radius for invalid test
                }
            elif entity_type == 'line':
                start = random_point()
                end = random_point() if valid else start  # Same point for invalid line
                parameters = {
                    'start_point': start,
                    'end_point': end
                }
            elif entity_type == 'arc':
                parameters = {
                    'center': random_point(),
                    'radius': random.uniform(1.0, 50.0) if valid else 0.0,  # Zero radius invalid
                    'start_angle': random.uniform(0, 360),
                    'end_angle': random.uniform(0, 360)
                }
            elif entity_type == 'polyline':
                point_count = random.randint(3, 10) if valid else 1  # Too few points for invalid
                parameters = {
                    'points': [random_point() for _ in range(point_count)]
                }
            else:
                # Default parameters for other entity types
                parameters = {
                    'center': random_point(),
                    'size': random.uniform(1.0, 10.0) if valid else 0.0
                }
            
            base_entity['parameters'] = parameters
            return base_entity
            
        except Exception as e:
            self.logger.error(f"Error generating test entity: {str(e)}")
            return {
                'entity_type': entity_type,
                'test_id': str(uuid.uuid4()),
                'is_valid_test': False,
                'parameters': {},
                'generation_error': str(e)
            }

    def _increment_operation_count(self) -> int:
        """Increment and return operation counter."""
        self.operation_count += 1
        return self.operation_count

    def _is_valid_3d_point(self, point) -> bool:
        """Validate if point is a valid 3D coordinate."""
        return self._is_valid_point(point, min_len=3)

    def _is_valid_point(self, point, min_len: int = 2) -> bool:
        """Validate if point is a valid 2D or 3D coordinate."""
        try:
            if not isinstance(point, (list, tuple)) or len(point) < min_len:
                return False
            return all(isinstance(coord, (int, float)) for coord in point[:3])  # Up to 3 coords
        except:
            return False

    def _should_inject_failure(self, operation_type: str, base_probability: float = 0.0) -> bool:
        """Determine if failure should be injected for operation."""
        # Check specific operation failure injection
        specific_probability = self.failure_injections.get(operation_type, 0.0)
        
        # Use the maximum of base probability, specific probability, or global rate
        failure_probability = max(base_probability, specific_probability, self.global_failure_rate)
        
        return random.random() < failure_probability

    def _validate_entity_parameters(self, entity_type: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate entity parameters based on entity type requirements.
        
        Args:
            entity_type: Type of entity to validate
            parameters: Parameters to validate
            
        Returns:
            Dictionary with validation results
        """
        try:
            if entity_type not in self.supported_entity_types:
                return {
                    'valid': False,
                    'error': f'Unsupported entity type: {entity_type}'
                }
            
            required_params = self.supported_entity_types[entity_type]
            
            # Check for required parameters
            for param in required_params:
                if param not in parameters:
                    return {
                        'valid': False,
                        'error': f'Missing required parameter: {param}'
                    }
            
            # Entity-specific validation
            if entity_type == 'circle':
                radius = parameters.get('radius')
                if not isinstance(radius, (int, float)) or radius <= 0:
                    return {'valid': False, 'error': 'Circle radius must be positive number'}
            
            elif entity_type == 'line':
                start = parameters.get('start_point')
                end = parameters.get('end_point')
                if not self._is_valid_3d_point(start) or not self._is_valid_3d_point(end):
                    return {'valid': False, 'error': 'Line points must be valid 3D coordinates'}
            
            elif entity_type == 'arc':
                radius = parameters.get('radius')
                start_angle = parameters.get('start_angle')
                end_angle = parameters.get('end_angle')
                
                if not isinstance(radius, (int, float)) or radius <= 0:
                    return {'valid': False, 'error': 'Arc radius must be positive number'}
                if not isinstance(start_angle, (int, float)) or not isinstance(end_angle, (int, float)):
                    return {'valid': False, 'error': 'Arc angles must be numbers'}
            
            elif entity_type == 'polyline':
                points = parameters.get('points', [])
                if not isinstance(points, list) or len(points) < 2:
                    return {'valid': False, 'error': 'Polyline requires at least 2 points'}
                
                # Simulate VARIANT flattening check
                all_valid_points = all(self._is_valid_point(point) for point in points)
                if not all_valid_points:
                    return {'valid': False, 'error': 'All polyline points must be valid 2D or 3D coordinates'}
                
                # Check coordinate ranges (mock AutoCAD limits)
                for point in points:
                    if not all(-1e9 <= coord <= 1e9 for coord in point if isinstance(coord, (int, float))):
                        return {'valid': False, 'error': 'Polyline coordinates out of valid range'}
                
                # Simulate lightweight vs 3D choice validation
                zs = [p[2] if len(p) > 2 else 0.0 for p in points]
                if len(set(zs)) > 1:  # Varying Z, must use 3D (multiple of 3 after flatten)
                    flattened = self._flatten_points_3d(points)
                    if len(flattened) % 3 != 0:
                        return {'valid': False, 'error': '3D polyline coordinates must form complete triplets'}
                else:  # Constant Z, can use 2D lightweight (even after flatten)
                    flattened_2d = self._flatten_points_2d(points)
                    if len(flattened_2d) % 2 != 0:
                        return {'valid': False, 'error': '2D polyline coordinates must form complete pairs'}
            
            elif entity_type == 'helix':
                center = parameters.get('center')
                base_radius = parameters.get('base_radius', 0.0)
                top_radius = parameters.get('top_radius', 0.0)
                height = parameters.get('height', 0.0)
                turns = parameters.get('turns', 0.0)
                
                if center is None or not self._is_valid_3d_point(center):
                    return {'valid': False, 'error': 'Helix center must be valid 3D point'}
                
                if not isinstance(base_radius, (int, float)) or base_radius <= 0:
                    return {'valid': False, 'error': 'Helix base radius must be positive'}
                
                if not isinstance(top_radius, (int, float)) or top_radius <= 0:
                    return {'valid': False, 'error': 'Helix top radius must be positive'}
                
                if not isinstance(height, (int, float)) or height <= 0:
                    return {'valid': False, 'error': 'Helix height must be positive'}
                
                if not isinstance(turns, (int, float)) or turns <= 0:
                    return {'valid': False, 'error': 'Helix turns must be positive'}
                
                # Check coordinate ranges
                if not isinstance(center, (list, tuple)) or not all(-1e9 <= coord <= 1e9 for coord in center[:3]):
                    return {'valid': False, 'error': 'Helix center coordinates out of valid range'}
                
                if not (0 < base_radius <= 1e6) or not (0 < top_radius <= 1e6):
                    return {'valid': False, 'error': 'Helix radii out of valid range (0 < r <= 1e6)'}
                
                if not (0 < height <= 1e6):
                    return {'valid': False, 'error': 'Helix height out of valid range (0 < h <= 1e6)'}
            
            elif entity_type == 'layer':
                layer_name = parameters.get('layer_name')
                color = parameters.get('color', 7)
                
                if not layer_name or not isinstance(layer_name, str):
                    return {'valid': False, 'error': 'Layer name must be a non-empty string'}
                
                if not isinstance(color, int) or not (0 <= color <= 255):
                    return {'valid': False, 'error': 'Layer color must be integer between 0 and 255'}
            
            elif entity_type == 'layer_activation':
                layer_name = parameters.get('layer_name')
                
                if not layer_name or not isinstance(layer_name, str):
                    return {'valid': False, 'error': 'Layer name must be a non-empty string'}
            
            elif entity_type == 'command':
                command = parameters.get('command')
                
                if not command or not isinstance(command, str):
                    return {'valid': False, 'error': 'Command must be a non-empty string'}
            
            return {'valid': True, 'error': None}
            
        except Exception as e:
            return {
                'valid': False,
                'error': f'Parameter validation error: {str(e)}'
            }