# Module Testing UI Guide

## Quick Start

### 1. Launch the UI
**Windows Command Line:**
```cmd
launch_ui.bat
```
Choose either:
- **Mock Mode (1)**: Safe testing without AutoCAD (recommended for initial testing)
- **Real AutoCAD Mode (2)**: Actual geometry creation (requires AutoCAD 2025 running)

### 2. Individual Module Testing
Once the UI is open:

1. **Navigate to the "Generate" tab**
2. **Find the "Test Individual Modules" section** (below the main Generate button)
3. **Select a module** from the dropdown:
   - Center Pole
   - Tread
   - Landing
   - Handrail
   - Picket
   - Post
4. **Click "Test Module"** to test the selected module
5. **Click "Test All"** to test all modules in sequence

### 3. Monitor Results
- Test results appear in the **Build Logging** section
- Green ✅ indicates success
- Red ❌ indicates issues
- Yellow ⚠️ indicates warnings

## Key Features

### Individual Module Testing
- **Zero Dependencies**: Each module can be tested independently
- **Parameter Validation**: Tests if the module accepts current UI settings
- **Import Testing**: Verifies the module loads correctly
- **Mode Detection**: Shows whether running in Mock or Real AutoCAD mode

### Test All Modules
- **Sequential Testing**: Tests all 6 modules in structural order
- **Summary Report**: Shows overall success/failure count
- **Detailed Logging**: Individual results for each module
- **Quick Validation**: Verify entire system is ready

### Safety Features
- **Mock Mode**: Test everything without AutoCAD installation
- **Real Mode Warnings**: Clear indication when AutoCAD is required
- **Error Handling**: Graceful failure with helpful tips
- **No Side Effects**: Individual testing won't affect your AutoCAD drawing

## Alternative Testing Methods

### Command Line Module Testing
```cmd
test_individual_modules.bat
```
This provides a menu-driven command-line interface for module testing.

### Manual Python Testing
```cmd
# Enable mock mode
set AUTOCAD_MOCK_MODE=true

# Test imports
python -c "import sys; sys.path.append('src'); from modules.center_pole_module import CenterPoleModule; print('✅ Center Pole module loaded')"
```

## Troubleshooting

### Common Issues
1. **"Module not found" errors**
   - Make sure you're running from the project root directory
   - Verify the `src/` directory structure is intact

2. **AutoCAD connection failures**
   - For Real Mode: Ensure AutoCAD 2025 is running
   - For Mock Mode: Set `AUTOCAD_MOCK_MODE=true` before launching

3. **UI doesn't start**
   - Make sure you're running on Windows (tkinter required)
   - Use Git Bash for proper COM interface support

### Module Status
- ✅ **CenterPoleModule**: Ready
- ✅ **TreadModule**: Ready  
- ✅ **LandingModule**: Ready
- ⚠️ **HandrailModule**: May have import path issues (but works)
- ✅ **PicketModule**: Ready
- ✅ **PostModule**: Ready

## Expected Behavior

### Mock Mode
- All modules should load and validate successfully
- No actual AutoCAD geometry is created
- Perfect for development and CI/CD testing
- All operations are logged but not executed

### Real AutoCAD Mode
- Modules connect to actual AutoCAD instance
- Parameter validation runs against real constraints
- **The ultimate validation is user testing in real world AutoCAD**
- Actual geometry may be created during full generation (not individual testing)

## Next Steps
After successful module testing:
1. Use **"Generate Stair"** for full stair creation
2. Monitor the Build Logging for detailed progress
3. Check AutoCAD for created geometry (Real Mode only)
4. Adjust parameters and retest as needed