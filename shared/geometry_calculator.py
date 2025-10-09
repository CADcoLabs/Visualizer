import math
from typing import List, Tuple, Dict, Any

class SpiralStairGeometry:
    """Pure mathematical calculations for spiral stair components."""

    @staticmethod
    def calculate_helix_points(
        radius: float,
        height: float,
        total_rotation_degrees: float,
        steps: int = 100
    ) -> List[Tuple[float, float, float]]:
        """
        Calculate 3D points along a helix path.

        Args:
            radius: Helix radius in inches
            height: Total helix height in inches
            total_rotation_degrees: Total rotation (e.g., 450 for 1.25 turns)
            steps: Number of points to calculate (more = smoother)

        Returns:
            List of (x, y, z) tuples representing helix points

        Example:
            >>> points = SpiralStairGeometry.calculate_helix_points(
            ...     radius=35.625, height=180.0, total_rotation_degrees=450.0, steps=100
            ... )
            >>> len(points)
            100
            >>> points[0]  # Start point
            (35.625, 0.0, 0.0)
        """
        points = []
        total_rotation_radians = math.radians(total_rotation_degrees)

        # Use steps-1 to ensure the loop includes the last point when t=1.0
        if steps <= 1:
            steps = 2

        for i in range(steps):
            t = i / (steps - 1)  # Parameter from 0 to 1
            angle = total_rotation_radians * t
            z = height * t
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            points.append((x, y, z))

        return points

    @staticmethod
    def calculate_tread_positions(
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Calculate position and rotation for each tread.

        Args:
            config: A dictionary containing stair parameters.

        Returns:
            A list of dictionaries, where each dictionary represents a tread.
        """
        basic_params = config.get("basic_parameters", {})

        # Extract basic parameters
        overall_height = basic_params.get("overall_height", 0)
        total_rotation = basic_params.get("total_rotation", 0)
        is_clockwise = basic_params.get("is_clockwise", True)

        # Calculate derived parameters
        num_treads = SpiralStairGeometry._calculate_num_treads(overall_height)
        if num_treads == 0:
            return []
        riser_height = overall_height / num_treads

        mid_landing_index = SpiralStairGeometry._calculate_mid_landing_index(
            basic_params, num_treads, overall_height
        )

        if mid_landing_index >= 0:
            tread_angle_deg = (total_rotation - 90) / (num_treads - 2) if num_treads > 2 else 0
        else:
            tread_angle_deg = total_rotation / (num_treads - 1) if num_treads > 1 else 0

        tread_positions = []
        direction = 1 if is_clockwise else -1
        current_angle_deg = 0.0

        for i in range(num_treads):
            # The last "tread" is the landing platform, so we don't draw it here.
            if i == num_treads - 1:
                continue

            z_pos = riser_height * (i + 1)

            start_angle_deg = current_angle_deg
            
            if i == mid_landing_index:
                end_angle_deg = start_angle_deg + (direction * 90.0)
                is_mid_landing = True
            else:
                end_angle_deg = start_angle_deg + (direction * tread_angle_deg)
                is_mid_landing = False

            tread_positions.append({
                "index": i,
                "z_position": z_pos,
                "start_angle_deg": start_angle_deg,
                "end_angle_deg": end_angle_deg,
                "is_mid_landing": is_mid_landing,
                "riser_height": riser_height,
                "tread_angle_deg": tread_angle_deg if not is_mid_landing else 90.0
            })
            
            current_angle_deg = end_angle_deg

        return tread_positions

    @staticmethod
    def calculate_vertical_picket_spacing(
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate optimal vertical picket spacing per IBC 4-inch sphere rule."""
        basic_params = config.get("basic_parameters", {})
        handrail_config = config.get("handrail_configuration", {})
        vertical_config = config.get("vertical_picket_configuration", {})

        # Get parameters
        outside_dia = basic_params.get("outside_diameter", 0)
        total_rotation = basic_params.get("total_rotation", 0)
        overall_height = basic_params.get("overall_height", 0)
        handrail_diameter = handrail_config.get("diameter", 1.5)
        picket_diameter = vertical_config.get("diameter", 0.75)

        if outside_dia == 0 or total_rotation == 0 or overall_height == 0:
            return {"error": "Basic parameters are missing or zero."}

        num_treads = SpiralStairGeometry._calculate_num_treads(overall_height)
        if num_treads <= 1:
            return {"error": "Invalid number of treads calculated."}
        
        tread_angle_degrees = total_rotation / (num_treads - 1)

        picket_placement_radius = (outside_dia - handrail_diameter) / 2

        best_divisions = None
        best_edge_spacing = 0.0
        best_positions_template = []

        for num_divisions in range(2, 21):
            positions = []
            angular_step = tread_angle_degrees / (num_divisions - 1)
            for i in range(num_divisions):
                angle_deg = i * angular_step
                angle_rad = math.radians(angle_deg)
                x = picket_placement_radius * math.cos(angle_rad)
                y = picket_placement_radius * math.sin(angle_rad)
                positions.append({"x": x, "y": y, "angle_deg": angle_deg})

            center_spacings = []
            for i in range(len(positions) - 1):
                pos1, pos2 = positions[i], positions[i + 1]
                dx, dy = pos2["x"] - pos1["x"], pos2["y"] - pos1["y"]
                center_distance = math.sqrt(dx*dx + dy*dy)
                center_spacings.append(center_distance)

            edge_spacings = [c - picket_diameter for c in center_spacings]
            max_edge_spacing = max(edge_spacings) if edge_spacings else 0

            is_compliant = max_edge_spacing <= IBCCompliance.MAX_PICKET_GAP

            if is_compliant and max_edge_spacing > best_edge_spacing:
                best_divisions = num_divisions
                best_edge_spacing = max_edge_spacing
                best_positions_template = positions

        if best_divisions is None:
            return {"error": "No compliant picket spacing found for the given parameters."}

        return {
            "optimal_divisions": best_divisions,
            "edge_to_edge_spacing": best_edge_spacing,
            "picket_template_positions": best_positions_template,
            "picket_count_per_tread": len(best_positions_template)
        }

    @staticmethod
    def _calculate_num_treads(overall_height: float) -> int:
        """Calculates the number of treads based on a maximum riser height."""
        if overall_height <= 0:
            return 0
        # As per IBC 2021, max riser height is 9.5 inches for spiral stairs.
        return math.ceil(overall_height / 9.5)

    @staticmethod
    def _calculate_mid_landing_index(
        basic_params: Dict[str, Any], 
        num_treads: int, 
        overall_height: float
    ) -> int:
        """Determines the index of the mid-landing tread, if applicable."""
        mid_landing_enabled = basic_params.get("mid_landing_enabled", False)
        mid_landing_tread_index = basic_params.get("mid_landing_tread_index", -1)

        if mid_landing_enabled and mid_landing_tread_index >= 0:
            if 0 <= mid_landing_tread_index < num_treads:
                return mid_landing_tread_index
        
        # IRC R311.7.3 requires a landing for stairs taller than 147 inches (12' 3").
        # The reference code uses 151", which might account for other factors.
        # We will stick to the logic in the reference code.
        if overall_height > 151 and not mid_landing_enabled:
            # In a real scenario, this should probably force a landing or warn loudly.
            # For pure calculation, we just report that no landing is specified.
            pass

        return -1


    @staticmethod
    def calculate_landing_arc_points(
        radius: float,
        arc_angle_degrees: float,
        steps: int = 20
    ) -> List[Tuple[float, float]]:
        """Calculate 2D points along an arc (for landing platform outline)."""
        points = []
        arc_angle_radians = math.radians(arc_angle_degrees)

        if steps <= 1:
            steps = 2

        for i in range(steps):
            t = i / (steps - 1)
            angle = arc_angle_radians * t
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            points.append((x, y))
        
        return points


class IBCCompliance:
    """IBC building code compliance calculations."""

    # IBC 2021 code requirements
    MAX_PICKET_GAP = 4.0  # inches (4-inch sphere rule)
    MIN_TREAD_DEPTH = 6.75  # inches
    MAX_RISER_HEIGHT = 9.5  # inches
    MIN_HEADROOM = 80.0  # inches

    @staticmethod
    def check_picket_spacing(spacing: float) -> Tuple[bool, str]:
        """Check if picket spacing meets IBC requirements."""
        if spacing > IBCCompliance.MAX_PICKET_GAP:
            return False, f"Picket spacing {spacing:.2f}\" exceeds IBC maximum of {IBCCompliance.MAX_PICKET_GAP}\"."
        return True, f"Picket spacing {spacing:.2f}\" is compliant."

    @staticmethod
    def check_tread_depth(depth: float) -> Tuple[bool, str]:
        """Check if tread depth meets IBC requirements."""
        if depth < IBCCompliance.MIN_TREAD_DEPTH:
            return False, f"Tread depth {depth:.2f}\" is less than IBC minimum of {IBCCompliance.MIN_TREAD_DEPTH}\"."
        return True, f"Tread depth {depth:.2f}\" is compliant."

    @staticmethod
    def check_riser_height(height: float) -> Tuple[bool, str]:
        """Check if riser height meets IBC requirements."""
        if height > IBCCompliance.MAX_RISER_HEIGHT:
            return False, f"Riser height {height:.2f}\" exceeds IBC maximum of {IBCCompliance.MAX_RISER_HEIGHT}\"."
        return True, f"Riser height {height:.2f}\" is compliant."
