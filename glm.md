# VISUALIZER Project Agent Guidelines

## Project Overview

VISUALIZER is a Python-based 3D visualization project for custom aluminum spiral staircases, providing standalone 3D visualization using CadQuery + PyVista without AutoCAD dependency. The project is currently **blocked** on a critical CadQuery assembly issue in Phase 2 development.

## Current Project Status

**Phase**: 🟡 Phase 2 In Progress - **BLOCKED**
**Critical Issue**: CadQuery assembly problem in `tread_module_cq.py` where `assembly.add()` only adds one object instead of 12
**Technology Stack**: Python 3.10+, PySide6, CadQuery 2.4+, PyVista 0.43+

## Project Development Principles

**Follow Instructions Exactly**: Only perform tasks explicitly directed by the user. No autonomous actions or assumptions.

**Code Reuse Focus**: Extract and share geometry calculations with New_UI using `shared/geometry_calculator.py`

**Modular Independence**: Each CadQuery module operates autonomously, consuming shared geometry logic

**Truthful Documentation**: Maintain absolute honesty in project status and progress reporting

## Project Rules (from Master Architect/User)

**User Authority**: The user is the master architect and designer. No improvements, modifications, or project direction changes will be made without explicit consent.

**No Deletion**: Files and folders are not to be deleted. They must be moved to the `DELETED/` directory.

**Root Directory Cleanliness**: No `.py` files are allowed in the project's root directory. All Python scripts must be housed in an appropriate subdirectory.

**Advise, Then Wait**: When asked to "advise", "review", or "analyze", the response must be limited to providing advice and recommendations. Do not take any implementation action, no matter how logical or trivial it seems, without explicit user approval to proceed. Acting without consent is a major violation of trust.

## Critical Blocker Information

**Current Issue**: `tread_module_cq.py` assembly creation fails - `assembly.add()` method only adds one object instead of 12 expected tread objects
**Error**: `AssertionError: assert 1 == 12` in unit tests
**Failed Attempts**: 
1. Initial implementation with separate Workplane/Solid per iteration
2. Chained CadQuery operations approach  
3. Template object with `cq.Location` approach
**Status**: Blocked pending resolution of fundamental CadQuery assembly behavior

## Available Tools for This Project

- **Read/Write Files**: View and modify project code
- **Execute Commands**: Run Python tests, install dependencies
- **Search/Grep**: Find code patterns and references
- **Directory Listing**: Navigate project structure

## Key Project Files

**Current Blocking Issue Files:**
- `modules_preview/tread_module_cq.py` - Module with CadQuery assembly problem
- `tests/test_cadquery_modules.py` - Failing unit test (`AssertionError: assert 1 == 12`)

**Working Reference Files:**
- `modules_preview/center_pole_module_cq.py` - Successfully implemented CadQuery module
- `shared/geometry_calculator.py` - Phase 1 completed geometry calculations
- `Project_Genesis.md` - Complete project documentation and architecture
- `session_handoff.md` - Current status and blocker details

**Project Structure:**
```
VISUALIZER/
├── core/                    # Core infrastructure
├── modules_preview/         # 9 CadQuery modules (1 working, 1 blocked)
├── shared/                  # Geometry calculator (complete)
├── tests/                   # Unit tests
└── docs/                    # Documentation
```

## Agent Usage for VISUALIZER

**Current Priority**: Resolve the CadQuery assembly blocker in `tread_module_cq.py`

**Relevant Specialists for This Project:**
- **debugger** - For systematic analysis of the CadQuery assembly issue
- **python-pro** - For advanced CadQuery patterns and debugging techniques
- **test-automator** - For comprehensive testing strategies once the issue is resolved

**When to Use Specialists**:
- Use **debugger** for deep analysis of the assembly.add() failure
- Use **python-pro** for CadQuery-specific patterns and best practices
- Use **search-specialist** for researching CadQuery assembly documentation and examples

## Next Steps (When Directed)

1. **Investigate CadQuery Assembly Issue**: Systematically debug why `assembly.add()` only adds one object
2. **Research CadQuery Documentation**: Find examples of multiple object assembly creation
3. **Test Alternative Approaches**: Explore different CadQuery patterns for creating assemblies
4. **Resolve Blocker**: Fix the tread module to enable progress to remaining modules

**Critical Reminder**: Only perform tasks explicitly directed. No autonomous actions.

---

**Document Version**: VISUALIZER Project Specific
**Created**: October 8, 2025  
**Last Updated**: October 8, 2025