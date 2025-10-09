"""
Phase 5: Dual-Mode System Tests

Comprehensive testing of the dual-mode architecture, unified configuration management,
and integration between preview and production modes.
"""

import pytest
import sys
import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from core.dual_mode_orchestrator import DualModeOrchestrator, OperationMode, GenerationResult
from core.unified_config_manager import UnifiedConfigManager, PreviewSettings, ProductionSettings
from core.preview_orchestrator import PreviewOrchestrator
from core.visualizer_interface import VisualizerInterface


class TestUnifiedConfigManager:
    """Test the unified configuration manager."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_manager = UnifiedConfigManager(Path(self.temp_dir))
    
    def test_default_config_creation(self):
        """Test default configuration is created properly."""
        config = self.config_manager.get_config()
        
        assert "metadata" in config
        assert "basic_parameters" in config
        assert "preview_settings" in config
        assert "production_settings" in config
        assert "ui_settings" in config
        
        # Test basic parameters
        basic = config["basic_parameters"]
        assert "outside_diameter" in basic
        assert "tread_count" in basic
        assert "overall_height" in basic
        assert "total_rotation" in basic
    
    def test_mode_specific_configs(self):
        """Test mode-specific configuration filtering."""
        # Preview mode config
        preview_config = self.config_manager.get_config("preview")
        assert "preview_settings" in preview_config
        assert "production_settings" not in preview_config
        
        # Production mode config
        production_config = self.config_manager.get_config("production")
        assert "production_settings" in production_config
        assert "preview_settings" not in production_config
        
        # Dual mode config
        dual_config = self.config_manager.get_config("dual")
        assert "preview_settings" in dual_config
        assert "production_settings" in dual_config
    
    def test_config_validation(self):
        """Test configuration validation."""
        # Valid configuration
        valid_config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0
            }
        }
        
        is_valid, errors = self.config_manager.validate_config(valid_config)
        assert is_valid
        assert len(errors) == 0
        
        # Invalid configuration
        invalid_config = {
            "basic_parameters": {
                "outside_diameter": 10.0,  # Too small
                "tread_count": 100,        # Too large
                "overall_height": 10.0     # Too small
            }
        }
        
        is_valid, errors = self.config_manager.validate_config(invalid_config)
        assert not is_valid
        assert len(errors) > 0
    
    def test_preview_settings_validation(self):
        """Test preview settings validation."""
        # Valid preview settings
        preview_settings = PreviewSettings()
        assert preview_settings.validate()
        
        # Invalid preview settings
        invalid_preview = PreviewSettings(
            lighting_preset="invalid",
            mesh_tolerance=2.0  # Too high
        )
        assert not invalid_preview.validate()
    
    def test_production_settings_validation(self):
        """Test production settings validation."""
        # Valid production settings
        production_settings = ProductionSettings()
        assert production_settings.validate()
        
        # Invalid production settings
        invalid_production = ProductionSettings(
            drawing_units="invalid",
            autocad_version="1990"
        )
        assert not invalid_production.validate()
    
    def test_config_export_import(self):
        """Test configuration export and import."""
        config = self.config_manager.get_config()
        config["metadata"]["name"] = "Test Configuration"
        
        # Export config
        export_file = Path(self.temp_dir) / "test_config.json"
        success = self.config_manager.export_config(config, export_file)
        assert success
        assert export_file.exists()
        
        # Import config
        imported_config = self.config_manager.import_config(export_file)
        assert imported_config is not None
        assert imported_config["metadata"]["name"] == "Test Configuration"
    
    def test_recent_configurations(self):
        """Test recent configurations management."""
        config = self.config_manager.get_config()
        config["metadata"]["name"] = "Recent Test"
        config["metadata"]["current_mode"] = "preview"
        
        # Add to recent
        self.config_manager.add_recent_config(config)
        
        # Get recent configs
        recent = self.config_manager.get_recent_configs()
        assert len(recent) > 0
        assert recent[0]["name"] == "Recent Test"
        
        # Get recent configs by mode
        preview_recent = self.config_manager.get_recent_configs("preview")
        assert len(preview_recent) > 0
        assert all(config.get("mode") == "preview" for config in preview_recent)


class TestDualModeOrchestrator:
    """Test the dual-mode orchestrator."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.orchestrator = DualModeOrchestrator(
            mode="preview",
            config_dir=Path(self.temp_dir)
        )
    
    def test_initialization(self):
        """Test orchestrator initialization."""
        assert self.orchestrator.current_mode == OperationMode.PREVIEW
        assert len(self.orchestrator.available_modes) >= 1
        assert OperationMode.PREVIEW in self.orchestrator.available_modes
    
    def test_mode_switching(self):
        """Test mode switching."""
        # Switch to production mode (if available)
        if OperationMode.PRODUCTION in self.orchestrator.available_modes:
            success = self.orchestrator.set_mode("production")
            assert success
            assert self.orchestrator.current_mode == OperationMode.PRODUCTION
        
        # Switch back to preview mode
        success = self.orchestrator.set_mode("preview")
        assert success
        assert self.orchestrator.current_mode == OperationMode.PREVIEW
        
        # Try invalid mode
        success = self.orchestrator.set_mode("invalid")
        assert not success
        assert self.orchestrator.current_mode == OperationMode.PREVIEW
    
    def test_configuration_management(self):
        """Test configuration management integration."""
        config = self.orchestrator.config_manager.get_config()
        
        # Test configuration loading
        assert "basic_parameters" in config
        assert config["metadata"]["current_mode"] == "preview"
    
    def test_enhanced_generation_preview_mode(self):
        """Test enhanced generation in preview mode."""
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            },
            "preview_settings": {
                "lighting_preset": "studio",
                "material_preset": "brushed_aluminum",
                "mesh_tolerance": 0.1
            }
        }
        
        # Mock the preview generation
        with patch.object(self.orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
            mock_assembly = Mock()
            mock_assembly.traverse.return_value = [("component1", Mock()), ("component2", Mock())]
            mock_generate.return_value = mock_assembly
            
            # Generate stair
            result = self.orchestrator.generate_stair_enhanced(config, "preview")
            
            # Verify result
            assert isinstance(result, GenerationResult)
            assert result.success
            assert result.mode == "preview"
            assert result.assembly is not None
            assert result.generation_time is not None
            assert result.component_count == 2
            assert result.metadata is not None
    
    def test_enhanced_generation_with_invalid_config(self):
        """Test enhanced generation with invalid configuration."""
        invalid_config = {
            "basic_parameters": {
                "outside_diameter": 10.0,  # Invalid
                "tread_count": 100,        # Invalid
                "overall_height": 10.0     # Invalid
            }
        }
        
        result = self.orchestrator.generate_stair_enhanced(invalid_config, "preview")
        
        assert isinstance(result, GenerationResult)
        assert not result.success
        assert result.error_message is not None
        assert "validation failed" in result.error_message.lower()
    
    def test_generation_history(self):
        """Test generation history tracking."""
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            }
        }
        
        # Mock successful generation
        with patch.object(self.orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
            mock_assembly = Mock()
            mock_assembly.traverse.return_value = []
            mock_generate.return_value = mock_assembly
            
            # Generate multiple times
            self.orchestrator.generate_stair_enhanced(config, "preview")
            self.orchestrator.generate_stair_enhanced(config, "preview")
            
            # Check history
            history = self.orchestrator.get_generation_history()
            assert len(history) == 2
            assert all(isinstance(result, GenerationResult) for result in history)
            
            # Clear history
            self.orchestrator.clear_generation_history()
            history = self.orchestrator.get_generation_history()
            assert len(history) == 0
    
    def test_configuration_file_operations(self):
        """Test configuration file operations."""
        config = {
            "basic_parameters": {
                "outside_diameter": 84.0,
                "tread_count": 16,
                "overall_height": 144.0,
                "total_rotation": 450.0
            },
            "metadata": {
                "name": "File Test Config"
            }
        }
        
        # Save configuration to file
        config_file = Path(self.temp_dir) / "test_export.json"
        success = self.orchestrator.save_configuration_to_file(config, config_file)
        assert success
        assert config_file.exists()
        
        # Load configuration from file
        loaded_config = self.orchestrator.load_configuration_from_file(config_file)
        assert loaded_config is not None
        assert loaded_config["metadata"]["name"] == "File Test Config"
        assert loaded_config["basic_parameters"]["outside_diameter"] == 84.0
    
    def test_component_count_calculation(self):
        """Test component count calculation."""
        # Test with assembly that has traverse method
        mock_assembly = Mock()
        mock_assembly.traverse.return_value = [
            ("comp1", Mock()), ("comp2", Mock()), ("comp3", Mock())
        ]
        
        count = self.orchestrator._get_component_count(mock_assembly)
        assert count == 3
        
        # Test with assembly that has __len__ method
        mock_assembly = Mock()
        mock_assembly.__len__ = Mock(return_value=5)
        del mock_assembly.traverse  # Remove traverse method
        
        count = self.orchestrator._get_component_count(mock_assembly)
        assert count == 5
        
        # Test with simple object
        simple_obj = Mock()
        count = self.orchestrator._get_component_count(simple_obj)
        assert count == 1
    
    def test_generation_metadata(self):
        """Test generation metadata creation."""
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0
            },
            "preview_settings": {
                "lighting_preset": "studio",
                "material_preset": "brushed_aluminum"
            }
        }
        
        # Test preview mode metadata
        metadata = self.orchestrator._get_generation_metadata(OperationMode.PREVIEW, config)
        
        assert metadata["mode"] == "preview"
        assert metadata["lighting_preset"] == "studio"
        assert metadata["material_preset"] == "brushed_aluminum"
        assert "generation_timestamp" in metadata
        assert "config_hash" in metadata
        
        # Test production mode metadata
        config["production_settings"] = {
            "layer_name": "TEST_LAYER",
            "drawing_units": "inches"
        }
        
        metadata = self.orchestrator._get_generation_metadata(OperationMode.PRODUCTION, config)
        
        assert metadata["mode"] == "production"
        assert metadata["layer_name"] == "TEST_LAYER"
        assert metadata["drawing_units"] == "inches"


class TestDualModeIntegration:
    """Test integration between dual-mode components."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
    
    def test_launcher_integration(self):
        """Test launcher integration with dual-mode system."""
        # Test launcher creation
        from launch_dual_mode import DualModeLauncher
        
        launcher = DualModeLauncher()
        
        # Test available modes detection
        available_modes = launcher.get_available_modes()
        assert len(available_modes) >= 1
        assert OperationMode.PREVIEW in available_modes
    
    def test_configuration_flow_integration(self):
        """Test configuration flow between components."""
        config_manager = UnifiedConfigManager(Path(self.temp_dir))
        orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
        
        # Create configuration
        config = config_manager.get_config("preview")
        config["basic_parameters"]["outside_diameter"] = 96.0
        
        # Use configuration in orchestrator
        result = orchestrator.config_manager.validate_config(config)
        assert result[0]  # Should be valid
        
        # Test that orchestrator can use the same config
        orchestrator.current_config = config
        assert orchestrator.current_config["basic_parameters"]["outside_diameter"] == 96.0
    
    def test_mode_capabilities(self):
        """Test mode capabilities reporting."""
        orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
        
        capabilities = orchestrator.get_mode_capabilities()
        
        assert "preview" in capabilities
        assert capabilities["preview"]["3d_visualization"] is True
        assert capabilities["preview"]["autocad_required"] is False
        
        # If production mode is available
        if OperationMode.PRODUCTION in orchestrator.available_modes:
            assert "production" in capabilities
            assert capabilities["production"]["3d_visualization"] is False
            assert capabilities["production"]["autocad_required"] is True


class TestErrorHandling:
    """Test error handling in dual-mode system."""
    
    def setup_method(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.orchestrator = DualModeOrchestrator(config_dir=Path(self.temp_dir))
    
    def test_invalid_mode_handling(self):
        """Test handling of invalid modes."""
        result = self.orchestrator.generate_stair_enhanced({}, "invalid_mode")
        
        assert isinstance(result, GenerationResult)
        assert not result.success
        assert "Failed to set mode" in result.error_message
    
    def test_generation_exception_handling(self):
        """Test handling of generation exceptions."""
        config = {
            "basic_parameters": {
                "outside_diameter": 72.0,
                "tread_count": 12,
                "overall_height": 120.0,
                "total_rotation": 360.0
            }
        }
        
        # Mock exception during generation
        with patch.object(self.orchestrator.preview_orchestrator, 'generate_complete_stair') as mock_generate:
            mock_generate.side_effect = Exception("Test exception")
            
            result = self.orchestrator.generate_stair_enhanced(config, "preview")
            
            assert isinstance(result, GenerationResult)
            assert not result.success
            assert "Test exception" in result.error_message
    
    def test_config_file_error_handling(self):
        """Test handling of configuration file errors."""
        # Test loading non-existent file
        non_existent = Path(self.temp_dir) / "non_existent.json"
        result = self.orchestrator.load_configuration_from_file(non_existent)
        assert result is None
        
        # Test saving to invalid path
        invalid_path = Path("/invalid/path/config.json")
        success = self.orchestrator.save_configuration_to_file({}, invalid_path)
        assert not success


# Run tests if executed directly
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
