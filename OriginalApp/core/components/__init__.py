"""
AutoCAD Interface Components Package.

This package contains the decomposed components of the AutoCAD interface system
following the Coordinated Component Pattern with zero cross-dependencies.

Components:
- ConnectionManagementComponent: AutoCAD connection lifecycle management
- GeometryCreationComponent: Basic geometric entity creation
- EntityOperationsComponent: Complex entity operations and manipulations
- MockInterfaceComponent: Complete mock simulation for testing
- LayerManagementComponent: Layer operations and management

Author: System
Date: 2025-09-03
"""

from .connection_management_component import (
    ConnectionManagementComponent,
    ConnectionConfigDTO,
    ConnectionResultDTO,
    DisconnectionResultDTO,
    HealthStatusDTO,
    AutoCADObjectsDTO
)

# Geometry creation consolidated into geometry_and_entity_component (removed import)

# Entity operations consolidated into geometry_and_entity_component (removed import)

from .mock_interface_component import (
    MockInterfaceComponent,
    MockConnectionDTO,
    MockEntityDTO,
    MockResultDTO,
    MockEntitiesDTO,
    TestDataConfigDTO,
    TestDataDTO,
    MockStatisticsDTO
)

from .layer_management_component import (
    LayerManagementComponent,
    LayerCreationDTO,
    LayerActivationDTO,
    LayerSelectionDTO,
    LayerPropertiesDTO,
    CommandDTO,
    LayerResultDTO,
    SelectionResultDTO,
    LayerInfoDTO
)

__all__ = [
    # Components
    'ConnectionManagementComponent',
    'GeometryCreationComponent',
    'EntityOperationsComponent',
    'MockInterfaceComponent',
    'LayerManagementComponent',
    
    # Connection Management DTOs
    'ConnectionConfigDTO',
    'ConnectionResultDTO',
    'DisconnectionResultDTO',
    'HealthStatusDTO',
    'AutoCADObjectsDTO',
    
    # Geometry Creation DTOs (consolidated into geometry_and_entity)
    
    # Entity Operations DTOs (consolidated into geometry_and_entity)
    
    # Mock Interface DTOs
    'MockConnectionDTO',
    'MockEntityDTO',
    'MockResultDTO',
    'MockEntitiesDTO',
    'TestDataConfigDTO',
    'TestDataDTO',
    'MockStatisticsDTO',
    
    # Layer Management DTOs
    'LayerCreationDTO',
    'LayerActivationDTO',
    'LayerSelectionDTO',
    'LayerPropertiesDTO',
    'CommandDTO',
    'LayerResultDTO',
    'SelectionResultDTO',
    'LayerInfoDTO'
]