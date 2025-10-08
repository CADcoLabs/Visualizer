"""
Module components package - Component implementations for modular stair modules.

This package contains the specialized component implementations that handle
specific responsibilities within the modular architecture.
"""

# Tread Components
from .tread_calculation_component import TreadCalculationComponent, TreadGeometryData
from .tread_compliance_component import TreadComplianceComponent, ComplianceReportData  
from .tread_geometry_component import TreadGeometryComponent, TreadEntityData, GeometryCreationData
from .tread_management_component import TreadManagementComponent, TreadModificationData, TreadManagementState

# Horizontal Picket Components
from .horizontal_picket_calculation_component import HorizontalPicketCalculationComponent
from .horizontal_picket_compliance_component import HorizontalPicketComplianceComponent
from .horizontal_picket_geometry_component import HorizontalPicketGeometryComponent
from .horizontal_picket_management_component import HorizontalPicketManagementComponent

# 2D Geometry Components
from .geometry_2d_calculation_component import GeometryCalculationComponent, GeometryCalculationData
from .geometry_2d_compliance_component import GeometryComplianceComponent, ComplianceCheckResult
from .geometry_2d_geometry_component import GeometryGeometryComponent, GeometryEntityData, GeometryCreationData
from .geometry_2d_management_component import GeometryManagementComponent, GeometryOperationResult

# Export all components
__all__ = [
    # Tread Components
    'TreadCalculationComponent', 'TreadGeometryData',
    'TreadComplianceComponent', 'ComplianceReportData',
    'TreadGeometryComponent', 'TreadEntityData', 'GeometryCreationData',
    'TreadManagementComponent', 'TreadModificationData', 'TreadManagementState',
    
    # Horizontal Picket Components
    'HorizontalPicketCalculationComponent',
    'HorizontalPicketComplianceComponent', 
    'HorizontalPicketGeometryComponent',
    'HorizontalPicketManagementComponent',
    
    # 2D Geometry Components
    'GeometryCalculationComponent', 'GeometryCalculationData',
    'GeometryComplianceComponent', 'ComplianceCheckResult',
    'GeometryGeometryComponent', 'GeometryEntityData', 'GeometryCreationData',
    'GeometryManagementComponent', 'GeometryOperationResult',
]