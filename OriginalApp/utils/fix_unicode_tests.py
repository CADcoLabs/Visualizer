#!/usr/bin/env python3
"""
Fix Unicode characters in test files that cause encoding issues
"""

import os
import re

# Unicode to ASCII replacements
UNICODE_REPLACEMENTS = {
    '✓': 'PASS',
    '✗': 'FAIL',
    '❌': 'ERROR',
    '🎉': 'SUCCESS',
    '⚠️': 'WARNING',
    '🔧': 'TOOL',
    '🚀': 'READY',
    '💯': '100%',
    '📊': 'DATA',
    '⭐': 'STAR',
    '🏗️': 'BUILD',
    '🔍': 'SEARCH'
}

def fix_file_unicode(file_path):
    """Fix Unicode characters in a single file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content

        # Replace Unicode characters
        for unicode_char, ascii_replacement in UNICODE_REPLACEMENTS.items():
            content = content.replace(unicode_char, ascii_replacement)

        # Only write if changes were made
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Fixed Unicode in: {file_path}")
            return True
        else:
            print(f"No Unicode issues in: {file_path}")
            return False

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return False

def main():
    """Fix Unicode in all test files"""
    test_files = [
        'tests/test_ui_e2e.py',
        'tests/test_ui_integration.py',
        'tests/test_ui_components.py',
        'tests/run_tests.py'
    ]

    fixed_count = 0

    for test_file in test_files:
        if os.path.exists(test_file):
            if fix_file_unicode(test_file):
                fixed_count += 1
        else:
            print(f"File not found: {test_file}")

    print(f"\nFixed Unicode issues in {fixed_count} files")

if __name__ == "__main__":
    main()