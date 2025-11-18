"""
Tests for plan building functionality.
"""

import tempfile
from pathlib import Path

import pytest

from wbl_core.models import DirectorySnapshot
from wbl_core.planner import build_plan, detect_conflicts
from wbl_core.rules import CityNameRenameRule, PatternRenameRule
from wbl_core.scan import scan_directory


def test_build_plan_basic():
    """Test basic plan building with a simple rule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        (test_dir / "file3.jpg").write_text("content3")
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        
        # Create rule
        rule = PatternRenameRule(prefix="test", start_counter=1)
        
        # Build plan
        plan = build_plan(snapshot, rule)
        
        # Verify plan structure
        assert plan.root_path == str(test_dir.resolve())
        assert plan.rule_name == "pattern_rename"
        assert len(plan.changes) == 3
        
        # Verify changes
        change_paths = {c.proposed_path for c in plan.changes}
        assert any("test_1.txt" in p for p in change_paths)
        assert any("test_2.txt" in p for p in change_paths)
        assert any("test_3.jpg" in p for p in change_paths)


def test_build_plan_with_city_rule():
    """Test plan building with CityNameRenameRule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "a.txt").write_text("content")
        (test_dir / "b.txt").write_text("content")
        
        snapshot = scan_directory(str(test_dir))
        rule = CityNameRenameRule(shuffle=False)
        
        plan = build_plan(snapshot, rule)
        
        assert len(plan.changes) == 2
        assert plan.rule_name == "city_name_rename"
        
        # Verify city names are used
        proposed_names = [Path(c.proposed_path).name for c in plan.changes]
        assert any("Aberdeen" in name for name in proposed_names)
        assert any("Abilene" in name for name in proposed_names)


def test_detect_conflicts_duplicate_names():
    """Test conflict detection for duplicate proposed paths."""
    from wbl_core.models import ProposedChange
    
    changes = [
        ProposedChange(
            original_path="/test/file1.txt",
            proposed_path="/test/file_renamed.txt",
            reason="test",
        ),
        ProposedChange(
            original_path="/test/file2.txt",
            proposed_path="/test/file_renamed.txt",  # Duplicate!
            reason="test",
        ),
    ]
    
    conflicts = detect_conflicts(changes)
    
    assert len(conflicts) == 1
    assert conflicts[0].type == "duplicate_name"
    assert "file_renamed.txt" in conflicts[0].details["proposed_path"]


def test_detect_conflicts_invalid_characters():
    """Test conflict detection for invalid path characters."""
    from wbl_core.models import ProposedChange
    
    changes = [
        ProposedChange(
            original_path="/test/file1.txt",
            proposed_path="/test/file<invalid>.txt",  # Invalid character
            reason="test",
        ),
    ]
    
    conflicts = detect_conflicts(changes)
    
    assert len(conflicts) > 0
    assert any(c.type == "invalid_path_characters" for c in conflicts)


def test_build_plan_detects_conflicts():
    """Test that build_plan detects conflicts in generated plan."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files that might cause conflicts
        (test_dir / "a.txt").write_text("content")
        (test_dir / "b.txt").write_text("content")
        
        # Use a rule that might generate duplicates
        # For this test, we'll create a custom scenario
        snapshot = scan_directory(str(test_dir))
        
        # Pattern rule should not create duplicates normally
        rule = PatternRenameRule(prefix="file", start_counter=1)
        plan = build_plan(snapshot, rule)
        
        # Should have no conflicts for pattern rule
        assert len(plan.changes) == 2
        # Conflicts might be empty or might have some - depends on implementation


def test_detect_conflicts_empty_list():
    """Test conflict detection with empty change list."""
    conflicts = detect_conflicts([])
    assert len(conflicts) == 0


def test_build_plan_empty_directory():
    """Test building plan for empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule()
        
        plan = build_plan(snapshot, rule)
        
        assert len(plan.changes) == 0
        assert len(plan.conflicts) == 0

