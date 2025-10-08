# ReStructure System Architecture - Visual Guide

## How to View the Mermaid Diagram

### Option 1: VS Code with Mermaid Extension
1. **Install Extension**: "Mermaid Markdown Syntax Highlighting" by Matt Bierner
2. **View**: Open `ARCHITECTURE_DIAGRAM.mmd` in VS Code
3. **Preview**: Press `Ctrl+Shift+V` (Windows) or `Cmd+Shift+V` (Mac) for preview
4. **Alternative**: Right-click file → "Open Preview"

### Option 2: Online Mermaid Live Editor
1. **Go to**: https://mermaid.live
2. **Copy content** from `ARCHITECTURE_DIAGRAM.mmd`
3. **Paste** into the editor
4. **View** the rendered diagram immediately

### Option 3: GitHub (Web Browser)
1. **Push changes** to GitHub repo
2. **Navigate** to `ARCHITECTURE_DIAGRAM.mmd` in browser
3. **GitHub automatically renders** Mermaid diagrams

### Option 4: Markdown Preview Enhanced (VS Code)
1. **Install**: "Markdown Preview Enhanced" extension
2. **Create**: New `.md` file with mermaid code block:
   ```markdown
   ```mermaid
   [paste diagram content here]
   ```
   ```
3. **Preview**: Right-click → "Markdown Preview Enhanced: Open Preview"

---

## Text-Based Architecture Overview

Since Mermaid might be tricky, here's the same information in easy-to-read text format:

```
ReStructure - Modular Spiral Stair Creator System
═══════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────┐
│                    USER INTERFACE LAYER                        │
├─────────────────────────────────────────────────────────────────┤
│ • Main UI Shell (main_ui_working.py)                           │
│ • Configuration Panel (configuration_panel.py)                 │
│ • Main Shell Component (main_shell.py)                        │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                   ORCHESTRATION LAYER                          │
├─────────────────────────────────────────────────────────────────┤
│ • Master Stair Orchestrator (orchestrator.py)                 │
│ • Configuration Manager (config_manager.py)                   │
│ • IBC Compliance Module (compliance/)                         │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                 AUTOCAD INTERFACE LAYER                        │
├─────────────────────────────────────────────────────────────────┤
│ • AutoCAD Interface Factory (create_autocad_interface)         │
│ • Real AutoCAD Interface ──────┐                              │
│ • Mock AutoCAD Interface       │                              │
└────────────────────────────────┼───────────────────────────────┘
                                 │
                    ┌────────────┴─────────────┐
                    ▼                          ▼
        ┌─────────────────────┐    ┌─────────────────────┐
        │  REAL COMPONENTS    │    │  MOCK COMPONENTS    │
        ├─────────────────────┤    ├─────────────────────┤
        │ • Connection Mgmt   │    │ • Mock Interface    │
        │ • Layer Management  │    │   Component         │
        │ • Geometry Creation │    │                     │
        │ • Entity Operations │    │                     │
        └─────────────────────┘    └─────────────────────┘
                    │
                    ▼
        ┌─────────────────────┐
        │   AUTOCAD 2025      │
        │   APPLICATION       │
        └─────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                COMPONENT COORDINATION LAYER                     │
├─────────────────────────────────────────────────────────────────┤
│ Generation Order (Structurally Logical):                       │
│                                                                │
│ 1. CENTER POLE ────► Foundation                               │
│ 2. TREADS ─────────► Structure                                │
│ 3. LANDINGS ───────► Platforms                                │
│ 4. POSTS ──────────► Supports (if horizontal pickets)         │
│ 5. HANDRAILS ──────► Safety                                   │
│ 6. VERTICAL PICKETS ► Finishing - Vertical balusters          │
│ 7. HORIZONTAL PICKETS ► Finishing - Horizontal rails           │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                MODULE WORKER COMPONENTS                         │
├─────────────────────────────────────────────────────────────────┤
│ Each Coordinator Module delegates to 4 Worker Components:       │
│                                                                │
│ TREAD MODULE:                   HORIZONTAL PICKET MODULE:       │
│ • Calculation Component         • Calculation Component         │
│ • Compliance Component          • Compliance Component          │
│ • Geometry Component           • Geometry Component            │
│ • Management Component         • Management Component          │
│                                                                │
│ IBC COMPLIANCE MODULE:                                         │
│ • IBC Compliance (ibc_compliance.py)                          │
│ • Compliance Reporter (compliance_reporter.py)                │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   CORE INFRASTRUCTURE                           │
├─────────────────────────────────────────────────────────────────┤
│ ALL components inherit from and depend on:                      │
│                                                                │
│ • BaseStairComponent (base_component.py)                       │
│ • Logging System (logging_config.py)                          │
│ • Exception Handling (exceptions.py)                          │
│ • Configuration Schema Validation                             │
└─────────────────────────────────────────────────────────────────┘
```

## Component Flow Explanation

### 1. **User Interaction**
```
User → UI Shell → Configuration Panel → Generate Button
```

### 2. **Orchestration**
```
UI → Master Orchestrator → Configuration Manager → Validation
```

### 3. **AutoCAD Connection**
```
Orchestrator → AutoCAD Factory → Real/Mock Interface → Components
```

### 4. **Module Generation**
```
Orchestrator → Module Coordinators → Worker Components → AutoCAD
```

### 5. **Geometry Creation**
```
Components → AutoCAD Interface → AutoCAD Application → Drawing
```

## Key Architecture Principles

### ✅ **Coordinated Component Pattern**
- **Coordinators** manage lifecycle and delegate tasks
- **Workers** handle specific responsibilities 
- **Zero cross-dependencies** between components

### ✅ **Dependency Injection**
- AutoCAD interface injected into all modules
- Configuration passed down through layers
- Mock/Real mode transparent to modules

### ✅ **Modular Independence** 
- Each module can generate independently
- Failure in one module doesn't affect others
- Components are self-contained

## Current Status Indicators

```
Component Status Legend:
✅ WORKING    - Fully functional
⚠️  PARTIAL   - Works but needs improvement  
🔴 BROKEN     - Not functional/missing
🔧 NEEDS WORK - Basic structure, needs implementation
```

### Infrastructure Status:
- ✅ Architecture Design
- 🔴 Missing Core Files (restored during assessment)
- ⚠️  Import Structure  
- 🔧 Configuration System

### Module Status:
- 🔧 Center Pole - Basic structure, needs geometry
- ⚠️  Treads - Moderate implementation 
- ⚠️  Handrails - Moderate implementation
- ⚠️  Vertical Pickets - Moderate implementation
- 🔧 Horizontal Pickets - Basic structure
- 🔴 Landing - String attribute error
- 🔧 Posts - Basic structure

This text-based view should be much easier to understand than wrestling with Mermaid syntax!