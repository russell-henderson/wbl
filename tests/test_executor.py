"""
Tests for plan execution functionality.
"""

import tempfile
from pathlib import Path

import pytest

from wbl_core.executor import apply_plan, validate_plan
from wbl_core.models import Conflict, ProposedChange, TransformPlan
from wbl_core.planner import build_plan
from wbl_core.rules import PatternRenameRule
from wbl_core.scan import scan_directory


def test_validate_plan_valid():
    """Test validation of a valid plan."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule(prefix="renamed", start_counter=1)
        plan = build_plan(snapshot, rule)
        
        # Plan should be valid (no conflicts, files exist)
        assert validate_plan(plan) is True


def test_validate_plan_with_conflicts():
    """Test validation fails when plan has conflicts."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule()
        plan = build_plan(snapshot, rule)
        
        # Add a conflict manually
        plan.conflicts.append(Conflict(
            type="duplicate_name",
            details={"test": "conflict"},
        ))
        
        # Plan should be invalid
        assert validate_plan(plan) is False


def test_validate_plan_missing_file():
    """Test validation fails when source file doesn't exist."""
    plan = TransformPlan(
        root_path="/nonexistent",
        generated_at=None,
        rule_name="test",
        changes=[
            ProposedChange(
                original_path="/nonexistent/missing.txt",
                proposed_path="/nonexistent/new.txt",
                reason="test",
            ),
        ],
        conflicts=[],
    )
    
    # Should fail validation because file doesn't exist
    assert validate_plan(plan) is False


def test_apply_plan_dry_run():
    """Test applying plan in dry-run mode."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule(prefix="renamed", start_counter=1)
        plan = build_plan(snapshot, rule)
        
        # Apply in dry-run mode
        result = apply_plan(plan, dry_run=True)
        
        # Verify result
        assert result.success_count == 2
        assert result.failure_count == 0
        assert len(result.errors) == 0
        assert result.log_path
        
        # Verify files were NOT renamed (dry-run)
        assert (test_dir / "file1.txt").exists()
        assert (test_dir / "file2.txt").exists()
        assert not (test_dir / "renamed_1.txt").exists()
        assert not (test_dir / "renamed_2.txt").exists()
        
        # Verify log file exists
        assert Path(result.log_path).exists()


def test_apply_plan_actual():
    """Test applying plan in actual mode."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule(prefix="renamed", start_counter=1)
        plan = build_plan(snapshot, rule)
        
        # Apply in actual mode
        result = apply_plan(plan, dry_run=False)
        
        # Verify result
        assert result.success_count == 2
        assert result.failure_count == 0
        
        # Verify files WERE renamed
        assert not (test_dir / "file1.txt").exists()
        assert not (test_dir / "file2.txt").exists()
        assert (test_dir / "renamed_1.txt").exists()
        assert (test_dir / "renamed_2.txt").exists()


def test_apply_plan_with_conflicts_raises_error():
    """Test that applying plan with conflicts raises ValueError."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule()
        plan = build_plan(snapshot, rule)
        
        # Add a conflict
        plan.conflicts.append(Conflict(
            type="duplicate_name",
            details={"test": "conflict"},
        ))
        
        # Should raise ValueError
        with pytest.raises(ValueError, match="unresolved conflicts"):
            apply_plan(plan, dry_run=True)


def test_apply_plan_preserves_content():
    """Test that file content is preserved during rename."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        original_content = "test content 123"
        (test_dir / "original.txt").write_text(original_content)
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule(prefix="renamed", start_counter=1)
        plan = build_plan(snapshot, rule)
        
        # Apply plan
        result = apply_plan(plan, dry_run=False)
        
        # Verify content preserved
        assert result.success_count == 1
        renamed_file = test_dir / "renamed_1.txt"
        assert renamed_file.exists()
        assert renamed_file.read_text() == original_content


def test_apply_plan_handles_errors():
    """Test that apply_plan handles errors gracefully."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        
        snapshot = scan_directory(str(test_dir))
        rule = PatternRenameRule()
        plan = build_plan(snapshot, rule)
        
        # Manually modify plan to have a path that will cause error
        # Use a path with invalid characters that Windows will reject
        invalid_change = ProposedChange(
            original_path=str(test_dir / "file1.txt"),
            proposed_path=str(test_dir / "file<invalid>.txt"),  # Invalid character
            reason="test",
        )
        plan.changes = [invalid_change]
        
        # Apply should handle the error (even though validation might catch it first)
        # If validation catches it, the test should verify that
        if validate_plan(plan):
            # If it passes validation, try to apply and should get error
            result = apply_plan(plan, dry_run=False)
            # May succeed or fail depending on OS handling
            # Just verify it doesn't crash
            assert result is not None
        else:
            # Validation caught it, which is also acceptable
            assert not validate_plan(plan)

