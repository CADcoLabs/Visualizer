"""
Vertical Picket Module - Direct transcription from Original_UnAltered working implementation.
Creates vertical pickets for spiral staircase with IBC compliance.
"""

import math
from typing import Dict, Any, List
from core.base_component import BaseStairComponent
from core.autocad_interface import AutoCADInterface


class VerticalPicketModule(BaseStairComponent):
    """
    Creates vertical pickets for spiral staircase.
    Direct transcription from Original_UnAltered working implementation.
    """

    def __init__(self):
        """Initialize vertical picket module."""
        super().__init__("Vertical Pickets")
        self.pickets_created = []
        self.picket_count = 0
        self.picket_spacing = 3.5
        self.picket_positions = []
        self.last_error = ""

    def get_required_parameters(self) -> List[str]:
        """Get required parameters."""
        return [
            "center_pole_diameter",
            "overall_height",
            "outside_diameter",
            "total_rotation",
            "is_clockwise",
            "tread_angle",  # From orchestrator after tread module
            "riser_height",  # From orchestrator after tread module
        ]

    def validate_parameters(self, config: Dict[str, Any]) -> bool:
        """Validate parameters for vertical picket generation."""
        # Get vertical picket configuration
        vertical_config = config.get("vertical_picket_configuration", {})

        # Check if vertical pickets are enabled
        if not vertical_config.get("enabled", False):
            return True  # Skip validation if not enabled

        # Validate spacing (IBC 4" sphere rule)
        spacing = vertical_config.get("spacing_inches", 3.5)
        if spacing <= 0 or spacing > 4.0:
            raise ValueError(
                f'Vertical picket edge-to-edge spacing must be between 0 and 4 inches '
                f'(IBC 4" sphere rule). Got: {spacing}'
            )

        # Validate diameter
        diameter = vertical_config.get("diameter", 0.75)
        if diameter <= 0 or diameter > 2.0:
            raise ValueError(
                f"Vertical picket diameter must be between 0 and 2.0 inches. "
                f"Got: {diameter}"
            )

        # Validate material
        material = vertical_config.get("material", "aluminum")
        valid_materials = ["aluminum", "steel", "stainless_steel", "brass"]
        if material not in valid_materials:
            raise ValueError(
                f"Vertical picket material must be one of {valid_materials}. "
                f"Got: {material}"
            )

        # Validate cross_section
        cross_section = vertical_config.get("cross_section", "square")
        valid_cross_sections = ["square", "round", "rectangular"]
        if cross_section not in valid_cross_sections:
            raise ValueError(
                f"Vertical picket cross_section must be one of {valid_cross_sections}. "
                f"Got: {cross_section}"
            )

        # Validate mid-landing parameters if enabled
        basic_params = config.get("basic_parameters", {})
        mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
        if mid_landing_enabled:
            mid_landing_position = basic_params.get("mid_landing_position")
            if mid_landing_position is None:
                raise ValueError("mid_landing_position is required when mid_landing_enabled is True")
            if not isinstance(mid_landing_position, int):
                raise ValueError("mid_landing_position must be an integer")
            if mid_landing_position < 2:
                raise ValueError("mid_landing_position must be at least 2")

        # Note: tread_angle and riser_height are captured by orchestrator after tread module runs
        # They won't be available during validation, only during generation
        tread_angle = config.get("tread_angle")
        if tread_angle is None:
            self.logger.debug("tread_angle not in config yet - will be captured from tread module")

        riser_height = config.get("riser_height")
        if riser_height is None:
            self.logger.debug("riser_height not in config yet - will be captured from tread module")

        print(f"[DEBUG] Parameter validation passed for vertical pickets: material={material}, cross_section={cross_section}")
        return True

    def generate_geometry(self, autocad_interface: AutoCADInterface, config: Dict[str, Any]) -> bool:
        """Generate vertical picket geometries for spiral staircase."""
        try:
            # Get configuration
            vertical_config = config.get("vertical_picket_configuration", {})
            basic_params = config.get("basic_parameters", {})

            # Check if vertical pickets are enabled
            if not vertical_config.get("enabled", False):
                print("Vertical pickets disabled - skipping generation")
                self.is_generated = True
                return True

            # Extract parameters
            center_pole_dia = basic_params.get("center_pole_diameter")
            overall_height = basic_params.get("overall_height")
            outside_dia = basic_params.get("outside_diameter")
            total_rotation = basic_params.get("total_rotation")
            is_clockwise = basic_params.get("is_clockwise", True)
            mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
            mid_landing_position = basic_params.get("mid_landing_position", 0)

            # Get tread data from orchestrator (critical for mid-landing support)
            tread_angle = config.get("tread_angle")
            riser_height = config.get("riser_height")

            # Vertical picket parameters
            picket_diameter = vertical_config.get("diameter", 0.75)
            material = vertical_config.get("material", "aluminum")
            self.picket_spacing = vertical_config.get("spacing_inches", 3.5)

            # Calculate basic geometry
            center_pole_radius = center_pole_dia / 2
            outside_radius = outside_dia / 2

            print(f"Creating vertical pickets")
            print(f"Material: {material}, Diameter: {picket_diameter}\"")
            print(f"Target edge-to-edge spacing: {self.picket_spacing}\" (IBC compliant)")
            print(f"Mid-landing enabled: {mid_landing_enabled}")
            if mid_landing_enabled:
                print(f"Mid-landing position: {mid_landing_position}")

            # Set PICKETS layer active
            autocad_interface.set_active_layer("PICKETS")

            # Check for required tread data
            if mid_landing_enabled:
                if tread_angle is None:
                    raise ValueError("tread_angle required but not found in config - ensure tread module runs before pickets")
                if riser_height is None:
                    raise ValueError("riser_height required but not found in config - ensure tread module runs before pickets")

                # Generate vertical pickets with mid-landing segmentation
                success = self._generate_vertical_pickets_midlanding(
                    autocad_interface,
                    config,
                    center_pole_radius,
                    outside_radius,
                    outside_dia,
                    overall_height,
                    total_rotation,
                    is_clockwise,
                    picket_diameter,
                    material,
                    mid_landing_position,
                    tread_angle,
                    riser_height,
                )
            else:
                # Generate vertical pickets using original continuous algorithm
                success = self._generate_vertical_pickets(
                    autocad_interface,
                    config,
                    center_pole_radius,
                    outside_radius,
                    outside_dia,
                    overall_height,
                    total_rotation,
                    is_clockwise,
                    picket_diameter,
                    material,
                )

            if not success:
                return False

            self.is_generated = True
            self.picket_count = len(self.pickets_created)

            print(f"Successfully created {self.picket_count} vertical picket entities")
            print(f"DEBUG: pickets_created contains {len(self.pickets_created)} entities")
            for i, entity in enumerate(self.pickets_created[:3]):  # Show first 3
                if isinstance(entity, dict):
                    print(f"DEBUG: Entity {i}: type={entity.get('entity_type', 'MISSING')}, keys={list(entity.keys())}")
                else:
                    print(f"DEBUG: Entity {i}: not a dict, type={type(entity)}")
            return True

        except Exception as e:
            self.last_error = str(e)
            print(f"Error generating vertical pickets: {e}")
            print(f"DEBUG: Error occurred, calling cleanup. Current pickets_created count: {len(self.pickets_created)}")
            self.cleanup(autocad_interface)
            return False

    def cleanup(self, autocad_interface: AutoCADInterface) -> None:
        """Cleanup any partial geometry if generation fails."""
        self.pickets_created = []
        self.picket_count = 0
        self.picket_positions = []
        self.is_generated = False
        self.last_error = ""
        print("Vertical picket module cleanup completed")

    def _generate_vertical_pickets(
        self,
        autocad_interface: AutoCADInterface,
        config: Dict[str, Any],
        center_pole_radius: float,
        outside_radius: float,
        outside_dia: float,
        overall_height: float,
        total_rotation: float,
        is_clockwise: bool,
        picket_diameter: float,
        material: str,
    ) -> bool:
        """
        Generate vertical pickets on ALL TREADS using the same pattern.
        Direct transcription from Original_UnAltered proven implementation.
        """
        try:
            # Get handrail configuration
            handrail_config = config.get("handrail_configuration", {})
            handrail_diameter = handrail_config.get("diameter", 1.5)
            handrail_height_above_tread = handrail_config.get("height_above_tread", 36.0)

            print("VERTICAL PICKET IMPLEMENTATION - Direct from Original")
            print(f"  Outside diameter: {outside_radius * 2:.1f}\" (radius: {outside_radius:.1f}\")")
            print(f"  Handrail diameter: {handrail_diameter}\"")
            print(f"  Picket diameter: {picket_diameter}\"")
            print("  IBC Requirement: Edge-to-edge spacing <= 4.0\"")

            # Calculate tread geometry
            num_treads = math.ceil(overall_height / 9.5)
            if num_treads == 0:
                raise ValueError("Number of treads cannot be zero.")
            riser_height = overall_height / num_treads
            tread_angle_degrees = total_rotation / (num_treads - 1) if num_treads > 1 else 0

            print(f"\nTREAD GEOMETRY:")
            print(f"  Total treads: {num_treads}")
            print(f"  Tread angle: {tread_angle_degrees:.1f}°")
            print(f"  Riser height: {riser_height:.1f}\"")

            # Calculate picket placement radius (same as handrail)
            picket_placement_radius = (outside_dia - handrail_diameter) / 2

            print(f"\nPICKET POSITIONING:")
            print(f"  Handrail radius: {picket_placement_radius:.2f}\"")
            print(f"  Pickets positioned directly under handrail center")

            # Find optimal picket division using IBC compliance
            print(f"\nOPTIMIZING PICKET SPACING:")
            best_divisions = None
            best_edge_spacing = 0.0
            best_positions_template = []

            # Use relative positions (0° to tread_angle_degrees)
            arc_start_angle = 0.0
            arc_end_angle = tread_angle_degrees

            for num_divisions in range(2, 21):
                positions = []
                if num_divisions == 1:
                    # Single picket at middle
                    angle_deg = (arc_start_angle + arc_end_angle) / 2
                    angle_rad = math.radians(angle_deg)
                    x = picket_placement_radius * math.cos(angle_rad)
                    y = picket_placement_radius * math.sin(angle_rad)
                    positions.append((x, y, angle_deg))
                else:
                    # Multiple pickets evenly spaced
                    angular_step = tread_angle_degrees / (num_divisions - 1)
                    for i in range(num_divisions):
                        angle_deg = arc_start_angle + (i * angular_step)
                        angle_rad = math.radians(angle_deg)
                        x = picket_placement_radius * math.cos(angle_rad)
                        y = picket_placement_radius * math.sin(angle_rad)
                        positions.append((x, y, angle_deg))

                # Calculate spacing between adjacent pickets
                if len(positions) < 2:
                    max_edge_spacing = 999  # Single picket, no spacing issue
                else:
                    center_spacings = []
                    for i in range(len(positions) - 1):
                        pos1, pos2 = positions[i], positions[i + 1]
                        dx, dy = pos2[0] - pos1[0], pos2[1] - pos1[1]
                        center_distance = math.sqrt(dx*dx + dy*dy)
                        center_spacings.append(center_distance)

                    # Convert to edge-to-edge spacing
                    edge_spacings = [c - picket_diameter for c in center_spacings]
                    max_edge_spacing = max(edge_spacings) if edge_spacings else 0

                is_compliant = max_edge_spacing <= 4.0
                print(f"  {num_divisions} divisions: edge spacing = {max_edge_spacing:.2f}\" "
                      f"{'COMPLIANT' if is_compliant else 'TOO LARGE'}")

                # Choose largest compliant spacing for efficiency
                if is_compliant and max_edge_spacing > best_edge_spacing:
                    best_divisions = num_divisions
                    best_edge_spacing = max_edge_spacing
                    best_positions_template = positions

            if best_divisions is None:
                print("  ERROR: No compliant division found")
                return False

            print(f"\nOPTIMAL SOLUTION:")
            print(f"  Divisions: {best_divisions}")
            print(f"  Edge spacing: {best_edge_spacing:.2f}\" (max allowed: 4.0\")")
            print(f"  Picket count per tread: {len(best_positions_template)}")

            # Create the same picket pattern on every tread
            print(f"\nCREATING PICKETS ON ALL TREADS:")
            picket_size = picket_diameter
            total_created_pickets = []
            construction_arcs = []

            # Loop through all treads except the last one
            for tread_num in range(num_treads - 1):
                tread_height = riser_height * (tread_num + 1)
                tread_start_angle = tread_num * tread_angle_degrees

                print(f"\n  TREAD {tread_num + 1}: Height Z={tread_height:.1f}\", Start Angle={tread_start_angle:.1f}°")

                # Create construction arcs for this tread
                arc_center = (0.0, 0.0, tread_height)
                arc_start_rad = math.radians(tread_start_angle)
                arc_end_rad = math.radians(tread_start_angle + tread_angle_degrees)

                # Outer tread edge arc
                outer_arc = autocad_interface.create_arc(
                    arc_center, outside_radius, arc_start_rad, arc_end_rad
                )
                if outer_arc:
                    self.pickets_created.append(outer_arc)
                    construction_arcs.append(outer_arc)

                # Inner tread edge arc
                inner_arc = autocad_interface.create_arc(
                    arc_center, center_pole_radius, arc_start_rad, arc_end_rad
                )
                if inner_arc:
                    self.pickets_created.append(inner_arc)
                    construction_arcs.append(inner_arc)

                # Apply the same pattern to this tread
                tread_created_pickets = []
                for i, (template_x, template_y, relative_angle) in enumerate(best_positions_template):
                    # Calculate actual angle for this tread
                    actual_angle_deg = tread_start_angle + relative_angle

                    # Skip the shortest picket (at relative angle 0°)
                    if relative_angle == 0.0:
                        print(f"    Skipping shortest picket at relative angle {relative_angle:.1f}°")
                        continue

                    # Calculate actual position for this tread
                    actual_angle_rad = math.radians(actual_angle_deg)
                    x = picket_placement_radius * math.cos(actual_angle_rad)
                    y = picket_placement_radius * math.sin(actual_angle_rad)

                    # Create square picket at this tread level
                    half_size = picket_size / 2

                    # Calculate rotation angle (perpendicular to radial direction)
                    cos_a = math.cos(actual_angle_rad)
                    sin_a = math.sin(actual_angle_rad)

                    # Create rotated square corners (aligned with arc)
                    corner1 = (x - half_size * cos_a - half_size * (-sin_a),
                              y - half_size * sin_a - half_size * cos_a, tread_height)
                    corner2 = (x + half_size * cos_a - half_size * (-sin_a),
                              y + half_size * sin_a - half_size * cos_a, tread_height)
                    corner3 = (x + half_size * cos_a + half_size * (-sin_a),
                              y + half_size * sin_a + half_size * cos_a, tread_height)
                    corner4 = (x - half_size * cos_a + half_size * (-sin_a),
                              y - half_size * sin_a + half_size * cos_a, tread_height)

                    # Create square as closed polyline
                    square_points = [corner1, corner2, corner3, corner4, corner1]
                    square_polyline = autocad_interface.create_polyline(square_points)

                    if square_polyline:
                        self.pickets_created.append(square_polyline)
                        tread_created_pickets.append((x, y, actual_angle_deg, relative_angle))
                        self.picket_positions.append((x, y, tread_height))
                        print(f"    Picket {i+1}: {picket_size:.2f}\" square at angle {actual_angle_deg:.1f}°, Z={tread_height}\"")

                        # Removed micro-delay for performance
                    else:
                        print(f"    FAILED to create square picket {i+1}")

                total_created_pickets.extend(tread_created_pickets)

                # Removed delay for performance

            # Create vertical lines to handrail helix intersection
            print(f"\nCREATING VERTICAL LINES TO HANDRAIL:")

            # Calculate vertical lines for all created pickets
            shortest_picket_length = handrail_height_above_tread  # 36"

            for i, (x, y, actual_angle_deg, relative_angle) in enumerate(total_created_pickets):
                # Find which tread this picket belongs to
                tread_num = int(actual_angle_deg // tread_angle_degrees)

                # Calculate the picket length based on relative position within its tread
                progress_in_tread = relative_angle / tread_angle_degrees  # 0.0 to 1.0 across tread

                # Set start position for the picket.
                picket_start_z = riser_height * (tread_num + 1)

                # Check if this is the longest picket (highest relative angle in the template)
                max_relative_angle = max(pos[2] for pos in best_positions_template)
                is_longest_picket = (relative_angle == max_relative_angle)
                
                # Interpolate between shortest and tallest based on position
                # BUT don't add extra height to the longest picket - it's already too tall
                if is_longest_picket:
                    picket_length = shortest_picket_length  # No extra riser height for longest picket
                else:
                    picket_length = shortest_picket_length + (progress_in_tread * riser_height)

                # End point is start + length
                picket_end_z = picket_start_z + picket_length

                start_point = (x, y, picket_start_z)
                end_point = (x, y, picket_end_z)

                vertical_line = autocad_interface.create_line(start_point, end_point)
                if vertical_line:
                    self.pickets_created.append(vertical_line)
                    print(f"  Line {i+1}: length {picket_length:.1f}\" "
                          f"(Z={picket_start_z:.1f}\" to Z={picket_end_z:.1f}\")")

                    # Removed micro-delay for performance

            print(f"\nVERTICAL PICKET CREATION COMPLETE:")
            print(f"  Total entities: {len(self.pickets_created)}")
            print(f"  - {len(construction_arcs)} construction arcs")
            print(f"  - {len(total_created_pickets)} squares")
            print(f"  - {len(total_created_pickets)} vertical lines")
            print(f"  IBC compliant edge spacing: {best_edge_spacing:.2f}\"")

            # Delete construction arcs
            print(f"\nDELETING CONSTRUCTION ARCS:")
            deleted_count = 0
            for arc in construction_arcs:
                try:
                    if hasattr(arc, "Delete"):
                        arc.Delete()
                        self.pickets_created.remove(arc)
                        deleted_count += 1
                    elif not hasattr(autocad_interface, "model_space"):
                        # This is a mock interface, safe to access entities
                        try:
                            if hasattr(autocad_interface, "entities") and arc in autocad_interface.entities:  # type: ignore
                                autocad_interface.entities.remove(arc)  # type: ignore
                                if arc in self.pickets_created:
                                    self.pickets_created.remove(arc)
                                    deleted_count += 1
                        except (AttributeError, ValueError):
                            # entities attribute doesn't exist or arc not in list, skip
                            pass
                except Exception as e:
                    print(f"  Warning: Failed to delete construction arc: {e}")

            print(f"  Deleted {deleted_count} construction arcs")

            return True

        except Exception as e:
            print(f"Error generating vertical pickets: {str(e)}")
            self.last_error = str(e)
            return False

    def _generate_vertical_pickets_midlanding(
        self,
        autocad_interface: AutoCADInterface,
        config: Dict[str, Any],
        center_pole_radius: float,
        outside_radius: float,
        outside_dia: float,
        overall_height: float,
        total_rotation: float,
        is_clockwise: bool,
        picket_diameter: float,
        material: str,
        mid_landing_position: int,
        tread_angle: float,
        riser_height: float,
    ) -> bool:
        """
        Generate vertical pickets for stairs with mid-landing.
        Creates pickets in three distinct sections:
        1. Lower section: Normal pickets stopping at mid-landing
        2. Mid-landing section: Follows normal tread rules with 90° arc
        3. Upper section: Normal pickets from first tread above mid-landing to top
        Uses existing continuous logic patterns for simplicity.
        """
        try:
            # Get handrail configuration
            handrail_config = config.get("handrail_configuration", {})
            handrail_diameter = handrail_config.get("diameter", 1.5)
            handrail_height_above_tread = handrail_config.get("height_above_tread", 36.0)

            print("VERTICAL PICKET IMPLEMENTATION - THREE-SECTION MID-LANDING")
            print(f"  Outside diameter: {outside_radius * 2:.1f}\" (radius: {outside_radius:.1f}\")")
            print(f"  Handrail diameter: {handrail_diameter}\"")
            print(f"  Picket diameter: {picket_diameter}\"")
            print(f"  Mid-landing position: {mid_landing_position}")
            print(f"  Tread angle: {tread_angle:.1f}° (from orchestrator)")
            print(f"  Riser height: {riser_height:.1f}\" (from orchestrator)")
            print("  IBC Requirement: Edge-to-edge spacing <= 4.0\"")

            # Calculate mid-landing elevation - SIMPLE multiplication!
            mid_landing_elevation = mid_landing_position * riser_height
            print(f"  Mid-landing elevation: {mid_landing_elevation:.1f}\"")

            # Calculate picket placement radius (same as handrail)
            picket_placement_radius = (outside_dia - handrail_diameter) / 2

            print(f"\nPICKET POSITIONING:")
            print(f"  Handrail radius: {picket_placement_radius:.2f}\"")
            print(f"  Pickets positioned directly under handrail center")

            # Find optimal picket division using IBC compliance (same as continuous logic)
            print(f"\nOPTIMIZING PICKET SPACING:")
            best_divisions = None
            best_edge_spacing = 0.0
            best_positions_template = []

            # Use relative positions (0° to tread_angle_degrees)
            arc_start_angle = 0.0
            arc_end_angle = tread_angle

            for num_divisions in range(2, 21):
                positions = []
                if num_divisions == 1:
                    # Single picket at middle
                    angle_deg = (arc_start_angle + arc_end_angle) / 2
                    angle_rad = math.radians(angle_deg)
                    x = picket_placement_radius * math.cos(angle_rad)
                    y = picket_placement_radius * math.sin(angle_rad)
                    positions.append((x, y, angle_deg))
                else:
                    # Multiple pickets evenly spaced
                    angular_step = tread_angle / (num_divisions - 1)
                    for i in range(num_divisions):
                        angle_deg = arc_start_angle + (i * angular_step)
                        angle_rad = math.radians(angle_deg)
                        x = picket_placement_radius * math.cos(angle_rad)
                        y = picket_placement_radius * math.sin(angle_rad)
                        positions.append((x, y, angle_deg))

                # Calculate spacing between adjacent pickets
                if len(positions) < 2:
                    max_edge_spacing = 999  # Single picket, no spacing issue
                else:
                    center_spacings = []
                    for i in range(len(positions) - 1):
                        pos1, pos2 = positions[i], positions[i + 1]
                        dx, dy = pos2[0] - pos1[0], pos2[1] - pos1[1]
                        center_distance = math.sqrt(dx*dx + dy*dy)
                        center_spacings.append(center_distance)

                    # Convert to edge-to-edge spacing
                    edge_spacings = [c - picket_diameter for c in center_spacings]
                    max_edge_spacing = max(edge_spacings) if edge_spacings else 0

                is_compliant = max_edge_spacing <= 4.0
                print(f"  {num_divisions} divisions: edge spacing = {max_edge_spacing:.2f}\" "
                      f"{'COMPLIANT' if is_compliant else 'TOO LARGE'}")

                # Choose largest compliant spacing for efficiency
                if is_compliant and max_edge_spacing > best_edge_spacing:
                    best_divisions = num_divisions
                    best_edge_spacing = max_edge_spacing
                    best_positions_template = positions

            if best_divisions is None:
                print("  ERROR: No compliant division found")
                return False

            print(f"\nOPTIMAL SOLUTION:")
            print(f"  Divisions: {best_divisions}")
            print(f"  Edge spacing: {best_edge_spacing:.2f}\" (max allowed: 4.0\")")
            print(f"  Picket count per tread: {len(best_positions_template)}")

            # Create pickets in three distinct sections
            print(f"\nCREATING PICKETS IN THREE SECTIONS:")
            picket_size = picket_diameter
            total_created_pickets = []
            construction_arcs = []

            # Calculate total number of treads (including mid-landing)
            total_treads = math.ceil(overall_height / riser_height)

            print(f"  Total treads: {total_treads}")
            print(f"  Mid-landing at tread position: {mid_landing_position}")

            # SECTION 1: Lower section - Normal pickets stopping at mid-landing
            print(f"\nSECTION 1: Lower section (treads 1 to {mid_landing_position-1})")
            for tread_num in range(1, mid_landing_position):
                tread_height = riser_height * tread_num
                tread_start_angle = (tread_num - 1) * tread_angle

                print(f"    TREAD {tread_num}: Height Z={tread_height:.1f}\", Start Angle={tread_start_angle:.1f}°")

                # Create pickets for this tread using the optimized pattern
                success = self._create_pickets_on_tread(
                    autocad_interface, best_positions_template, tread_start_angle,
                    tread_height, picket_placement_radius, picket_size, total_created_pickets,
                    construction_arcs, tread_angle, riser_height, handrail_height_above_tread
                )
                if not success:
                    return False

            # SECTION 2: Mid-landing section - Normal tread rules with 90° arc
            print(f"\nSECTION 2: Mid-landing section (90° tread at position {mid_landing_position})")
            mid_landing_height = mid_landing_elevation
            mid_landing_start_angle = (mid_landing_position - 1) * tread_angle

            # Calculate optimal pickets specifically for 90° mid-landing arc
            print(f"    Optimizing mid-landing picket spacing for 90° arc...")
            mid_landing_divisions = self._calculate_optimal_divisions_for_arc(
                picket_placement_radius, picket_diameter, 90.0
            )
            print(f"    Mid-landing using {mid_landing_divisions} pickets for 90° arc")

            # Create mid-landing specific positions (90° arc)
            mid_landing_positions = self._create_mid_landing_positions(
                picket_placement_radius, mid_landing_start_angle, mid_landing_divisions
            )

            print(f"    Mid-landing: Height Z={mid_landing_height:.1f}\", Start Angle={mid_landing_start_angle:.1f}°, Arc=90°")

            success = self._create_pickets_on_tread(
                autocad_interface, mid_landing_positions, mid_landing_start_angle,
                mid_landing_height, picket_placement_radius, picket_size, total_created_pickets,
                construction_arcs, 90.0, riser_height, handrail_height_above_tread
            )
            if not success:
                return False

            # SECTION 3: Upper section - Normal pickets from first tread above mid-landing
            print(f"\nSECTION 3: Upper section (treads {mid_landing_position+1} to {total_treads})")
            for tread_num in range(mid_landing_position + 1, total_treads):
                tread_height = riser_height * tread_num

                # Adjust angle for 90° mid-landing span
                treads_before_landing = mid_landing_position - 1
                angle_before_landing = treads_before_landing * tread_angle
                landing_span = 90.0  # Mid-landing is always 90°
                angle_after_landing = (tread_num - mid_landing_position - 1) * tread_angle
                tread_start_angle = angle_before_landing + landing_span + angle_after_landing

                print(f"    TREAD {tread_num}: Height Z={tread_height:.1f}\", Start Angle={tread_start_angle:.1f}°")

                # Create pickets for this tread using the optimized pattern
                success = self._create_pickets_on_tread(
                    autocad_interface, best_positions_template, tread_start_angle,
                    tread_height, picket_placement_radius, picket_size, total_created_pickets,
                    construction_arcs, tread_angle, riser_height, handrail_height_above_tread
                )
                if not success:
                    return False

            print(f"\nTHREE-SECTION PICKET GENERATION COMPLETE:")
            print(f"  Total entities: {len(self.pickets_created)}")
            print(f"  - {len(construction_arcs)} construction arcs")
            print(f"  - {len(total_created_pickets)} squares")
            print(f"  - {len(total_created_pickets)} vertical lines")
            print(f"  IBC compliant edge spacing: {best_edge_spacing:.2f}\"")

            # Delete construction arcs
            print(f"\nDELETING CONSTRUCTION ARCS:")
            deleted_count = 0
            for arc in construction_arcs:
                try:
                    if hasattr(arc, "Delete"):
                        arc.Delete()
                        self.pickets_created.remove(arc)
                        deleted_count += 1
                    elif not hasattr(autocad_interface, "model_space"):
                        # This is a mock interface, safe to access entities
                        try:
                            if hasattr(autocad_interface, "entities") and arc in autocad_interface.entities:  # type: ignore
                                autocad_interface.entities.remove(arc)  # type: ignore
                                if arc in self.pickets_created:
                                    self.pickets_created.remove(arc)
                                    deleted_count += 1
                        except (AttributeError, ValueError):
                            # entities attribute doesn't exist or arc not in list, skip
                            pass
                except Exception as e:
                    print(f"  Warning: Failed to delete construction arc: {e}")

            print(f"  Deleted {deleted_count} construction arcs")

            return True

        except Exception as e:
            print(f"Error generating three-section mid-landing pickets: {str(e)}")
            self.last_error = str(e)
            return False

    def _create_mid_landing_positions(self, picket_placement_radius: float, start_angle: float, num_divisions: int) -> List[tuple]:
        """Create picket positions for mid-landing (90° arc)."""
        positions = []
        mid_landing_arc = 90.0  # Mid-landing is always 90°

        if num_divisions == 1:
            # Single picket at middle of 90° arc
            angle_deg = start_angle + mid_landing_arc / 2
            angle_rad = math.radians(angle_deg)
            x = picket_placement_radius * math.cos(angle_rad)
            y = picket_placement_radius * math.sin(angle_rad)
            positions.append((x, y, 45.0))  # 45° relative to start
        else:
            # Multiple pickets evenly spaced across 90° arc
            angular_step = mid_landing_arc / (num_divisions - 1)
            for i in range(num_divisions):
                relative_angle = i * angular_step
                angle_deg = start_angle + relative_angle
                angle_rad = math.radians(angle_deg)
                x = picket_placement_radius * math.cos(angle_rad)
                y = picket_placement_radius * math.sin(angle_rad)
                positions.append((x, y, relative_angle))

        return positions

    def _create_pickets_on_tread(
        self,
        autocad_interface: AutoCADInterface,
        positions_template: List[tuple],
        tread_start_angle: float,
        tread_height: float,
        picket_placement_radius: float,
        picket_size: float,
        total_created_pickets: List,
        construction_arcs: List,
        tread_angle: float,
        riser_height: float,
        handrail_height_above_tread: float,
    ) -> bool:
        """Create pickets on a single tread using the provided position template."""
        try:
            # Create construction arcs for this tread
            arc_center = (0.0, 0.0, tread_height)
            arc_start_rad = math.radians(tread_start_angle)
            arc_end_rad = math.radians(tread_start_angle + tread_angle)

            # Outer tread edge arc
            outer_arc = autocad_interface.create_arc(arc_center, picket_placement_radius + 1.0, arc_start_rad, arc_end_rad)
            if outer_arc:
                self.pickets_created.append(outer_arc)
                construction_arcs.append(outer_arc)

            # Inner tread edge arc
            inner_arc = autocad_interface.create_arc(arc_center, picket_placement_radius - 1.0, arc_start_rad, arc_end_rad)
            if inner_arc:
                self.pickets_created.append(inner_arc)
                construction_arcs.append(inner_arc)

            # Create pickets using the template
            tread_created_pickets = []
            for i, (template_x, template_y, relative_angle) in enumerate(positions_template):
                # Calculate actual angle for this tread
                actual_angle_deg = tread_start_angle + relative_angle

                # Skip the shortest picket (at relative angle 0°)
                if relative_angle == 0.0:
                    print(f"      Skipping shortest picket at relative angle {relative_angle:.1f}°")
                    continue

                # Calculate actual position for this tread
                actual_angle_rad = math.radians(actual_angle_deg)
                x = picket_placement_radius * math.cos(actual_angle_rad)
                y = picket_placement_radius * math.sin(actual_angle_rad)

                # Create square picket at this tread level
                half_size = picket_size / 2

                # Calculate rotation angle (perpendicular to radial direction)
                cos_a = math.cos(actual_angle_rad)
                sin_a = math.sin(actual_angle_rad)

                # Create rotated square corners (aligned with arc)
                corner1 = (x - half_size * cos_a - half_size * (-sin_a),
                          y - half_size * sin_a - half_size * cos_a, tread_height)
                corner2 = (x + half_size * cos_a - half_size * (-sin_a),
                          y + half_size * sin_a - half_size * cos_a, tread_height)
                corner3 = (x + half_size * cos_a + half_size * (-sin_a),
                          y + half_size * sin_a + half_size * cos_a, tread_height)
                corner4 = (x - half_size * cos_a + half_size * (-sin_a),
                          y - half_size * sin_a + half_size * cos_a, tread_height)

                # Create square as closed polyline
                square_points = [corner1, corner2, corner3, corner4, corner1]
                square_polyline = autocad_interface.create_polyline(square_points)

                if square_polyline:
                    self.pickets_created.append(square_polyline)
                    tread_created_pickets.append((x, y, actual_angle_deg, relative_angle))
                    self.picket_positions.append((x, y, tread_height))
                    print(f"      Picket {i+1}: {picket_size:.2f}\" square at angle {actual_angle_deg:.1f}°, Z={tread_height}\"")
                else:
                    print(f"      FAILED to create square picket {i+1}")
                    return False

            # Create vertical lines for this tread's pickets
            shortest_picket_length = handrail_height_above_tread  # 36"

            for i, (x, y, actual_angle_deg, relative_angle) in enumerate(tread_created_pickets):
                # Calculate the picket length based on relative position within its tread
                progress_in_tread = relative_angle / tread_angle  # 0.0 to 1.0 across tread

                picket_start_z = tread_height
                # Interpolate for standard treads, use fixed length for mid-landing
                if tread_angle == 90.0:  # Mid-landing tread is a 90-degree arc
                    picket_length = shortest_picket_length
                else:  # Standard tread
                    picket_length = shortest_picket_length + (progress_in_tread * riser_height)

                # End point is start + length
                picket_end_z = picket_start_z + picket_length

                start_point = (x, y, picket_start_z)
                end_point = (x, y, picket_end_z)

                vertical_line = autocad_interface.create_line(start_point, end_point)
                if vertical_line:
                    self.pickets_created.append(vertical_line)
                    print(f"      Line {i+1}: length {picket_length:.1f}\" "
                          f"(Z={picket_start_z:.1f}\" to Z={picket_end_z:.1f}\")")
                else:
                    print(f"      FAILED to create vertical line {i+1}")
                    return False

            total_created_pickets.extend(tread_created_pickets)
            return True

        except Exception as e:
            print(f"Error creating pickets on tread: {str(e)}")
            return False

    def _calculate_optimal_divisions_for_arc(self, picket_placement_radius: float, picket_diameter: float, arc_degrees: float) -> int:
        """
        Calculate optimal number of picket divisions for a given arc to maintain IBC compliance.
        Returns the number of pickets that provides the largest compliant edge-to-edge spacing.
        """
        best_divisions = 2  # Minimum 2 pickets
        best_edge_spacing = 0.0

        # Test different numbers of divisions
        for num_divisions in range(2, 21):  # Same range as main optimization
            positions = []

            if num_divisions == 1:
                # Single picket at middle
                angle_deg = arc_degrees / 2
                angle_rad = math.radians(angle_deg)
                x = picket_placement_radius * math.cos(angle_rad)
                y = picket_placement_radius * math.sin(angle_rad)
                positions.append((x, y, angle_deg))
            else:
                # Multiple pickets evenly spaced across the arc
                angular_step = arc_degrees / (num_divisions - 1)
                for i in range(num_divisions):
                    angle_deg = i * angular_step
                    angle_rad = math.radians(angle_deg)
                    x = picket_placement_radius * math.cos(angle_rad)
                    y = picket_placement_radius * math.sin(angle_rad)
                    positions.append((x, y, angle_deg))

            # Calculate spacing between adjacent pickets
            if len(positions) < 2:
                max_edge_spacing = 999  # Single picket, no spacing issue
            else:
                center_spacings = []
                for i in range(len(positions) - 1):
                    pos1, pos2 = positions[i], positions[i + 1]
                    dx, dy = pos2[0] - pos1[0], pos2[1] - pos1[1]
                    center_distance = math.sqrt(dx*dx + dy*dy)
                    center_spacings.append(center_distance)

                # Convert to edge-to-edge spacing
                edge_spacings = [c - picket_diameter for c in center_spacings]
                max_edge_spacing = max(edge_spacings) if edge_spacings else 0

            # Check if compliant and better than current best
            is_compliant = max_edge_spacing <= 4.0
            if is_compliant and max_edge_spacing > best_edge_spacing:
                best_divisions = num_divisions
                best_edge_spacing = max_edge_spacing

        return best_divisions

    def get_status(self) -> Dict[str, Any]:
        """Get current component status."""
        status = super().get_status()
        status.update({
            "pickets_created": self.picket_count,
            "picket_positions": len(self.picket_positions),
        })
        return status

    def _calculate_edge_to_edge_spacing(self, center_distance: float, picket_diameter: float) -> float:
        """Calculate edge-to-edge spacing for IBC compliance validation."""
        return center_distance - picket_diameter