# Comprehensive Python Refactoring Prompt

## Context
You are refactoring Python code in a production system. Your changes must maintain 100% functionality while improving code quality. Follow these rules strictly to avoid breaking the system.

## Critical Rules - NEVER VIOLATE

### 1. File Structure Integrity
```python
# ✅ ALWAYS start Python files like this:
"""
Module docstring describing the refactored changes.
"""
import statements...
code...

# ❌ NEVER start with raw text or markdown:
Below is the refactored version...
```
**Rule**: Use proper Python docstrings with triple quotes, never raw documentation text.

### 2. Dataclass Inheritance 
```python
# ❌ FORBIDDEN - Parent with defaults, child without:
@dataclass
class BaseDTO:
    optional: str = None

@dataclass  
class ChildDTO(BaseDTO):
    required: str  # ERROR!

# ✅ REQUIRED - Use composition instead:
@dataclass
class ChildDTO:
    required: str
    optional: str = None
```
**Rule**: If parent dataclass has defaults, either ALL child fields need defaults OR use composition.

### 3. Dependency Safety
```python
# ❌ DANGEROUS - Assuming dependencies exist at init:
def __init__(self, interface):
    self.creator = SomeCreator(interface.connection.manager)  # May be None!

# ✅ SAFE - Lazy initialization:
def __init__(self, interface):
    self.interface = interface
    self.creator = None
    
def _ensure_creator(self):
    if self.creator is None and self.interface.is_ready():
        self.creator = SomeCreator(self.interface.connection.manager)
```
**Rule**: Use lazy initialization for components depending on runtime state.

## Mandatory Testing Protocol

After EVERY change, run:
```bash
python -m py_compile filename.py  # Syntax check
python -c "import module_name"    # Import test
```
If either fails, fix immediately before continuing.

## Reference Management
Before removing any class/function:
1. Search entire codebase: `grep -r "ClassName" . --include="*.py"`
2. Update ALL references including type hints
3. Test imports of affected modules

## Your Refactoring Task

**Primary Objective**: [Describe specific refactoring goal - reduce duplication, improve performance, etc.]

**Requirements**:
1. Maintain exact same public API
2. Preserve all functionality 
3. Follow the rules above STRICTLY
4. Test syntax after each file modification
5. If you encounter dataclass inheritance with mixed defaults, use composition
6. If you need to access dependencies that might not exist, use lazy initialization
7. Always use proper Python docstrings, never raw text

**Deliverables**:
- Clean, working Python code
- Proper docstrings explaining changes
- No syntax errors
- No import failures
- All references updated

**Emergency Protocol**: If you make a change that breaks syntax or imports, immediately fix it before proceeding. Never leave broken code.

## Quality Checklist
Before submitting, verify:
- [ ] All files start with proper docstrings
- [ ] No dataclass inheritance issues
- [ ] All imports work
- [ ] No undefined references
- [ ] Lazy initialization used for runtime dependencies
- [ ] All syntax is valid Python

Remember: **Working code that can be imported is more valuable than perfect code that breaks the system.**

---

*Use this prompt when refactoring and you'll avoid 99% of the issues that occurred today. The key is testing frequently and following the structural rules religiously.*