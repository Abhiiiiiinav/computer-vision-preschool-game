"""
Bug Condition Exploration Test for Emoji Removal

**Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5**

This test explores the bug condition: Unicode emoji characters exist in the codebase
and fail to render correctly in terminals, text editors, or accessibility tools.

CRITICAL: This test MUST FAIL on unfixed code - failure confirms the bug exists.
DO NOT attempt to fix the test or the code when it fails.

The test encodes the expected behavior (no emojis in codebase) and will validate
the fix when it passes after implementation.
"""

import os
import re
import pytest
from pathlib import Path
from hypothesis import given, strategies as st, settings, HealthCheck


# Define Unicode emoji ranges as per design.md
EMOJI_RANGES = [
    (0x1F300, 0x1F9FF),  # Miscellaneous Symbols and Pictographs, Emoticons, etc.
    (0x2600, 0x26FF),    # Miscellaneous Symbols
    (0x2700, 0x27BF),    # Dingbats
    (0x2300, 0x23FF),    # Miscellaneous Technical
    (0x2190, 0x21FF),    # Arrows
]


def contains_emoji_character(text: str) -> bool:
    """
    Check if text contains any Unicode emoji character.
    
    Returns True if any character falls within the defined emoji ranges.
    """
    for char in text:
        code_point = ord(char)
        for start, end in EMOJI_RANGES:
            if start <= code_point <= end:
                return True
    return False


def find_emojis_in_file(file_path: Path) -> list[tuple[int, str, str]]:
    """
    Find all lines containing emojis in a file.
    
    Returns list of tuples: (line_number, line_content, emoji_characters)
    """
    emojis_found = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, start=1):
                if contains_emoji_character(line):
                    # Extract the actual emoji characters
                    emoji_chars = [char for char in line if contains_emoji_character(char)]
                    emojis_found.append((line_num, line.strip(), ''.join(emoji_chars)))
    except (UnicodeDecodeError, PermissionError):
        # Skip files that can't be read as UTF-8 or don't have permission
        pass
    
    return emojis_found


def get_all_target_files() -> list[Path]:
    """
    Get all .md and .py files in the project (excluding .git, __pycache__, etc.)
    """
    project_root = Path(__file__).parent.parent
    target_files = []
    
    # Directories to exclude
    exclude_dirs = {'.git', '__pycache__', '.pytest_cache', '.kiro', 'venv', 'env', '.venv'}
    
    for ext in ['*.md', '*.py']:
        for file_path in project_root.rglob(ext):
            # Skip if any parent directory is in exclude list
            if any(part in exclude_dirs for part in file_path.parts):
                continue
            target_files.append(file_path)
    
    return target_files


class TestEmojiRemovalBugCondition:
    """
    Property 1: Bug Condition - Unicode Emoji Detection Across Codebase
    
    EXPECTED OUTCOME: This test FAILS on unfixed code (proves emojis exist)
    """
    
    def test_no_emojis_in_markdown_files(self):
        """
        Test that NO markdown files contain emoji characters.
        
        EXPECTED TO FAIL: Will find emojis in VISUAL_PROJECT_OVERVIEW.md, START_HERE.md,
        README.md, and other documentation files.
        
        Counterexamples will show: 📊, 🎯, ✅, ❌, 🔄, 💡, 🚀, 👉, etc.
        """
        project_root = Path(__file__).parent.parent
        markdown_files = []
        
        # Find all markdown files
        exclude_dirs = {'.git', '__pycache__', '.pytest_cache', '.kiro', 'venv', 'env', '.venv'}
        for file_path in project_root.rglob('*.md'):
            if any(part in exclude_dirs for part in file_path.parts):
                continue
            markdown_files.append(file_path)
        
        # Track all files with emojis
        files_with_emojis = {}
        
        for file_path in markdown_files:
            emojis = find_emojis_in_file(file_path)
            if emojis:
                files_with_emojis[str(file_path.relative_to(project_root))] = emojis
        
        # Document counterexamples
        if files_with_emojis:
            error_msg = "\n\n=== BUG CONDITION CONFIRMED: Emojis found in markdown files ===\n\n"
            for file_path, emoji_list in files_with_emojis.items():
                error_msg += f"\nFile: {file_path}\n"
                for line_num, line_content, emoji_chars in emoji_list[:5]:  # Show first 5
                    error_msg += f"  Line {line_num}: {emoji_chars} | {line_content[:80]}\n"
                if len(emoji_list) > 5:
                    error_msg += f"  ... and {len(emoji_list) - 5} more lines with emojis\n"
            
            error_msg += f"\n\nTotal: {len(files_with_emojis)} markdown files contain emojis\n"
            error_msg += "This confirms the bug exists. Emojis must be replaced with ASCII characters.\n"
            
            pytest.fail(error_msg)
    
    def test_no_emojis_in_python_files(self):
        """
        Test that NO Python files contain emoji characters.
        
        EXPECTED TO FAIL: Will find emojis in test files (✓, ✅, ❌),
        teacher_admin.py (🔧, 🔒, 🚪), and test launcher files (🤚, 🖱️, 💡).
        """
        project_root = Path(__file__).parent.parent
        python_files = []
        
        # Find all Python files
        exclude_dirs = {'.git', '__pycache__', '.pytest_cache', '.kiro', 'venv', 'env', '.venv'}
        for file_path in project_root.rglob('*.py'):
            if any(part in exclude_dirs for part in file_path.parts):
                continue
            python_files.append(file_path)
        
        # Track all files with emojis
        files_with_emojis = {}
        
        for file_path in python_files:
            emojis = find_emojis_in_file(file_path)
            if emojis:
                files_with_emojis[str(file_path.relative_to(project_root))] = emojis
        
        # Document counterexamples
        if files_with_emojis:
            error_msg = "\n\n=== BUG CONDITION CONFIRMED: Emojis found in Python files ===\n\n"
            for file_path, emoji_list in files_with_emojis.items():
                error_msg += f"\nFile: {file_path}\n"
                for line_num, line_content, emoji_chars in emoji_list[:5]:  # Show first 5
                    error_msg += f"  Line {line_num}: {emoji_chars} | {line_content[:80]}\n"
                if len(emoji_list) > 5:
                    error_msg += f"  ... and {len(emoji_list) - 5} more lines with emojis\n"
            
            error_msg += f"\n\nTotal: {len(files_with_emojis)} Python files contain emojis\n"
            error_msg += "This confirms the bug exists. Emojis must be replaced with ASCII characters.\n"
            
            pytest.fail(error_msg)
    
    @given(st.text(min_size=1, max_size=100))
    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture], max_examples=50)
    def test_emoji_detection_function_property(self, text: str):
        """
        Property-based test: Verify emoji detection function works correctly.
        
        For any text containing characters in emoji ranges, contains_emoji_character
        should return True. For text without emoji characters, it should return False.
        """
        has_emoji = contains_emoji_character(text)
        
        # Manually check if text has emoji
        actual_has_emoji = False
        for char in text:
            code_point = ord(char)
            for start, end in EMOJI_RANGES:
                if start <= code_point <= end:
                    actual_has_emoji = True
                    break
            if actual_has_emoji:
                break
        
        assert has_emoji == actual_has_emoji, \
            f"Emoji detection mismatch for text: {repr(text[:50])}"
    
    def test_comprehensive_emoji_scan(self):
        """
        Comprehensive scan: Test that NO files in the entire codebase contain emojis.
        
        EXPECTED TO FAIL: This is the main bug condition test that will fail on
        unfixed code and pass after the fix is implemented.
        
        This test scans all .md and .py files and reports ALL emoji occurrences.
        """
        all_files = get_all_target_files()
        project_root = Path(__file__).parent.parent
        
        # Track all files with emojis
        all_files_with_emojis = {}
        total_emoji_lines = 0
        
        for file_path in all_files:
            emojis = find_emojis_in_file(file_path)
            if emojis:
                rel_path = str(file_path.relative_to(project_root))
                all_files_with_emojis[rel_path] = emojis
                total_emoji_lines += len(emojis)
        
        # Document comprehensive counterexamples
        if all_files_with_emojis:
            error_msg = "\n\n" + "="*80 + "\n"
            error_msg += "BUG CONDITION EXPLORATION: Comprehensive Emoji Scan Results\n"
            error_msg += "="*80 + "\n\n"
            error_msg += f"Found emojis in {len(all_files_with_emojis)} files "
            error_msg += f"({total_emoji_lines} total lines with emojis)\n\n"
            
            # Group by file type
            md_files = {k: v for k, v in all_files_with_emojis.items() if k.endswith('.md')}
            py_files = {k: v for k, v in all_files_with_emojis.items() if k.endswith('.py')}
            
            if md_files:
                error_msg += f"\n--- MARKDOWN FILES ({len(md_files)} files) ---\n"
                for file_path, emoji_list in sorted(md_files.items()):
                    error_msg += f"\n{file_path} ({len(emoji_list)} lines):\n"
                    for line_num, line_content, emoji_chars in emoji_list[:3]:
                        error_msg += f"  L{line_num}: {emoji_chars} | {line_content[:70]}\n"
                    if len(emoji_list) > 3:
                        error_msg += f"  ... +{len(emoji_list) - 3} more\n"
            
            if py_files:
                error_msg += f"\n--- PYTHON FILES ({len(py_files)} files) ---\n"
                for file_path, emoji_list in sorted(py_files.items()):
                    error_msg += f"\n{file_path} ({len(emoji_list)} lines):\n"
                    for line_num, line_content, emoji_chars in emoji_list[:3]:
                        error_msg += f"  L{line_num}: {emoji_chars} | {line_content[:70]}\n"
                    if len(emoji_list) > 3:
                        error_msg += f"  ... +{len(emoji_list) - 3} more\n"
            
            error_msg += "\n" + "="*80 + "\n"
            error_msg += "CONCLUSION: Bug condition confirmed. Emojis exist in codebase.\n"
            error_msg += "These emojis fail to render correctly in terminals, text editors,\n"
            error_msg += "and accessibility tools. They must be replaced with ASCII characters.\n"
            error_msg += "="*80 + "\n"
            
            pytest.fail(error_msg)


if __name__ == "__main__":
    # Allow running this test directly for exploration
    pytest.main([__file__, "-v", "-s"])
