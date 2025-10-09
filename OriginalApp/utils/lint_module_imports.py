#!/usr/bin/env python3
"""
Import Linter - Enforces modular independence by blocking cross-module imports.
Run this before commits to prevent architectural violations.
"""

import ast
import sys
from pathlib import Path
from typing import List, Dict


class ImportLinter:
    """Lints module imports to enforce independence."""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.modules_dir = self.project_root / "modules"
        self.violations = []

    def lint_all_modules(self) -> bool:
        """Lint all modules for forbidden imports. Returns True if clean."""
        violations_found = False

        print("IMPORT LINTER - Enforcing Modular Independence")
        print("=" * 50)

        for module_file in self.modules_dir.glob("*.py"):
            if module_file.name == "__init__.py":
                continue

            violations = self._lint_file(module_file)
            if violations:
                violations_found = True
                print(f"\nVIOLATIONS in {module_file.name}:")
                for violation in violations:
                    print(f"  - {violation}")

        if not violations_found:
            print("PASS: All modules follow import independence rules")
            return True
        else:
            print(f"\nFAIL: Found violations in modules")
            return False

    def _lint_file(self, file_path: Path) -> List[str]:
        """Lint a single file for forbidden imports."""
        violations = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                tree = ast.parse(f.read())

            for node in ast.walk(tree):
                # Check from imports
                if isinstance(node, ast.ImportFrom):
                    if node.module and self._is_forbidden_import(node.module):
                        violations.append(f"from {node.module} import {', '.join(alias.name for alias in node.names)}")

                # Check direct imports
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if self._is_forbidden_import(alias.name):
                            violations.append(f"import {alias.name}")

        except Exception as e:
            violations.append(f"PARSE ERROR: {e}")

        return violations

    def _is_forbidden_import(self, import_name: str) -> bool:
        """Check if an import is forbidden."""
        forbidden_patterns = [
            "modules.",  # Any cross-module import
            "modules.components.",  # Component cross-imports
        ]

        return any(import_name.startswith(pattern) for pattern in forbidden_patterns)


def main():
    """Main entry point for import linting."""
    if len(sys.argv) > 1:
        project_root = sys.argv[1]
    else:
        project_root = "."

    linter = ImportLinter(project_root)
    is_clean = linter.lint_all_modules()

    if not is_clean:
        print("\nFAILED: Cross-module imports detected")
        print("Fix violations before committing code")
        sys.exit(1)
    else:
        print("\nPASSED: Modular independence maintained")
        sys.exit(0)


if __name__ == "__main__":
    main()