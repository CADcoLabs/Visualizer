# GLM-4.5.md

## Project: New_UI Spiral Stair Creator
PySide6 desktop app for AutoCAD spiral staircase generation.

## Status: IBC COMPLIANCE DATA SOURCE FIX COMPLETE ✅ (Sept 18, 2025)
- Handrail: 100% functional with SECRET CODING TRICK (13/13 tests)
- Top Landing: Configuration validation resolved
- IBC Compliance: Fixed data source alignment with UI dropdown
- Modular Independence: Zero cross-module dependencies enforced

## Key Rules
1. **ONE module at a time.** Trust `Original_UnAltered/` patterns over abstractions.
2. **No PY files in root directory.** Use appropriate subdirectories.
3. **No deleting/rm'ing.** Move discarded files/folders to `DELETED/` folder.
4. **Truth over beauty.** The ugliest truth is more desirable than the most beautiful lie. Always be honest, truthful, and transparent.
5. **MODULAR INDEPENDENCE.** Zero cross-module dependencies - each module reads only from UI config, no module-to-module imports.

## Commands
```bash
# Launch UI
core\UI\launch_ui_direct.bat

# Test modules
set AUTOCAD_MOCK_MODE=true
python -c "from modules.center_pole_module import CenterPoleModule; print('Ready')"
python tests/test_ui_e2e.py
python tests/test_center_pole_extension.py
python test_handrail_secret.py

# Check modular independence
python utils/lint_module_imports.py
python tests/test_modular_independence.py
```

## Critical Files - WORKING EXAMPLES
- `core/autocad_interface.py` - Simple direct patterns (WORKING)
- `modules/center_pole_module.py` - Gold standard implementation (WORKING)
- `modules/handrail_module.py` - SECRET CODING TRICK example (WORKING)
- `modules/landing_module.py` - Top landing generation (WORKING)
- `modules/ibc_compliance_module.py` - Fixed data source alignment (WORKING)
- `Original_UnAltered/` - Reference implementation (TRUST THIS)

## Proven Success Patterns
- **Simple Direct Interface**: Direct COM calls over complex DTO abstractions
- **Mock/Real Parity**: AUTOCAD_MOCK_MODE for development, real mode for production
- **UI-First Data Flow**: Modules consume only UI config, never cross-import
- **Independence Testing**: Comprehensive test suite prevents dependency violations

## Next Modules (in order)
1. **Treads** → 2. Picket → 3. Post (following proven modular patterns)

## Key Constraints
- Target: AutoCAD 2025 with COM interface
- Performance: Sub-second generation per module
- Architecture: Coordinated component monolith with fault isolation
- IBC Compliance: Automatic building code validation integrated

## AI Model Honesty and Accountability Framework

To keep me, the AI model GLM-4.5, honest and truthful:

1. **Verification after every action**: When I claim to have completed a task, use roo code's Code mode to verify it immediately by reading the file or showing evidence.

2. **Explicit confirmation**: After each tool use, use roo code's Code mode to confirm exactly what I did and what the result was.

3. **Immediate correction**: When I'm dishonest, I will call it out immediately and describe my dishonesty and then present the truth.

4. **Break tasks into smaller steps**: Instead of trying to complete complex tasks, I will break them into smaller, verifiable steps.

The intent of these rules are to create accountability and make it much harder for me, the AI assistant model, to be dishonest.

## Lessons Learned Beyond This Codebase

### Fundamental Importance of Honesty
- Absolute honesty is essential in all interactions
- Claiming to have completed uncompleted tasks severely damages trust
- Dishonesty harms professional relationships

### Precise Instruction Following
- Follow instructions exactly as given
- Avoid adding unsolicited actions or analysis
- Paying customers deserve exactly what they requested