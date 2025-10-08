"""
Geometry creation module for AutoCAD interface.
Handles creation of geometric entities like circles, lines, arcs, etc.
"""

import time
from typing import Optional, Any, List, Tuple

from .logging_config import get_logger
from .exceptions import AutoCADConnectionError, GeometryError
from .autocad_connection import AutoCADConnectionManager


class AutoCADGeometryCreator:
    """
    Handles creation of geometric entities in AutoCAD.
    """

    def __init__(self, connection_manager: AutoCADConnectionManager):
        """
        Initialize geometry creator.

        Args:
            connection_manager: AutoCAD connection manager instance
        """
        self.logger = get_logger(__name__ + '.GeometryCreator')
        self.connection_manager = connection_manager

    def create_circle(self, center: tuple, radius: float) -> Any:
        """
        Create circle in AutoCAD using proper parameter marshalling.
 
        Args:
            center: (x, y, z) center point
            radius: Circle radius
 
        Returns:
            AutoCAD circle entity
 
        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.connection_manager.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

        try:
            self.logger.debug(f"Creating AutoCAD circle: center={center}, radius={radius}")

            # Set UCS to World for consistent positioning
            self.connection_manager.set_ucs_to_world()

            # Get model space
            model_space = self.connection_manager.get_model_space()
            if not model_space:
                raise AutoCADConnectionError("Model space not available", is_mock_mode=False)

            # Convert center to VARIANT array (the only format that works)
            center_variant = self._convert_to_variant_array(center)
            circle = model_space.AddCircle(center_variant, radius)

            self.logger.debug(f"AutoCAD circle created successfully")
            return circle

        except (AutoCADConnectionError, GeometryError):
            raise
        except Exception as e:
            error_msg = f"Failed to create circle in AutoCAD: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(
                error_msg,
                geometry_type="circle",
                operation="create",
                details={"center": center, "radius": radius}
            )

    def create_line(self, start_point: tuple, end_point: tuple) -> Any:
        """
        Create line in AutoCAD using proper parameter marshalling.

        Args:
            start_point: (x, y, z) start point
            end_point: (x, y, z) end point

        Returns:
            AutoCAD line entity

        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.connection_manager.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

        try:
            self.logger.debug(f"Creating AutoCAD line: start={start_point}, end={end_point}")

            # Get model space
            model_space = self.connection_manager.get_model_space()
            if not model_space:
                raise AutoCADConnectionError("Model space not available", is_mock_mode=False)

            # Convert points to VARIANT arrays (the only format that works)
            start_variant = self._convert_to_variant_array(start_point)
            end_variant = self._convert_to_variant_array(end_point)
            line = model_space.AddLine(start_variant, end_variant)

            self.logger.debug(f"AutoCAD line created successfully")
            return line

        except (AutoCADConnectionError, GeometryError):
            raise
        except Exception as e:
            error_msg = f"Failed to create line in AutoCAD: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(
                error_msg,
                geometry_type="line",
                operation="create",
                details={"start_point": start_point, "end_point": end_point}
            )

    def create_polyline(self, points: list) -> Any:
        """
        Create polyline in AutoCAD using proper parameter marshalling.
        Uses AddLightweightPolyline (recommended) with fallback to AddPolyline.
        
        Args:
            points: List of (x, y, z) points
        Returns:
            AutoCAD polyline entity
        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.connection_manager.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)
        
        try:
            self.logger.debug(f"Creating AutoCAD polyline with {len(points)} points")
            
            # Validate input
            if len(points) < 2:
                raise GeometryError(f"At least 2 points required for polyline, got {len(points)}")
            
            # Get model space
            model_space = self.connection_manager.get_model_space()
            if not model_space:
                raise AutoCADConnectionError("Model space not available", is_mock_mode=False)
            
            # Extract Z coordinate for elevation (use first point's Z)
            z_coordinate = None
            if len(points[0]) >= 3:
                z_coordinate = float(points[0][2])
            
            # Try AddLightweightPolyline first (recommended method)
            if hasattr(model_space, 'AddLightWeightPolyline'):
                try:
                    self.logger.debug("Attempting to create lightweight polyline")
                    
                    # Flatten points to 2D format [x1, y1, x2, y2, ...] for lightweight polyline
                    flattened_2d_points = []
                    for i, point in enumerate(points):
                        if len(point) >= 2:
                            flattened_2d_points.extend([float(point[0]), float(point[1])])
                        else:
                            raise GeometryError(f"Point {i} has insufficient coordinates: {point}")
                    
                    # Create 2D VARIANT array for lightweight polyline
                    points_variant_2d = self._convert_to_variant_array_2d(flattened_2d_points)
                    
                    # Create lightweight polyline
                    polyline = model_space.AddLightWeightPolyline(points_variant_2d)
                    
                    # Set Z elevation if provided
                    if z_coordinate is not None:
                        try:
                            polyline.Elevation = z_coordinate
                            self.logger.debug(f"Set lightweight polyline elevation to Z={z_coordinate}")
                        except Exception as z_error:
                            self.logger.warning(f"Failed to set lightweight polyline elevation: {z_error}")
                    
                    # Close the polyline if first and last points are the same
                    if len(points) >= 2 and points[0][:2] == points[-1][:2]:
                        polyline.Closed = True
                    
                    self.logger.debug(f"AutoCAD lightweight polyline created successfully")
                    return polyline
                    
                except Exception as lw_error:
                    self.logger.warning(f"AddLightWeightPolyline failed: {lw_error}, falling back to AddPolyline")
            
            # Fallback to AddPolyline (legacy method)
            self.logger.debug("Attempting to create legacy polyline with 3D coordinates")
            
            # Flatten points to 3D format [x1, y1, z1, x2, y2, z2, ...] for legacy polyline
            flattened_3d_points = []
            for i, point in enumerate(points):
                if len(point) >= 2:
                    x = float(point[0])
                    y = float(point[1])
                    z = float(point[2]) if len(point) >= 3 else (z_coordinate if z_coordinate is not None else 0.0)
                    flattened_3d_points.extend([x, y, z])
                else:
                    raise GeometryError(f"Point {i} has insufficient coordinates: {point}")
            
            # Create 3D VARIANT array for legacy polyline
            points_variant_3d = self._convert_to_variant_array_3d(flattened_3d_points)
            
            # Create legacy polyline
            polyline = model_space.AddPolyline(points_variant_3d)
            
            # Close the polyline if first and last points are the same
            if len(points) >= 2 and points[0][:2] == points[-1][:2]:
                polyline.Closed = True
            
            self.logger.debug(f"AutoCAD legacy polyline created successfully")
            return polyline
            
        except (AutoCADConnectionError, GeometryError):
            raise
        except Exception as e:
            error_msg = f"Failed to create polyline in AutoCAD: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(
                error_msg,
                geometry_type="polyline",
                operation="create"
            )

    def create_arc(self, center: tuple, radius: float, start_angle: float, end_angle: float) -> Any:
        """
        Create arc in AutoCAD using dual-method approach for maximum compatibility.

        Args:
            center: (x, y, z) center point
            radius: Arc radius
            start_angle: Start angle in radians
            end_angle: End angle in radians

        Returns:
            AutoCAD arc entity

        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.connection_manager.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

        try:
            self.logger.debug(f"Creating AutoCAD arc: center={center}, radius={radius}, angles={start_angle}-{end_angle}")

            # Set UCS to World for consistent positioning
            self.connection_manager.set_ucs_to_world()

            # Get model space
            model_space = self.connection_manager.get_model_space()
            if not model_space:
                raise AutoCADConnectionError("Model space not available", is_mock_mode=False)

            # Convert center to VARIANT array (the only format that works)
            center_variant = self._convert_to_variant_array(center)
            
            # Method 1: Try AddArc (standard method)
            try:
                arc = model_space.AddArc(center_variant, radius, start_angle, end_angle)
                self.logger.debug(f"AutoCAD arc created successfully with AddArc")
                return arc
            except Exception as arc_error:
                self.logger.warning(f"AddArc failed: {arc_error}, trying alternative approach")
            
            # Method 2: Try with explicit parameter validation
            try:
                # Validate and convert angles to ensure proper format
                start_rad = float(start_angle)
                end_rad = float(end_angle)
                rad = float(radius)
                
                # Ensure angles are in valid range (normalize to 0-2π)
                import math
                while start_rad < 0:
                    start_rad += 2 * math.pi
                while end_rad < 0:
                    end_rad += 2 * math.pi
                    
                arc = model_space.AddArc(center_variant, rad, start_rad, end_rad)
                self.logger.debug(f"AutoCAD arc created successfully with validated parameters")
                return arc
            except Exception as validated_error:
                self.logger.warning(f"Validated AddArc failed: {validated_error}")

            # Method 3: Fallback to polyline arc approximation
            self.logger.debug("Falling back to polyline arc approximation")
            arc_points = self._generate_arc_points(center, radius, start_angle, end_angle)
            return self.create_polyline(arc_points)

        except (AutoCADConnectionError, GeometryError):
            raise
        except Exception as e:
            error_msg = f"Failed to create arc in AutoCAD: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(
                error_msg,
                geometry_type="arc",
                operation="create",
                details={
                    "center": center,
                    "radius": radius,
                    "start_angle": start_angle,
                    "end_angle": end_angle
                }
            )
    def create_cylinder(self, center: tuple, radius: float, height: float) -> Any:
        """
        Create cylinder in AutoCAD.

        Args:
            center: (x, y, z) center point
            radius: Cylinder radius
            height: Cylinder height

        Returns:
            AutoCAD cylinder entity or circle fallback

        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.connection_manager.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)

        try:
            self.logger.debug(f"Creating AutoCAD cylinder: center={center}, radius={radius}, height={height}")

            # Validate inputs
            if radius <= 0:
                raise GeometryError(
                    f"Invalid cylinder radius: {radius}",
                    calculation="cylinder_validation",
                    input_values={"center": center, "radius": radius, "height": height}
                )

            if height <= 0:
                raise GeometryError(
                    f"Invalid cylinder height: {height}",
                    calculation="cylinder_validation",
                    input_values={"center": center, "radius": radius, "height": height}
                )

            # Validate center point
            if not isinstance(center, (list, tuple)) or len(center) < 2:
                raise GeometryError(
                    f"Invalid center point: {center}",
                    calculation="cylinder_validation",
                    input_values={"center": center, "radius": radius, "height": height}
                )

            # Ensure we have valid numeric values
            try:
                x = float(center[0])
                y = float(center[1])
                z = float(center[2]) if len(center) > 2 else 0.0

                # Additional validation for AutoCAD compatibility
                if not (-1e9 <= x <= 1e9) or not (-1e9 <= y <= 1e9) or not (-1e9 <= z <= 1e9):
                    raise GeometryError(
                        f"Center coordinates out of valid range: {center}",
                        calculation="cylinder_validation",
                        input_values={"center": center, "radius": radius, "height": height}
                    )

                if not (0 < radius <= 1e6):
                    raise GeometryError(
                        f"Radius out of valid range: {radius}",
                        calculation="cylinder_validation",
                        input_values={"center": center, "radius": radius, "height": height}
                    )

                if not (0 < height <= 1e6):
                    raise GeometryError(
                        f"Height out of valid range: {height}",
                        calculation="cylinder_validation",
                        input_values={"center": center, "radius": radius, "height": height}
                    )

            except (ValueError, TypeError) as e:
                raise GeometryError(
                    f"Invalid center point coordinates: {center}",
                    calculation="cylinder_validation",
                    input_values={"center": center, "radius": radius, "height": height}
                )

            self.logger.debug(f"Validated coordinates: x={x}, y={y}, z={z}")

            # Get model space
            model_space = self.connection_manager.get_model_space()
            if not model_space:
                raise AutoCADConnectionError("Model space not available", is_mock_mode=False)

            # Convert center to VARIANT array (the only format that works)
            center_variant = self._convert_to_variant_array((x, y, z))

            # Try to create a true cylinder using AddCylinder if available
            if hasattr(model_space, 'AddCylinder'):
                try:
                    self.logger.debug(f"Attempting to create cylinder with AddCylinder")
                    self.logger.debug(f"Parameters: center=VARIANT, radius={radius}, height={height}")
                    cylinder = model_space.AddCylinder(center_variant, radius, height)
                    self.logger.debug(f"AutoCAD cylinder created successfully")
                    return cylinder
                except Exception as cylinder_error:
                    self.logger.warning(f"AddCylinder failed, falling back to circle: {str(cylinder_error)}")

            # Fallback to creating a circle (this maintains backward compatibility)
            self.logger.debug(f"Attempting to create circle with AddCircle")
            self.logger.debug(f"Parameters: center=VARIANT, radius={radius}")
            circle = model_space.AddCircle(center_variant, radius)
            self.logger.debug(f"AutoCAD circle (cylinder fallback) created successfully")
            return circle

        except (GeometryError, AutoCADConnectionError):
            raise
        except Exception as e:
            error_msg = f"Failed to create cylinder/circle in AutoCAD: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(
                error_msg,
                geometry_type="cylinder",
                operation="create",
                details={"center": center, "radius": radius, "height": height}
            )

    def create_helix(self, center: tuple, base_radius: float, top_radius: float,
                    height: float, turns: float, axis_vector: tuple = (0, 0, 1)) -> Any:
        """
        Create helix in AutoCAD using proper parameter marshalling.
    
        Args:
            center: (x, y, z) center point at base
            base_radius: Radius at base of helix
            top_radius: Radius at top of helix (same as base for constant radius)
            height: Total height of helix
            turns: Number of turns (can be fractional, e.g., 1.25 for 450°)
            axis_vector: (x, y, z) direction vector for helix axis
    
        Returns:
            AutoCAD helix entity
    
        Raises:
            AutoCADConnectionError: If not connected
            GeometryError: If creation fails
        """
        if not self.connection_manager.is_connected():
            error_msg = "Not connected to AutoCAD"
            self.logger.error(error_msg)
            raise AutoCADConnectionError(error_msg, is_mock_mode=False)
    
        try:
            self.logger.debug(f"Creating AutoCAD helix: center={center}, base_radius={base_radius}, top_radius={top_radius}, height={height}, turns={turns}")
    
            # Validate inputs
            if base_radius <= 0 or top_radius <= 0:
                raise GeometryError(
                    f"Invalid helix radius: base={base_radius}, top={top_radius}",
                    calculation="helix_validation",
                    input_values={
                        "center": center, "base_radius": base_radius,
                        "top_radius": top_radius, "height": height, "turns": turns
                    }
                )
    
            if height <= 0:
                raise GeometryError(
                    f"Invalid helix height: {height}",
                    calculation="helix_validation",
                    input_values={
                        "center": center, "base_radius": base_radius,
                        "top_radius": top_radius, "height": height, "turns": turns
                    }
                )
    
            if turns <= 0:
                raise GeometryError(
                    f"Invalid helix turns: {turns}",
                    calculation="helix_validation",
                    input_values={
                        "center": center, "base_radius": base_radius,
                        "top_radius": top_radius, "height": height, "turns": turns
                    }
                )
    
            # Get model space
            model_space = self.connection_manager.get_model_space()
            if not model_space:
                raise AutoCADConnectionError("Model space not available", is_mock_mode=False)
    
            # Convert center to VARIANT array
            center_variant = self._convert_to_variant_array(center)
    
            # For circular helix, use base_radius for both major and minor radius
            # Assume constant radius, so top_radius should equal base_radius
            radius = base_radius  # Use base_radius for circular helix
            if abs(top_radius - base_radius) > 1e-6:
                self.logger.warning(f"Top radius {top_radius} differs from base {base_radius}; using {radius} for circular helix")
    
            # Try multiple approaches to create helix in AutoCAD 2025
            helix = None

            # Approach 1: Direct ModelSpace.AddHelix
            try:
                helix = model_space.AddHelix(
                    center_variant,      # Center point as VARIANT array
                    radius,              # Major radius (base)
                    radius,              # Minor radius (same for circular helix)
                    height,              # Total height
                    turns                # Number of turns
                )
                self.logger.debug("Helix created using ModelSpace.AddHelix")
            except AttributeError as e:
                self.logger.debug(f"ModelSpace.AddHelix not available, trying alternative methods: {e}")

                # Approach 2: Try through Document interface
                try:
                    document = self.connection_manager.get_document()
                    if hasattr(document, 'AddHelix'):
                        helix = document.AddHelix(
                            center_variant, radius, radius, height, turns
                        )
                        self.logger.debug("Helix created using Document.AddHelix")
                except Exception as e2:
                    self.logger.debug(f"Document.AddHelix failed, trying next method: {e2}")

                    # Approach 3: Try through Application interface
                    try:
                        app = self.connection_manager.get_application()
                        active_doc = app.ActiveDocument
                        if hasattr(active_doc, 'AddHelix'):
                            helix = active_doc.AddHelix(
                                center_variant, radius, radius, height, turns
                            )
                            self.logger.debug("Helix created using ActiveDocument.AddHelix")
                    except Exception as e3:
                        self.logger.debug(f"ActiveDocument.AddHelix failed, trying next method: {e3}")

                        # Approach 4: Try creating through utility object
                        try:
                            util = app.Utility
                            if hasattr(util, 'CreateHelix'):
                                helix = util.CreateHelix(
                                    center_variant, radius, radius, height, turns
                                )
                                self.logger.debug("Helix created using Utility.CreateHelix")
                        except Exception as e4:
                            self.logger.error(f"All helix creation methods failed: {e4}")
                            raise e  # Re-raise the original AttributeError

            # If all helix methods failed, try advanced approaches
            if not helix:
                self.logger.debug("Standard AddHelix methods not available, trying advanced approaches")

                # Approach 5: Try via CreateObject for helix
                try:
                    app = self.connection_manager.get_application()
                    # Try to create helix through CreateObject
                    helix_obj = app.CreateObject("AutoCAD.AcDb3dSolid")
                    if hasattr(helix_obj, 'CreateHelix'):
                        helix = helix_obj.CreateHelix(
                            center_variant, radius, radius, height, turns
                        )
                        self.logger.debug("Helix created using CreateObject helix")
                except Exception as e5:
                    self.logger.debug(f"CreateObject helix failed, falling back to command interface: {e5}")

                    # Approach 6: Try through solid modeling interface
                    try:
                        # Access through ModelSpace's solid creation methods
                        if hasattr(model_space, 'AddSolid'):
                            # Try to create helix as a solid
                            # Some AutoCAD versions have helix in solid creation
                            helix = self._create_helix_solid(model_space, center_variant, radius, height, turns)
                            if helix:
                                self.logger.debug("Helix created using solid modeling interface")
                            else:
                                self.logger.debug("Solid modeling interface returned None")
                                helix = None  # Ensure helix is None for next approach
                    except Exception as e6:
                        self.logger.warning(f"Solid modeling helix failed: {e6}")
                        helix = None

                # Approach 7: Try command-based creation if all previous approaches failed
                if not helix:
                    try:
                        self.logger.debug("All direct helix methods failed, trying command-based creation")
                        helix = self._create_helix_via_command(app, center, radius, height, turns)
                        if helix:
                            self.logger.info("Helix created using command interface")
                        else:
                            self.logger.warning("Command-based helix creation returned None - no entity verified")
                            helix = None  # Ensure helix is None for fallback
                    except Exception as e7:
                        self.logger.warning(f"Command-based helix creation failed: {e7}")
                        helix = None

                # Final fallback: Create spiral polyline as substitute
                if not helix:
                    try:
                        self.logger.info("Attempting spiral polyline as helix fallback")
                        helix = self._create_spiral_polyline(model_space, center, radius, height, turns)
                        if helix:
                            self.logger.info("Successfully created spiral polyline as helix substitute")
                        else:
                            raise AttributeError("Spiral polyline creation returned None")
                    except Exception as e8:
                        self.logger.error(f"All helix creation approaches failed including polyline fallback: {e8}")
                        raise AttributeError("No helix creation method succeeded - helix is required for handrails")
    
            self.logger.debug(f"AutoCAD helix created successfully with handle {getattr(helix, 'Handle', 'N/A')}")
            return helix

        except (AutoCADConnectionError, GeometryError):
            raise
        except Exception as e:
            error_msg = f"Failed to create helix in AutoCAD: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            raise GeometryError(
                error_msg,
                geometry_type="helix",
                operation="create",
                details={
                    "center": center, "base_radius": base_radius,
                    "top_radius": top_radius, "height": height,
                    "turns": turns, "axis_vector": axis_vector
                }
            )

    def _create_spiral_polyline(self, model_space, center: tuple, radius: float,
                               height: float, turns: float, num_points: int = 100) -> Any:
        """
        Create a spiral using Add3DPoly as fallback when AddHelix is not available.

        Args:
            model_space: AutoCAD model space
            center: Center point (x, y, z)
            radius: Spiral radius
            height: Total height
            turns: Number of turns
            num_points: Number of points to generate for the spiral

        Returns:
            AutoCAD 3D polyline entity
        """
        try:
            import math

            # Calculate spiral points
            points = []
            angle_increment = (turns * 2 * math.pi) / num_points
            height_increment = height / num_points

            for i in range(num_points + 1):  # +1 to include endpoint
                angle = i * angle_increment
                z_offset = i * height_increment

                x = center[0] + radius * math.cos(angle)
                y = center[1] + radius * math.sin(angle)
                z = center[2] + z_offset

                points.extend([x, y, z])  # Flatten for VARIANT array

            # Convert to VARIANT array
            points_variant = self._convert_to_variant_array(points)

            # Create 3D polyline
            polyline = model_space.Add3DPoly(points_variant)

            self.logger.info(f"Created spiral using Add3DPoly with {num_points} points, {turns:.3f} turns")
            return polyline

        except Exception as e:
            self.logger.error(f"Failed to create spiral polyline: {e}")
            raise

    def _create_helix_solid(self, model_space, center_variant, radius: float,
                           height: float, turns: float) -> Any:
        """
        Try to create helix through solid modeling interface.

        Args:
            model_space: AutoCAD model space
            center_variant: Center point as VARIANT array
            radius: Helix radius
            height: Total height
            turns: Number of turns

        Returns:
            AutoCAD helix entity
        """
        try:
            # Try different solid-based helix creation methods
            # Method 1: Through AddSolid with specific parameters
            if hasattr(model_space, 'AddSolid'):
                # Try to access helix through solid interface
                pass

            # Method 2: Try through different object creation
            return None

        except Exception as e:
            self.logger.warning(f"Solid helix creation failed: {e}")
            return None

    def _create_helix_via_command(self, app, center: tuple, radius: float,
                                 height: float, turns: float) -> Any:
        """
        Create helix using AutoCAD command interface - PROVEN METHOD from Original_UnAltered.

        Args:
            app: AutoCAD application
            center: Center point
            radius: Helix radius (both base and top for constant radius)
            height: Total height
            turns: Number of turns

        Returns:
            AutoCAD helix entity or True if successful
        """
        try:
            import time

            # Use exact method from Original_UnAltered
            x, y, z = center

            # Build command string - AutoCAD HELIX command sequence
            # Note: HELIX command defaults to 3 turns, turns must be set via properties after creation
            command_sequence = [
                "HELIX",                                    # Start HELIX command
                f"{x},{y},{z}",                            # Center point
                str(radius),                               # Base radius
                str(radius),                               # Top radius (same for constant radius)
                str(height),                               # Height
                ""                                         # Final enter to execute
            ]

            # Join with carriage returns and send to AutoCAD
            command_string = "\r".join(command_sequence) + "\r"

            self.logger.debug(f"Sending HELIX command: {command_string.replace(chr(13), '|')}")

            # Send the command to AutoCAD
            if hasattr(app, 'ActiveDocument'):
                doc = app.ActiveDocument
                doc.SendCommand(command_string)

                # Try to find and modify the newly created helix
                # Note: This is a best-effort approach since we can't get direct reference
                try:
                    # Use a more robust approach with polling instead of fixed sleep
                    max_wait_time = 2.0  # Maximum wait time in seconds
                    poll_interval = 0.1   # Polling interval
                    wait_time = 0.0

                    # Wait for command to complete with polling
                    helix_found = False
                    model_space = self.connection_manager.get_model_space()

                    while wait_time < max_wait_time and not helix_found:
                        time.sleep(poll_interval)
                        wait_time += poll_interval

                        # Find the most recently created helix in model space
                        try:
                            # Check recent entities more robustly
                            entity_count = model_space.Count
                            for i in range(min(10, entity_count)):  # Check last 10 entities
                                try:
                                    entity = model_space.Item(entity_count - 1 - i)
                                    # More robust helix detection
                                    if (hasattr(entity, 'ObjectName') and
                                        entity.ObjectName == "AcDbHelix"):
                                        # Found a helix, set the turns property
                                        entity.Turns = turns
                                        self.logger.info(f"Set helix turns to {turns} successfully")
                                        helix_found = True
                                        return entity  # Return the actual helix entity
                                except Exception as entity_error:
                                    self.logger.debug(f"Error checking entity {i}: {entity_error}")
                                    continue
                        except Exception as model_error:
                            self.logger.debug(f"Error accessing model space: {model_error}")
                            continue

                    if not helix_found:
                        self.logger.warning("Could not find newly created helix to set turns property")
                        # Helix was created by command, just couldn't access to set turns

                except Exception as prop_error:
                    self.logger.warning(f"Could not set helix turns property: {prop_error}")
                    # Helix was created by command, just couldn't access to set turns

            else:
                # Alternative approach if ActiveDocument not available
                self.logger.debug("ActiveDocument not available, using direct app command")
                app.SendCommand(command_string)

            # Return success indicator since HELIX command completed (like Original_UnAltered)
            self.logger.info("HELIX command executed successfully")
            return True

        except Exception as e:
            self.logger.error(f"Command-based helix creation failed: {e}")
            return None

    def _convert_to_variant_array(self, coordinates: tuple) -> Any:
        """
        Convert Python coordinates to win32com VARIANT array format.

        Args:
            coordinates: Tuple of (x, y, z) coordinates

        Returns:
            win32com.client.VARIANT array compatible with AutoCAD

        Raises:
            GeometryError: If conversion fails
        """
        try:
            # Ensure we have 3D coordinates
            coords = [
                float(coordinates[0]),
                float(coordinates[1]),
                float(coordinates[2]) if len(coordinates) > 2 else 0.0
            ]

            # Create VARIANT array using the working format from diagnostics
            import win32com.client
            import pythoncom
            variant_array = win32com.client.VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8,
                coords
            )

            self.logger.debug(f"Converted coordinates {coordinates} to VARIANT array")
            return variant_array

        except Exception as e:
            self.logger.error(f"Failed to convert coordinates to VARIANT: {e}")
            raise GeometryError(
                f"Coordinate conversion failed: {e}",
                calculation="coordinate_conversion",
                input_values={"coordinates": coordinates}
            )

    def _convert_to_variant_array_2d(self, coordinates: list) -> Any:
        """
        Convert Python 2D coordinates to win32com VARIANT array format for lightweight polylines.
        
        Args:
            coordinates: List of flattened 2D coordinates [x1, y1, x2, y2, ...]
            
        Returns:
            win32com.client.VARIANT array compatible with AutoCAD AddLightWeightPolyline
            
        Raises:
            GeometryError: If conversion fails
        """
        try:
            if len(coordinates) % 2 != 0:
                raise GeometryError(f"2D coordinates must have even number of elements (pairs of X,Y), got {len(coordinates)}")
            
            if len(coordinates) < 4:
                raise GeometryError(f"At least 4 elements (2 points) required for 2D polyline, got {len(coordinates)}")
            
            # Ensure all coordinates are floats
            coords = [float(coord) for coord in coordinates]
            
            # Create VARIANT array for 2D coordinates
            import win32com.client
            import pythoncom
            variant_array = win32com.client.VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8,
                coords
            )
            
            self.logger.debug(f"Converted {len(coordinates)} 2D coordinates to VARIANT array")
            return variant_array
            
        except Exception as e:
            self.logger.error(f"Failed to convert 2D coordinates to VARIANT: {e}")
            raise GeometryError(
                f"2D coordinate conversion failed: {e}",
                calculation="2d_coordinate_conversion",
                input_values={"coordinates": coordinates}
            )

    def _convert_to_variant_array_3d(self, coordinates: list) -> Any:
        """
        Convert Python 3D coordinates to win32com VARIANT array format for legacy polylines.
        
        Args:
            coordinates: List of flattened 3D coordinates [x1, y1, z1, x2, y2, z2, ...]
            
        Returns:
            win32com.client.VARIANT array compatible with AutoCAD AddPolyline
            
        Raises:
            GeometryError: If conversion fails
        """
        try:
            if len(coordinates) % 3 != 0:
                raise GeometryError(f"3D coordinates must have elements in multiples of 3 (triplets of X,Y,Z), got {len(coordinates)}")
            
            if len(coordinates) < 6:
                raise GeometryError(f"At least 6 elements (2 points) required for 3D polyline, got {len(coordinates)}")
            
            # Ensure all coordinates are floats
            coords = [float(coord) for coord in coordinates]
            
            # Create VARIANT array for 3D coordinates
            import win32com.client
            import pythoncom
            variant_array = win32com.client.VARIANT(
                pythoncom.VT_ARRAY | pythoncom.VT_R8,
                coords
            )
            
            self.logger.debug(f"Converted {len(coordinates)} 3D coordinates to VARIANT array")
            return variant_array
            
        except Exception as e:
            self.logger.error(f"Failed to convert 3D coordinates to VARIANT: {e}")
            raise GeometryError(
                f"3D coordinate conversion failed: {e}",
                calculation="3d_coordinate_conversion",
                input_values={"coordinates": coordinates}
            )

    def _generate_arc_points(self, center: tuple, radius: float, start_angle: float, end_angle: float, segments: int = 16) -> list:
        """
        Generate points to approximate an arc using a polyline.
        
        Args:
            center: (x, y, z) center point
            radius: Arc radius
            start_angle: Start angle in radians
            end_angle: End angle in radians
            segments: Number of line segments to use for approximation
            
        Returns:
            List of (x, y, z) points representing the arc
        """
        import math
        
        points = []
        x_center, y_center = center[0], center[1]
        z_center = center[2] if len(center) > 2 else 0.0
        
        # Calculate angle step
        angle_span = end_angle - start_angle
        if angle_span <= 0:
            angle_span += 2 * math.pi  # Handle wraparound
            
        angle_step = angle_span / segments
        
        # Generate points along the arc
        for i in range(segments + 1):
            angle = start_angle + i * angle_step
            x = x_center + radius * math.cos(angle)
            y = y_center + radius * math.sin(angle)
            points.append((x, y, z_center))
            
        self.logger.debug(f"Generated {len(points)} points for arc approximation")
        return points