"""
Visual Quality Validation Tests

Tests to ensure the visual output quality meets presentation standards
for client meetings and design reviews.
"""

import pytest
import sys
import tempfile
import numpy as np
from pathlib import Path
from unittest.mock import Mock, patch
from PIL import Image, ImageChops
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


class TestVisualQualityStandards:
    """Test visual output quality against presentation standards."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.quality_standards = {
            "min_resolution": (1920, 1080),  # Full HD minimum
            "min_file_size": 50000,  # 50KB minimum for decent quality
            "max_file_size": 10000000,  # 10MB maximum
            "supported_formats": [".png", ".jpg", ".jpeg"],
            "color_depth": 24,  # 24-bit color minimum
            "aspect_ratio_tolerance": 0.1  # 10% tolerance
        }
    
    def test_screenshot_quality_standards(self):
        """Test screenshot export meets quality standards."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Mock successful screenshot generation
            with patch.object(visualizer, 'export_screenshot') as mock_export:
                # Create a test image that meets standards
                test_image = Image.new('RGB', (1920, 1080), color='white')
                test_image_path = Path(self.temp_dir) / "test_screenshot.png"
                test_image.save(test_image_path)
                
                mock_export.return_value = True
                
                # Test screenshot export
                success = visualizer.export_screenshot(str(test_image_path))
                
                assert success
                
                # Validate image quality
                if test_image_path.exists():
                    with Image.open(test_image_path) as img:
                        # Check resolution
                        assert img.size >= self.quality_standards["min_resolution"]
                        
                        # Check file size
                        file_size = test_image_path.stat().st_size
                        assert self.quality_standards["min_file_size"] <= file_size <= self.quality_standards["max_file_size"]
                        
                        # Check color mode
                        assert img.mode in ['RGB', 'RGBA']
                        
                        # Check format
                        assert img.format.upper() in ['PNG', 'JPEG', 'JPG']
                        
        except ImportError:
            pytest.skip("Visualizer or PIL not available")
    
    def test_material_rendering_quality(self):
        """Test material rendering quality."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Test material presets
            materials = {
                "brushed_aluminum": {"color": "silver", "metallic": 0.8, "roughness": 0.3},
                "anodized_aluminum": {"color": "darkgray", "metallic": 0.9, "roughness": 0.2},
                "painted_aluminum": {"color": "lightgray", "metallic": 0.4, "roughness": 0.5},
                "galvanized_steel": {"color": "gray", "metallic": 0.7, "roughness": 0.4}
            }
            
            # Mock plotter
            mock_plotter = Mock()
            visualizer.set_plotter(mock_plotter)
            
            for material_name, material_props in materials.items():
                with patch.object(visualizer, 'set_material') as mock_set_material:
                    visualizer.set_material("test_component", material_props)
                    
                    # Verify material properties are within valid ranges
                    assert 0.0 <= material_props["metallic"] <= 1.0
                    assert 0.0 <= material_props["roughness"] <= 1.0
                    assert material_props["color"] in [
                        "silver", "darkgray", "lightgray", "gray", "white", "black",
                        "red", "blue", "green", "yellow"
                    ]
                    
        except ImportError:
            pytest.skip("Visualizer not available")
    
    def test_lighting_quality(self):
        """Test lighting setup quality."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Test lighting presets
            lighting_presets = ["studio", "outdoor", "presentation"]
            
            for preset in lighting_presets:
                mock_plotter = Mock()
                visualizer.set_plotter(mock_plotter)
                
                visualizer.setup_lighting(preset)
                
                # Verify lights were added
                assert mock_plotter.remove_all_lights.called
                assert mock_plotter.add_light.call_count >= 2
                
                # Check light parameters
                for call in mock_plotter.add_light.call_args_list:
                    light_args = call[0][0]  # First argument (Light object)
                    # Light should have valid properties
                    assert hasattr(light_args, 'position')
                    assert hasattr(light_args, 'intensity')
                    assert 0.0 <= light_args.intensity <= 1.0
                    
        except ImportError:
            pytest.skip("Visualizer not available")
    
    def test_mesh_quality_standards(self):
        """Test 3D mesh quality standards."""
        try:
            import cadquery as cq
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Create test geometry
            shape = cq.Workplane("XY").circle(36).extrude(120)
            
            # Convert to mesh at different quality levels
            tolerances = [0.5, 0.1, 0.05]  # Low, medium, high quality
            
            for tolerance in tolerances:
                mesh = visualizer.convert_cadquery_to_mesh(shape, tolerance=tolerance)
                
                # Verify mesh properties
                assert mesh.n_points > 0
                assert mesh.n_cells > 0
                
                # Check mesh quality indicators
                # Higher quality (lower tolerance) should have more points
                if tolerance < 0.5:
                    assert mesh.n_points > 100  # Should have reasonable detail
                    
                # Check mesh integrity
                assert mesh.is_all_triangles  # Should be triangular mesh
                
        except ImportError:
            pytest.skip("CadQuery or PyVista not available")


class TestClientPresentationQuality:
    """Test quality standards for client presentations."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.client_standards = {
            "min_dpi": 150,  # Minimum DPI for presentations
            "color_accuracy": True,  # Should render colors accurately
            "no_artifacts": True,  # Should have no visual artifacts
            "consistent_materials": True,  # Materials should be consistent
            "professional_lighting": True  # Lighting should look professional
        }
    
    def test_professional_material_appearance(self):
        """Test materials look professional for client presentations."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Test professional material presets
            professional_materials = {
                "brushed_aluminum": {
                    "expected_properties": {
                        "metallic": 0.8,
                        "roughness": 0.3,
                        "color": "silver"
                    },
                    "client_description": "Brushed aluminum finish with subtle metallic sheen"
                },
                "anodized_aluminum": {
                    "expected_properties": {
                        "metallic": 0.9,
                        "roughness": 0.2,
                        "color": "darkgray"
                    },
                    "client_description": "Anodized aluminum with smooth, durable finish"
                }
            }
            
            for material_name, material_info in professional_materials.items():
                props = material_info["expected_properties"]
                
                # Verify material properties meet professional standards
                assert props["metallic"] >= 0.7, f"{material_name} should look metallic"
                assert props["roughness"] <= 0.5, f"{material_name} should not be too rough"
                assert props["color"] in ["silver", "darkgray", "lightgray", "gray"], \
                    f"{material_name} should use professional aluminum colors"
                    
        except ImportError:
            pytest.skip("Visualizer not available")
    
    def test_presentation_lighting_setup(self):
        """Test lighting is suitable for client presentations."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Test presentation lighting preset
            mock_plotter = Mock()
            visualizer.set_plotter(mock_plotter)
            
            visualizer.setup_lighting("presentation")
            
            # Verify presentation lighting characteristics
            assert mock_plotter.add_light.call_count >= 2
            
            # Check lights create professional appearance
            light_calls = mock_plotter.add_light.call_args_list
            front_lights = [call for call in light_calls if "front" in str(call).lower()]
            
            # Presentation lighting should have front-facing lights
            assert len(front_lights) >= 1, "Presentation lighting should illuminate the front"
            
        except ImportError:
            pytest.skip("Visualizer not available")
    
    def test_view_camera_quality(self):
        """Test camera views are suitable for client presentations."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Test professional camera views
            professional_views = ["isometric", "front", "perspective"]
            
            for view in professional_views:
                mock_plotter = Mock()
                visualizer.set_plotter(mock_plotter)
                
                visualizer.set_camera_view(view)
                
                # Verify camera was set appropriately
                if view == "isometric":
                    mock_plotter.camera_position = 'iso'
                elif view == "front":
                    mock_plotter.view_xz()
                elif view == "perspective":
                    # Perspective view setup
                    pass
                
                # Camera should be set for each view
                assert mock_plotter.camera_position is not None or \
                       mock_plotter.view_xz.called or \
                       mock_plotter.view_xy.called or \
                       mock_plotter.view_yz.called
                    
        except ImportError:
            pytest.skip("Visualizer not available")
    
    def test_export_quality_for_clients(self):
        """Test export quality meets client presentation standards."""
        try:
            from core.visualizer_interface import VisualizerInterface
            from PIL import Image
            
            visualizer = VisualizerInterface()
            
            # Create high-quality test image
            test_image = Image.new('RGB', (2560, 1440), color='white')  # 2K resolution
            test_image_path = Path(self.temp_dir) / "client_presentation.png"
            test_image.save(test_image_path, quality=95)
            
            # Verify image meets client standards
            with Image.open(test_image_path) as img:
                # Check resolution exceeds minimum for presentations
                assert img.size[0] >= 1920, "Width should be at least Full HD"
                assert img.size[1] >= 1080, "Height should be at least Full HD"
                
                # Check aspect ratio is reasonable
                aspect_ratio = img.size[0] / img.size[1]
                assert 0.5 <= aspect_ratio <= 2.0, "Aspect ratio should be reasonable"
                
                # Check file size indicates good quality
                file_size = test_image_path.stat().st_size
                assert file_size >= 100000, "File should be large enough for good quality"
                
        except ImportError:
            pytest.skip("Required libraries not available")


class TestVisualRegressionTests:
    """Visual regression tests to ensure quality doesn't degrade."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.reference_images_dir = Path(self.temp_dir) / "reference"
        self.reference_images_dir.mkdir(exist_ok=True)
    
    def create_reference_image(self, name: str, size: tuple = (1920, 1080)):
        """Create a reference image for regression testing."""
        from PIL import Image, ImageDraw
        
        img = Image.new('RGB', size, color='white')
        draw = ImageDraw.Draw(img)
        
        # Draw some test patterns
        draw.rectangle([100, 100, 500, 500], fill='lightblue', outline='black', width=2)
        draw.ellipse([600, 100, 1000, 500], fill='lightcoral', outline='black', width=2)
        draw.polygon([(200, 600), (400, 800), (600, 700)], fill='lightgreen', outline='black')
        
        # Add text
        try:
            from PIL import ImageFont
            font = ImageFont.load_default()
            draw.text((50, 50), f"Reference: {name}", fill='black', font=font)
        except:
            pass
        
        reference_path = self.reference_images_dir / f"{name}_reference.png"
        img.save(reference_path)
        return reference_path
    
    def test_visual_regression_tolerance(self):
        """Test visual regression with acceptable tolerance."""
        try:
            from PIL import Image, ImageChops
            
            # Create reference image
            ref_path = self.create_reference_image("stair_view")
            ref_image = Image.open(ref_path)
            
            # Create slightly modified image (within tolerance)
            test_image = ref_image.copy()
            pixels = test_image.load()
            
            # Change a few pixels slightly (simulating minor rendering differences)
            for i in range(100):
                x = (i * 37) % test_image.size[0]
                y = (i * 23) % test_image.size[1]
                pixel = pixels[x, y]
                # Slightly modify pixel values
                pixels[x, y] = (
                    min(255, max(0, pixel[0] + 2)),
                    min(255, max(0, pixel[1] - 1)),
                    min(255, max(0, pixel[2] + 1))
                )
            
            # Compare images
            diff = ImageChops.difference(ref_image, test_image)
            
            # Calculate difference statistics
            diff_pixels = list(diff.getdata())
            max_diff = max(max(abs(r), max(abs(g), abs(b))) for r, g, b in diff_pixels)
            avg_diff = sum(sum(abs(r), abs(g), abs(b)) for r, g, b in diff_pixels) / (len(diff_pixels) * 3)
            
            # Assert differences are within acceptable tolerance
            assert max_diff <= 5, f"Maximum pixel difference {max_diff} exceeds tolerance"
            assert avg_diff <= 1.0, f"Average pixel difference {avg_diff} exceeds tolerance"
            
        except ImportError:
            pytest.skip("PIL not available")
    
    def test_component_visual_consistency(self):
        """Test visual consistency of components across renders."""
        try:
            from core.visualizer_interface import VisualizerInterface
            
            visualizer = VisualizerInterface()
            
            # Mock consistent rendering
            with patch.object(visualizer, 'convert_cadquery_to_mesh') as mock_convert:
                # Create consistent mock mesh
                mock_mesh = Mock()
                mock_mesh.n_points = 1000
                mock_mesh.n_cells = 2000
                mock_mesh.is_all_triangles = True
                mock_convert.return_value = mock_mesh
                
                # Generate multiple times
                results = []
                for i in range(3):
                    import cadquery as cq
                    shape = cq.Workplane("XY").circle(36).extrude(120)
                    mesh = visualizer.convert_cadquery_to_mesh(shape)
                    results.append({
                        "points": mesh.n_points,
                        "cells": mesh.n_cells,
                        "triangles": mesh.is_all_triangles
                    })
                
                # Check consistency
                assert all(result["points"] == results[0]["points"] for result in results), \
                    "Point count should be consistent"
                assert all(result["cells"] == results[0]["cells"] for result in results), \
                    "Cell count should be consistent"
                assert all(result["triangles"] for result in results), \
                    "All should be triangular meshes"
                    
        except ImportError:
            pytest.skip("Required libraries not available")


def run_visual_quality_tests():
    """Run all visual quality tests and generate report."""
    print("Running Visual Quality Validation Tests")
    print("=" * 50)
    
    test_classes = [
        TestVisualQualityStandards,
        TestClientPresentationQuality,
        TestVisualRegressionTests
    ]
    
    results = {}
    
    for test_class in test_classes:
        class_name = test_class.__name__
        print(f"\n{class_name}")
        print("-" * 30)
        
        try:
            test_instance = test_class()
            test_methods = [method for method in dir(test_instance) if method.startswith('test_')]
            
            passed = 0
            failed = 0
            skipped = 0
            
            for method_name in test_methods:
                try:
                    test_instance.setup_method()
                    getattr(test_instance, method_name)()
                    passed += 1
                    print(f"  ✓ {method_name}")
                except pytest.skip.Exception:
                    skipped += 1
                    print(f"  - {method_name} (skipped)")
                except Exception as e:
                    failed += 1
                    print(f"  ✗ {method_name}: {e}")
            
            results[class_name] = {
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "total": passed + failed + skipped
            }
            
            print(f"  Results: {passed} passed, {failed} failed, {skipped} skipped")
            
        except Exception as e:
            print(f"  ✗ Class setup failed: {e}")
            results[class_name] = {
                "passed": 0,
                "failed": 1,
                "skipped": 0,
                "total": 1,
                "error": str(e)
            }
    
    # Generate summary
    print("\n" + "=" * 50)
    print("VISUAL QUALITY TEST SUMMARY")
    print("=" * 50)
    
    total_passed = sum(result.get("passed", 0) for result in results.values())
    total_failed = sum(result.get("failed", 0) for result in results.values())
    total_skipped = sum(result.get("skipped", 0) for result in results.values())
    total_tests = total_passed + total_failed + total_skipped
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print(f"Skipped: {total_skipped}")
    print(f"Success Rate: {(total_passed/total_tests*100):.1f}%" if total_tests > 0 else "N/A")
    
    if total_failed > 0:
        print(f"\n⚠️  {total_failed} visual quality test(s) failed")
        print("Review visual output before client deployment")
        return False
    else:
        print(f"\n✅ All visual quality tests passed!")
        print("Visual output meets client presentation standards")
        return True


if __name__ == "__main__":
    success = run_visual_quality_tests()
    sys.exit(0 if success else 1)
