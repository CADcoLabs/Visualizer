import pytest
import math
from shared.geometry_calculator import SpiralStairGeometry, IBCCompliance

# Sample configuration for testing
@pytest.fixture
def sample_config():
    return {
        "basic_parameters": {
            "outside_diameter": 72.0,
            "overall_height": 120.0,
            "total_rotation": 360.0,
            "is_clockwise": True,
            "center_pole_diameter": 4.0,
        },
        "handrail_configuration": {
            "diameter": 1.5
        },
        "vertical_picket_configuration": {
            "diameter": 0.75
        }
    }

class TestHelixCalculations:
    """Test helix point calculations."""

    def test_helix_basic(self):
        """Test basic helix generation."""
        points = SpiralStairGeometry.calculate_helix_points(
            radius=36.0,
            height=120.0,
            total_rotation_degrees=360.0,
            steps=101
        )
        assert len(points) == 101
        assert points[0] == pytest.approx((36.0, 0.0, 0.0), abs=1e-6)
        assert points[-1] == pytest.approx((36.0, 0.0, 120.0), abs=1e-6)
        # Check a mid-point
        mid_point = points[50]
        assert mid_point[0] == pytest.approx(36.0 * math.cos(math.pi), abs=1e-6)
        assert mid_point[1] == pytest.approx(36.0 * math.sin(math.pi), abs=1e-6)
        assert mid_point[2] == pytest.approx(60.0, abs=1e-6)

    def test_helix_multiple_turns(self):
        """Test helix with multiple turns."""
        points = SpiralStairGeometry.calculate_helix_points(
            radius=30.0,
            height=100.0,
            total_rotation_degrees=720.0, # Two full turns
            steps=201
        )
        assert len(points) == 201
        assert points[0] == pytest.approx((30.0, 0.0, 0.0), abs=1e-6)
        # After one turn (100 steps)
        assert points[100][2] == pytest.approx(50.0, abs=1e-6)
        # End point
        assert points[-1] == pytest.approx((30.0, 0.0, 100.0), abs=1e-6)

class TestTreadPositions:
    """Test tread position calculations."""

    def test_tread_count(self, sample_config):
        """Test correct number of treads."""
        positions = SpiralStairGeometry.calculate_tread_positions(sample_config)
        # 120 / 9.5 = 12.63 -> ceil(13) treads. We draw 12, last is landing.
        assert len(positions) == 12

    def test_tread_rotation(self, sample_config):
        """Test tread angular spacing."""
        positions = SpiralStairGeometry.calculate_tread_positions(sample_config)
        # 13 treads -> 12 gaps. 360 / 12 = 30 degrees per tread
        expected_angle = 360.0 / 12.0
        assert positions[0]["tread_angle_deg"] == pytest.approx(expected_angle)
        # Check cumulative angle
        assert positions[1]["start_angle_deg"] == pytest.approx(expected_angle)
        assert positions[1]["end_angle_deg"] == pytest.approx(expected_angle * 2)

class TestVerticalPicketSpacing:
    """Test vertical picket spacing calculations."""

    def test_picket_spacing_calculation(self, sample_config):
        """Test the picket spacing optimizer."""
        result = SpiralStairGeometry.calculate_vertical_picket_spacing(sample_config)
        assert "optimal_divisions" in result
        assert "edge_to_edge_spacing" in result
        assert result["edge_to_edge_spacing"] <= IBCCompliance.MAX_PICKET_GAP
        assert result["edge_to_edge_spacing"] > 0

class TestLandingArcPoints:
    """Test landing arc point calculations."""

    def test_landing_arc_basic(self):
        """Test basic arc generation."""
        points = SpiralStairGeometry.calculate_landing_arc_points(
            radius=50.0,
            arc_angle_degrees=90.0,
            steps=21
        )
        assert len(points) == 21
        assert points[0] == pytest.approx((50.0, 0.0), abs=1e-6)
        assert points[-1] == pytest.approx((0.0, 50.0), abs=1e-6)

class TestIBCCompliance:
    """Test IBC compliance checks."""

    def test_picket_spacing_compliant(self):
        """Test compliant picket spacing."""
        is_compliant, msg = IBCCompliance.check_picket_spacing(3.99)
        assert is_compliant is True

    def test_picket_spacing_noncompliant(self):
        """Test non-compliant picket spacing."""
        is_compliant, msg = IBCCompliance.check_picket_spacing(4.01)
        assert is_compliant is False

    def test_tread_depth_compliant(self):
        """Test compliant tread depth."""
        is_compliant, msg = IBCCompliance.check_tread_depth(7.0)
        assert is_compliant is True

    def test_tread_depth_noncompliant(self):
        """Test non-compliant tread depth."""
        is_compliant, msg = IBCCompliance.check_tread_depth(6.74)
        assert is_compliant is False

    def test_riser_height_compliant(self):
        """Test compliant riser height."""
        is_compliant, msg = IBCCompliance.check_riser_height(9.5)
        assert is_compliant is True

    def test_riser_height_noncompliant(self):
        """Test non-compliant riser height."""
        is_compliant, msg = IBCCompliance.check_riser_height(9.51)
        assert is_compliant is False
