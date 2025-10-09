# VISUALIZER Quick Start Guide

**Date**: October 9, 2025
**Status**: Phase 1 Complete - UI Functional

---

## Launching the Application

Simply double-click:
```
Launch_Visualizer.bat
```

Or from command line:
```bash
python scripts\simple_launch.py
```

---

## What Works Right Now

✅ **UI Components:**
- Basic Parameters tab (outside diameter, height, rotation, treads)
- Handrail tab (configuration and settings)
- Pickets tab (vertical and horizontal picket settings)
- Advanced Settings tab
- Generate tab (currently shows specs, no graphics yet)

✅ **Functionality:**
- Input field validation
- IBC compliance checking
- Configuration save/load (CSV)
- Tooltip system
- Theme support (light/dark)

❌ **What's NOT Working (Intentionally):**
- 3D graphics output (Phase 3)
- Actual stair generation (Phase 3)
- Export to AutoCAD (not needed)

---

## Testing Checklist

**Phase 2 Goals - Verify Input Validation:**

1. **Basic Parameters Tab:**
   - [ ] Enter valid stair dimensions
   - [ ] Test invalid inputs (negative numbers, zero, etc.)
   - [ ] Verify center pole diameter dropdown works
   - [ ] Check clockwise/counter-clockwise radio buttons
   - [ ] Verify tooltips display on hover

2. **IBC Compliance:**
   - [ ] Check if compliance messages appear
   - [ ] Verify 4-inch sphere rule calculations
   - [ ] Test tread depth validation
   - [ ] Test riser height validation

3. **Configuration Management:**
   - [ ] Save configuration to CSV
   - [ ] Load configuration from CSV
   - [ ] Verify all values restore correctly

4. **UI Behavior:**
   - [ ] Test tab navigation
   - [ ] Check theme switching (if available)
   - [ ] Verify status bar messages
   - [ ] Test window resize/close

---

## Reporting Issues

When testing, note:
- Which tab you're on
- What you entered
- Expected behavior
- Actual behavior
- Any error messages

---

## What's Different from OriginalApp

**Intentional Changes:**
- No AutoCAD integration (uses mock interface)
- No 3D graphics output yet (Phase 3)
- Simplified launcher (one batch file vs multiple)

**Should Be Identical:**
- UI layout and appearance
- Input validation rules
- IBC compliance calculations
- Configuration file format

---

## Next Development Phase

**Phase 2 Focus:**
- Ensure all input validation matches OriginalApp exactly
- Fix any deviations in UI behavior
- Verify IBC compliance calculations are accurate
- Test with various stair configurations

**Phase 3 (Future):**
- Add basic 3D visualization (if needed)
- Implement incremental rendering
- Export functionality

---

## Files You Care About

**User Files:**
- `Launch_Visualizer.bat` - Start here!
- `scripts/simple_launch.py` - The actual launcher
- `config/default_config.json` - Default settings
- `config/tooltips.json` - Tooltip text

**Important Docs:**
- `PROJECT_RECOVERY_PLAN.md` - Full recovery strategy
- `session_handoff.md` - Detailed current status
- `ISSUES_PRIORITY_REPORT.md` - Original issues (mostly fixed)

**Don't Touch:**
- `modules_preview/` - 3D stuff (Phase 3)
- `DELETED/` - Old files kept for reference
- `scripts/` - Old complex launchers

---

## Quick Troubleshooting

**App won't launch:**
- Check Python is installed: `python --version`
- Install PySide6: `pip install PySide6`

**UI looks broken:**
- Check all files copied from OriginalApp
- Verify `core/UI/utils/` directory exists

**Want to reset:**
- Delete any saved configurations
- Use default_config.json values

---

**Ready to test!** Just run `Launch_Visualizer.bat` and start entering stair parameters.
