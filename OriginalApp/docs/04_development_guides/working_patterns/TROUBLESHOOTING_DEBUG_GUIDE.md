# Troubleshooting & Debug Guide

**Date**: September 4, 2025  
**Status**: Based on Session History and Known Issues  
**Purpose**: Comprehensive guide for diagnosing and fixing common issues

---

## Overview

This guide provides systematic approaches to troubleshooting issues in the refactored ReStructure system, based on historical issues and patterns identified in previous sessions.

---

## Common Issue Categories

### 1. AutoCAD Connection Issues
### 2. Geometry Creation Failures  
### 3. Import Path Problems
### 4. UI Component Integration Issues
### 5. Layer Management Problems
### 6. Environment and Launch Issues

---

## AutoCAD Connection Issues

### Issue: "Invalid class string" COM Error (-2147221005)

**Symptoms**:
- AutoCAD connection fails immediately
- Error occurs in Windows CMD but not Git Bash
- COM interface cannot be initialized

**Root Cause**: Shell environment affects COM interface registration

**Solution**:
```bash
# REQUIRED: Use Git Bash environment
# Windows CMD fails with AutoCAD COM
# Git Bash/MSYS2 works correctly

# Launch Git Bash first, then:
export AUTOCAD_MOCK_MODE=false
python src/ui/launch_ui_refactored.py

# OR use production launcher:
./launch_spiral_stair_ui.bat
```

**Debugging Steps**:
1. **Verify Environment**:
   ```python
   import os
   print("Shell:", os.environ.get('SHELL', 'Unknown'))
   print("MSYSTEM:", os.environ.get('MSYSTEM', 'Not Set'))
   ```

2. **Test COM Availability**:
   ```python
   try:
       import win32com.client
       app = win32com.client.Dispatch("AutoCAD.Application")
       print("AutoCAD COM available")
   except Exception as e:
       print(f"COM Error: {e}")
   ```

3. **Check AutoCAD Version**:
   ```python
   # In working connection:
   print("AutoCAD Version:", app.Version)
   print("AutoCAD Name:", app.Name)
   ```

### Issue: "Cannot access model space" 

**Symptoms**:
- Connection succeeds but model space access fails
- Operations fail with model space errors

**Solution**:
```python
# Check connection state before model space access
def get_model_space(self):
    if not self.is_connected():
        raise AutoCADConnectionError("Not connected")
    
    try:
        return self.doc.ModelSpace
    except Exception as e:
        raise AutoCADConnectionError(f"Model space error: {e}")
```

**Debugging Steps**:
1. **Verify Connection State**:
   ```python
   print("Connected:", interface.is_connected())
   print("Document:", hasattr(interface, 'doc'))
   print("Application:", hasattr(interface, 'app'))
   ```

2. **Check Document State**:
   ```python
   if hasattr(interface, 'doc'):
       print("Doc Name:", interface.doc.Name)
       print("Model Space Available:", hasattr(interface.doc, 'ModelSpace'))
   ```

---

## Geometry Creation Failures

### Issue: `<unknown>.AddCircle` Error

**Symptoms**:
- Error occurs during circle creation
- Model space appears to be None or invalid

**Location**: `src/core/geometry_creation.py:62`

**Root Cause**: Model space object not properly resolved from connection manager

**Solution**:
```python
def create_circle(self, center: tuple, radius: float):
    """Create circle with proper error handling."""
    try:
        # Ensure connection
        if not self.is_connected():
            raise GeometryError("Not connected to AutoCAD")
        
        # Get model space safely
        model_space = self.get_model_space()
        if not model_space:
            raise GeometryError("Model space not available")
        
        # Create variant array for center point
        center_array = self.create_variant_array(center)
        
        # Create circle
        circle = model_space.AddCircle(center_array, radius)
        return circle
        
    except Exception as e:
        raise GeometryError(f"Circle creation failed: {e}")
```

**Debugging Steps**:
1. **Check Model Space**:
   ```python
   try:
       ms = interface.get_model_space()
       print("Model Space:", ms)
       print("Model Space Type:", type(ms))
   except Exception as e:
       print("Model Space Error:", e)
   ```

2. **Test Variant Array Creation**:
   ```python
   try:
       center = (0.0, 0.0, 0.0)
       arr = interface.create_variant_array(center)
       print("Variant Array:", arr)
   except Exception as e:
       print("Variant Array Error:", e)
   ```

### Issue: `'NoneType' object has no attribute 'create_variant_array'`

**Symptoms**:
- Region creation fails
- AutoCAD interface is None in entity operations

**Location**: `src/core/components/entity_operations_component.py`

**Root Cause**: EntityOperationsComponent not receiving valid autocad_interface reference

**Solution**:
```python
# In RealAutoCADInterface initialization:
def __init__(self):
    # ... other initialization
    self.entity_operations = EntityOperationsComponent(autocad_interface=self)
    
# In EntityOperationsComponent:
def __init__(self, autocad_interface=None):
    if autocad_interface is None:
        raise ValueError("EntityOperationsComponent requires autocad_interface")
    self.autocad_interface = autocad_interface
```

**Debugging Steps**:
1. **Check Component Initialization**:
   ```python
   # In RealAutoCADInterface
   print("Entity Ops:", hasattr(self, 'entity_operations'))
   print("Entity Ops Interface:", 
         hasattr(self.entity_operations, 'autocad_interface'))
   ```

2. **Verify Interface Reference**:
   ```python
   if hasattr(self, 'entity_operations'):
       print("Interface Valid:", self.entity_operations.autocad_interface is not None)
   ```

---

## Import Path Problems

### Issue: ModuleNotFoundError with `core.` imports

**Symptoms**:
- Import errors when running refactored modules
- Original modules work, refactored modules fail

**Root Cause**: Import paths differ between original and refactored structure

**Solution**:
```python
# Original uses:
from core.base_component import BaseStairComponent

# Refactored must use:  
from src.core.base_component import BaseStairComponent

# Full correction pattern:
# OLD: from core.* import *
# NEW: from src.core.* import *
```

**Systematic Fix**:
```bash
# Find and replace import paths
grep -r "from core\." src/
grep -r "import core\." src/

# Update to:
# from core. -> from src.core.
# import core. -> import src.core.
```

**Debugging Steps**:
1. **Check Python Path**:
   ```python
   import sys
   print("Python Path:")
   for path in sys.path:
       print(f"  {path}")
   ```

2. **Test Import Manually**:
   ```python
   try:
       from src.core.base_component import BaseStairComponent
       print("Import successful")
   except ImportError as e:
       print(f"Import failed: {e}")
   ```

---

## UI Component Integration Issues

### Issue: Placeholder Tabs Not Implemented

**Symptoms**:
- Pickets/Handrails tabs show "will be implemented in future iterations"
- UI appears incomplete

**Location**: `src/ui/panels/main_shell.py` lines 147, 158

**Solution** (Temporary):
```python
# Remove placeholder tabs during development
def setup_ui(self):
    # ... existing setup
    
    # Create only working tabs
    self.setup_basic_tab()
    # self.setup_pickets_tab()      # Comment out until implemented
    # self.setup_handrail_tab()     # Comment out until implemented
    self.setup_advanced_tab()
    self.setup_generate_tab()
```

**Long-term Solution**:
```python
# Implement working patterns from Original_Project/ui/main_ui.py
def setup_pickets_tab(self):
    # Apply working picket UI patterns from original
    pass

def setup_handrail_tab(self):  
    # Apply working handrail UI patterns from original
    pass
```

### Issue: Progress Bars Not Updating

**Symptoms**:
- Progress bars remain at 0% during generation
- Status messages not updating

**Root Cause**: Thread safety issues with UI updates

**Solution**:
```python
def _update_progress(self, progress):
    """Thread-safe progress update."""
    # CRITICAL: Use root.after() for thread safety
    if hasattr(self.root, 'after'):
        self.root.after(0, lambda: self._update_ui_progress(progress))

def _update_ui_progress(self, progress):
    """Update UI elements (runs on main thread)."""
    # Update progress bars
    self.progress_bar['value'] = progress
    self.progress_label.config(text=f"{int(progress)}%")
```

**Debugging Steps**:
1. **Check Thread Context**:
   ```python
   import threading
   print("Main Thread:", threading.current_thread().name)
   print("Is Main Thread:", threading.current_thread() == threading.main_thread())
   ```

2. **Verify root.after Usage**:
   ```python
   # In thread function:
   print("Using root.after:", hasattr(self.root, 'after'))
   ```

---

## Layer Management Problems

### Issue: `'NoneType' object has no attribute 'application'`

**Symptoms**:
- Layer operations fail immediately
- All geometry creation blocked

**Root Cause**: LayerManagementComponent missing autocad_interface reference

**Solution** (FIXED in previous sessions):
```python
# In RealAutoCADInterface initialization:
self.layer_component = LayerManagementComponent(autocad_interface=self)

# Add missing application property:
@property
def application(self):
    """Provide application property for layer management."""
    return getattr(self, 'app', None)
```

**Debugging Steps**:
1. **Check Layer Component**:
   ```python
   print("Layer Component:", hasattr(interface, 'layer_component'))
   print("Interface Ref:", 
         interface.layer_component.autocad_interface is not None)
   ```

2. **Test Layer Operations**:
   ```python
   try:
       result = interface.set_active_layer("CENTERPOLE")
       print("Layer Set:", result)
   except Exception as e:
       print("Layer Error:", e)
   ```

---

## Environment and Launch Issues

### Issue: Python Path Detection Failures

**Symptoms**:
- Launch scripts fail to find Python
- Import errors when launching

**Solution** (FIXED in launch_spiral_stair_ui.bat):
```bat
REM Production launcher with Python detection
REM Try to find Git Bash installation
if exist "C:\Program Files\Git\bin\bash.exe" (
    set GITBASH_PATH="C:\Program Files\Git\bin\bash.exe"
) else if exist "C:\Program Files (x86)\Git\bin\bash.exe" (  
    set GITBASH_PATH="C:\Program Files (x86)\Git\bin\bash.exe"
) else (
    echo ERROR: Git Bash not found
    pause
    exit /b 1
)

REM Launch through Git Bash
%GITBASH_PATH% -c "export AUTOCAD_MOCK_MODE='%AUTOCAD_MOCK_MODE%' && python src/ui/launch_ui_refactored.py"
```

### Issue: Mock Mode Not Working

**Symptoms**:
- Mock mode flag ignored
- Real AutoCAD still attempted

**Solution**:
```python
# Check environment variable properly
import os

def is_mock_mode():
    mock_mode = os.environ.get('AUTOCAD_MOCK_MODE', 'false').lower()
    return mock_mode in ('true', '1', 'yes', 'on')

# Use in interface creation:
if is_mock_mode():
    return MockAutoCADInterface()
else:
    return RealAutoCADInterface()
```

---

## Systematic Debugging Approach

### Step 1: Environment Verification
```python
# Check critical environment factors
import os
import sys

print("=== ENVIRONMENT CHECK ===")
print(f"Python Version: {sys.version}")
print(f"Python Path: {sys.executable}")
print(f"Working Directory: {os.getcwd()}")
print(f"Mock Mode: {os.environ.get('AUTOCAD_MOCK_MODE', 'Not Set')}")
print(f"Shell: {os.environ.get('SHELL', 'Unknown')}")
```

### Step 2: Component Connectivity Test
```python
# Test each component level
print("=== COMPONENT TEST ===")

# Config Manager
try:
    from src.core.config_manager import ConfigManager
    cm = ConfigManager()
    config = cm.get_default_config()
    print("✅ Config Manager OK")
except Exception as e:
    print(f"❌ Config Manager: {e}")

# AutoCAD Interface
try:
    from src.core.autocad_interface import create_autocad_interface
    interface = create_autocad_interface()
    print("✅ AutoCAD Interface OK")
except Exception as e:
    print(f"❌ AutoCAD Interface: {e}")

# Center Pole Module
try:
    from src.modules.center_pole_module import CenterPoleModule
    module = CenterPoleModule()
    print("✅ Center Pole Module OK")
except Exception as e:
    print(f"❌ Center Pole Module: {e}")
```

### Step 3: End-to-End Flow Test
```python
# Test complete workflow
print("=== WORKFLOW TEST ===")

try:
    # Create components
    config_manager = ConfigManager()
    config = config_manager.get_default_config()
    
    # Validate config
    is_valid, errors = config_manager.validate_config(config)
    print(f"Config Valid: {is_valid}")
    if not is_valid:
        print("Errors:", errors)
    
    # Test module validation
    module = CenterPoleModule()
    param_valid = module.validate_parameters(config)
    print(f"Parameters Valid: {param_valid}")
    
    print("✅ Workflow Test Complete")
    
except Exception as e:
    print(f"❌ Workflow Error: {e}")
    import traceback
    traceback.print_exc()
```

---

## Issue Resolution Checklist

### Before Starting Implementation
- [ ] Git Bash environment confirmed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Python path includes project root
- [ ] Mock mode environment variable set appropriately

### For AutoCAD Connection Issues  
- [ ] Verify Git Bash environment (not Windows CMD)
- [ ] Check AutoCAD 2025 is installed and accessible
- [ ] Test COM interface availability
- [ ] Verify model space access pattern

### For Geometry Creation Issues
- [ ] Check AutoCAD interface initialization
- [ ] Verify component receives valid interface reference
- [ ] Test variant array creation
- [ ] Ensure proper error handling and cleanup

### For Import Path Issues
- [ ] Update all imports to use `src.core.*` format
- [ ] Check Python path includes project root
- [ ] Verify module file locations
- [ ] Test imports manually in Python shell

### For UI Issues
- [ ] Verify thread safety with `root.after()`
- [ ] Check component initialization order
- [ ] Test callback function registration
- [ ] Ensure proper error handling in UI threads

---

## Emergency Debugging Commands

### Quick Status Check
```python
# Run this for rapid system status
import os
os.environ['AUTOCAD_MOCK_MODE'] = 'true'

try:
    from src.core.config_manager import ConfigManager
    from src.modules.center_pole_module import CenterPoleModule
    from src.core.autocad_interface import create_autocad_interface
    
    print("✅ All critical imports successful")
    
    config = ConfigManager().get_default_config()
    module = CenterPoleModule()
    interface = create_autocad_interface()
    
    print("✅ All components instantiate")
    print("✅ System appears functional")
    
except Exception as e:
    print(f"❌ System issue: {e}")
    import traceback
    traceback.print_exc()
```

### Component Isolation Test
```python
# Test individual components in isolation
def test_component(component_class, name):
    try:
        component = component_class()
        print(f"✅ {name} instantiates")
        
        # Test basic functionality
        if hasattr(component, 'get_required_parameters'):
            params = component.get_required_parameters()
            print(f"✅ {name} has {len(params)} required parameters")
        
        return True
    except Exception as e:
        print(f"❌ {name} failed: {e}")
        return False

# Test all modules
from src.modules.center_pole_module import CenterPoleModule
test_component(CenterPoleModule, "Center Pole")
```

This troubleshooting guide provides systematic approaches to diagnosing and fixing the most common issues encountered in the refactored ReStructure system.