# VISUALIZER Deployment Guide

## Overview

This guide covers the deployment and distribution of the Spiral Stair Visualizer standalone application. The deployment process creates a self-contained executable that runs without requiring Python or any dependencies to be installed.

## Prerequisites

### Development Environment
- Windows 10/11
- Python 3.10+ with all project dependencies
- PyInstaller for executable creation
- Network access for deployment (if deploying to network share)

### Target Environment Requirements
- Windows 10/11
- 4GB RAM minimum (8GB recommended)
- Graphics card with OpenGL 3.2+ support
- 500MB free disk space for application
- NO Python installation required
- NO AutoCAD license required for Preview mode

## Build Process

### 1. Build the Executable

Run the build script:
```batch
build_visualizer.bat
```

This script will:
- Check for required dependencies
- Install PyInstaller if missing
- Build the standalone executable using PyInstaller
- Test the executable
- Create `dist\SpiralStairVisualizer.exe`

### 2. Manual Build (Alternative)

If you prefer manual build:
```batch
# Install PyInstaller
pip install pyinstaller

# Build the executable
pyinstaller visualizer.spec --clean --noconfirm

# Test the executable
dist\SpiralStairVisualizer.exe --help
```

## Deployment Options

### Option 1: Network Deployment (Recommended)

Run the network deployment script:
```batch
deploy_network.bat
```

This will:
- Copy the executable to a network share
- Include launcher scripts for different modes
- Copy configuration and documentation files
- Create user guide and version information
- Set appropriate network permissions

### Option 2: Local Distribution

1. Create a distribution folder:
```batch
mkdir "SpiralStairVisualizer_v1.0"
copy "dist\SpiralStairVisualizer.exe" "SpiralStairVisualizer_v1.0\"
copy "launch_*.bat" "SpiralStairVisualizer_v1.0\"
xcopy /E /I "config" "SpiralStairVisualizer_v1.0\config"
xcopy /E /I "docs" "SpiralStairVisualizer_v1.0\docs"
```

2. Create ZIP archive for distribution

## File Structure

After deployment, the application directory should contain:

```
SpiralStairVisualizer/
├── SpiralStairVisualizer.exe          # Main executable
├── launch_preview.bat                  # Preview mode launcher
├── launch_production.bat               # Production mode launcher  
├── launch_dual_mode.bat                # Dual-mode launcher
├── config/                            # Configuration files
│   ├── default_config.json
│   └── user_config.json
├── docs/                              # Documentation
│   ├── visualizer_part1.md
│   ├── visualizer_part2.md
│   └── Project_Genesis.md
├── README.txt                         # User guide
└── VERSION.txt                        # Version information
```

## User Access

### For Estimators and Project Managers (Preview Mode)
1. Double-click `launch_preview.bat`
2. Configure stair parameters
3. Generate 3D visualization
4. Export screenshots or 3D models as needed

### For Production Staff (AutoCAD Mode)
1. Ensure AutoCAD 2025 is running with an active drawing
2. Double-click `launch_production.bat`
3. Configure stair parameters
4. Generate AutoCAD drawing for fabrication

### For General Use (Mode Selection)
1. Double-click `launch_dual_mode.bat`
2. Choose desired mode from the selection dialog
3. Follow mode-specific instructions

## Troubleshooting

### Common Issues

#### Application Won't Start
1. **Check Graphics Drivers**: Ensure OpenGL 3.2+ support
2. **Antivirus Interference**: Temporarily disable antivirus
3. **Permissions**: Run as administrator
4. **System Requirements**: Verify minimum requirements

#### Visual Display Issues
1. **Update Graphics Drivers**: Latest drivers recommended
2. **Lower Render Quality**: Use application settings if available
3. **Check DirectX**: Ensure DirectX 11+ is installed

#### Performance Issues
1. **Reduce Complexity**: Use fewer treads for testing
2. **Close Other Applications**: Free up system resources
3. **Check RAM**: Ensure sufficient memory is available

#### Network Deployment Issues
1. **Permissions**: Verify network share permissions
2. **Firewall**: Check firewall settings
3. **Path Length**: Ensure network path is not too long

### Error Messages

#### "Failed to initialize graphics"
- Update graphics drivers
- Check OpenGL support
- Try running with integrated graphics

#### "AutoCAD not available"
- Ensure AutoCAD 2025 is running
- Check AutoCAD COM interface
- Restart AutoCAD and try again

#### "Configuration validation failed"
- Check all required parameters are filled
- Verify parameter ranges are valid
- Reset to default configuration

## Maintenance

### Version Updates
1. Build new executable using updated source code
2. Backup current version
3. Deploy new version to network location
4. Update documentation

### Configuration Management
- Default configurations are included in the application
- User configurations are stored separately
- Configuration files can be manually edited if needed

### Log Files
- Application logs are created in user temp directory
- Check logs for troubleshooting detailed issues
- Log files include timestamps and error details

## Support

### Technical Support Contact
- **Email**: [support-email]
- **Phone**: [support-phone]
- **Hours**: [support-hours]

### Documentation
- **User Guide**: `README.txt` in application directory
- **Technical Docs**: `docs/` folder
- **Project Overview**: `Project_Genesis.md`

### Training Resources
- Video tutorials available on company intranet
- Training sessions can be scheduled
- Quick reference guide included in documentation

## Security Considerations

### Application Security
- Executable is digitally signed (if configured)
- No external network connections required
- All dependencies are bundled with executable

### Data Security
- No user data is transmitted externally
- Local files only access configuration and exports
- Temporary files are cleaned up automatically

## Performance Optimization

### Recommended Settings
- **Graphics Quality**: Medium for most users
- **Complexity**: 12-16 treads for optimal performance
- **Export Format**: PNG for screenshots, STL for 3D models

### System Optimization
- Close unnecessary applications
- Ensure sufficient disk space for exports
- Use SSD for better file I/O performance

## Deployment Checklist

- [ ] Build executable successfully
- [ ] Test all launch modes
- [ ] Verify export functionality
- [ ] Test on clean system (no Python)
- [ ] Deploy to network location
- [ ] Set appropriate permissions
- [ ] Create user documentation
- [ ] Test user access
- [ ] Provide training to users
- [ ] Establish support process
