"""
2D Geometry Management Component - Coordinates 2D geometry creation and management.
Extracted from 2D Geometry Module to maintain absolute modular independence.
"""

import math
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface
from .geometry_2d_calculation_component import GeometryCalculationComponent, GeometryCalculationData
from .geometry_2d_compliance_component import GeometryComplianceComponent, ComplianceCheckResult
from .geometry_2d_geometry_component import GeometryGeometryComponent, GeometryEntityData, GeometryCreationData


@dataclass
class GeometryOperationResult:
    """Result of a geometry operation."""
    success: bool
    entities_created: List[GeometryEntityData]
    calculations_performed: List[GeometryCalculationData]
    compliance_checks: List[ComplianceCheckResult]
    error_message: Optional[str] = None


class GeometryManagementComponent(BaseStairComponent):
    """
    Manages coordination of 2D geometry operations.
    
    Responsibilities:
    - Coordinate between calculation, compliance, and geometry components
    - Manage lifecycle of 2D geometry operations
    - Handle error recovery and cleanup
    - Provide unified interface for 2D geometry operations
    
    Zero Dependencies: Operates completely independently with no cross-component calls outside this module.
    """

    def __init__(self):
        """Initialize 2D geometry management component."""
        super().__init__("2DGeometryManagement")
        
        # Initialize sub-components
        self.calculation_component = GeometryCalculationComponent()
        self.compliance_component = GeometryComplianceComponent()
        self.geometry_component = GeometryGeometryComponent()
        
        self.operation_results = []

    def get_required_parameters(self) -> List[str]:
        """
        Get list of required configuration parameters.

        Returns:
            List of required parameter keys
        """
        return [
            "operations",
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """
        Validate parameters for geometry management.

        Args:
            config: Configuration dictionary

        Returns:
            bool: True if parameters are valid

        Raises:
            ValueError: If parameters are invalid
        """
        # SECURITY: Validate configuration security before processing
        self._validate_configuration_security(config)
        
        operations = config.get("operations", [])
        if not isinstance(operations, list):
            raise ValueError("Operations must be a list")
            
        # Validate each operation
        for i, operation in enumerate(operations):
            if not isinstance(operation, dict):
                raise ValueError(f"Operation {i} must be a dictionary")
                
            op_type = operation.get("type")
            if not op_type:
                raise ValueError(f"Operation {i} must have a type")
                
            valid_types = ["create_shape", "check_compliance", "calculate_properties"]
            if op_type not in valid_types:
                raise ValueError(f"Operation {i} has invalid type: {op_type}")

        return True

    def execute_geometry_operations(
        self, 
        autocad_interface: AutoCADInterface, 
        config: Dict[str, Any]
    ) -> GeometryOperationResult:
        """
        Execute a series of 2D geometry operations.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary with operations to perform

        Returns:
            GeometryOperationResult with operation results
        """
        try:
            # Validate parameters
            self.validate_parameters(config)
            
            entities_created = []
            calculations_performed = []
            compliance_checks = []
            
            operations = config.get("operations", [])
            
            # Execute each operation
            for i, operation in enumerate(operations):
                op_type = operation.get("type")
                
                if op_type == "create_shape":
                    result = self._execute_create_shape_operation(autocad_interface, operation)
                    entities_created.extend(result)
                elif op_type == "check_compliance":
                    result = self._execute_check_compliance_operation(operation)
                    compliance_checks.extend(result)
                elif op_type == "calculate_properties":
                    result = self._execute_calculate_properties_operation(operation)
                    calculations_performed.append(result)
                else:
                    raise ValueError(f"Unknown operation type: {op_type}")
            
            operation_result = GeometryOperationResult(
                success=True,
                entities_created=entities_created,
                calculations_performed=calculations_performed,
                compliance_checks=compliance_checks
            )
            
            self.operation_results.append(operation_result)
            return operation_result
            
        except Exception as e:
            self.last_error = str(e)
            return GeometryOperationResult(
                success=False,
                entities_created=[],
                calculations_performed=[],
                compliance_checks=[],
                error_message=str(e)
            )

    def _execute_create_shape_operation(
        self, 
        autocad_interface: AutoCADInterface, 
        operation: Dict[str, Any]
    ) -> List[GeometryEntityData]:
        """Execute a shape creation operation."""
        try:
            entity_type = operation.get("entity_type")
            parameters = operation.get("parameters", {})
            layer_name = operation.get("layer_name", "GEOMETRY")
            
            entity_data = self.geometry_component.create_2d_geometry(
                autocad_interface,
                entity_type,
                parameters,
                layer_name
            )
            
            return [entity_data]
            
        except Exception as e:
            raise ValueError(f"Error executing create shape operation: {str(e)}")

    def _execute_check_compliance_operation(
        self, 
        operation: Dict[str, Any]
    ) -> List[ComplianceCheckResult]:
        """Execute a compliance check operation."""
        try:
            check_type = operation.get("check_type")
            parameters = operation.get("parameters", {})
            
            if check_type == "ibc_spacing":
                spacing = parameters.get("spacing", 0)
                max_spacing = parameters.get("max_spacing", 4.0)
                result = self.compliance_component.check_ibc_compliance(spacing, max_spacing)
                return [result]
            elif check_type == "minimum_dimensions":
                dimensions = parameters.get("dimensions", [])
                min_required = parameters.get("min_required", 0.5)
                result = self.compliance_component.check_minimum_dimensions(dimensions, min_required)
                return [result]
            elif check_type == "clearance":
                required = parameters.get("required", 0)
                available = parameters.get("available", 0)
                result = self.compliance_component.check_clearance_requirements(required, available)
                return [result]
            elif check_type == "angle":
                angle = parameters.get("angle", 0)
                min_angle = parameters.get("min_angle", 0)
                max_angle = parameters.get("max_angle", 360)
                result = self.compliance_component.check_angle_compliance(angle, min_angle, max_angle)
                return [result]
            else:
                raise ValueError(f"Unknown compliance check type: {check_type}")
                
        except Exception as e:
            raise ValueError(f"Error executing compliance check operation: {str(e)}")

    def _execute_calculate_properties_operation(
        self, 
        operation: Dict[str, Any]
    ) -> GeometryCalculationData:
        """Execute a properties calculation operation."""
        try:
            shape_type = operation.get("shape_type")
            parameters = operation.get("parameters", {})
            
            calculation_data = self.calculation_component.calculate_geometry_properties(
                shape_type,
                parameters
            )
            
            return calculation_data
            
        except Exception as e:
            raise ValueError(f"Error executing properties calculation operation: {str(e)}")

    def create_standard_shapes(
        self, 
        autocad_interface: AutoCADInterface, 
        config: Dict[str, Any]
    ) -> GeometryOperationResult:
        """
        Create standard 2D shapes with compliance checking.

        Args:
            autocad_interface: AutoCAD interface for geometry creation
            config: Configuration dictionary

        Returns:
            GeometryOperationResult with operation results
        """
        try:
            shapes = config.get("shapes", [])
            layer_name = config.get("layer_name", "GEOMETRY")
            
            entities_created = []
            compliance_checks = []
            
            # Create each shape
            for shape in shapes:
                shape_type = shape.get("type")
                parameters = shape.get("parameters", {})
                
                # Create the shape
                entity_data = self.geometry_component.create_2d_geometry(
                    autocad_interface,
                    shape_type,
                    parameters,
                    layer_name
                )
                entities_created.append(entity_data)
                
                # Perform compliance checks if requested
                if shape.get("check_compliance", False):
                    # Calculate properties for compliance checking
                    calculation_data = self.calculation_component.calculate_geometry_properties(
                        shape_type,
                        parameters
                    )
                    
                    # Check minimum dimensions
                    if calculation_data.perimeter > 0:
                        compliance_result = self.compliance_component.check_minimum_dimensions(
                            [calculation_data.perimeter], 0.5
                        )
                        compliance_checks.append(compliance_result)
            
            operation_result = GeometryOperationResult(
                success=True,
                entities_created=entities_created,
                calculations_performed=[],
                compliance_checks=compliance_checks
            )
            
            self.operation_results.append(operation_result)
            return operation_result
            
        except Exception as e:
            self.last_error = str(e)
            return GeometryOperationResult(
                success=False,
                entities_created=[],
                calculations_performed=[],
                compliance_checks=[],
                error_message=str(e)
            )

    def generate_geometry(self, autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """
        Component interface implementation - coordinates 2D geometry operations.
        
        Args:
            autocad_interface: AutoCAD interface
            config: Configuration dictionary
            
        Returns:
            bool: True if geometry operations successful
        """
        try:
            self.validate_parameters(config)
            # Actual geometry operations happen via execute_geometry_operations() method
            return True
        except Exception as e:
            self.last_error = str(e)
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """
        Clean up all components on failure.

        Args:
            autocad_interface: AutoCAD interface
        """
        try:
            print("2DGeometryManagement: Cleaning up all components")
            
            # Clean up sub-components
            self.geometry_component.cleanup(autocad_interface)
            self.calculation_component.cleanup(autocad_interface)
            self.compliance_component.cleanup(autocad_interface)
            
            self.operation_results.clear()
            self.is_generated = False

        except Exception as e:
            print(f"Error during 2D geometry management cleanup: {str(e)}")

    def get_status(self) -> Dict[str, Any]:
        """
        Get current component status.

        Returns:
            Dict with component status information
        """
        status = super().get_status()
        status.update({
            "component_type": "management",
            "operations_performed": len(self.operation_results),
            "supports_mock_mode": True,
            "sub_components": {
                "calculation": self.calculation_component.get_status(),
                "compliance": self.compliance_component.get_status(),
                "geometry": self.geometry_component.get_status()
            }
        })
        return status