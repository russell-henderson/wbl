"""
Tests for rename rule implementations.
"""

import tempfile
from pathlib import Path

import pytest

from wbl_core.models import FileItem
from wbl_core.rules import CityNameRenameRule, PersonNameRenameRule, PatternRenameRule, load_name_list
from wbl_core.scan import scan_directory
from datetime import datetime


def test_load_name_list():
    """Test loading names from a data file."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create a test data file
        data_file = Path(tmpdir) / "test_names.txt"
        data_file.write_text("Alice\nBob\nCharlie\n\nDiana\n")  # Include empty line
        
        names = load_name_list(str(data_file))
        
        assert len(names) == 4
        assert "Alice" in names
        assert "Bob" in names
        assert "Charlie" in names
        assert "Diana" in names


def test_load_name_list_relative_path():
    """Test loading names using relative path that resolves to data/ directory."""
    # This should work if data/city_names.txt exists
    try:
        names = load_name_list("city_names.txt")
        assert len(names) > 0
        assert isinstance(names[0], str)
    except FileNotFoundError:
        pytest.skip("data/city_names.txt not found")


def test_city_name_rename_rule_basic():
    """Test basic city name rename rule functionality."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test data file
        data_file = Path(tmpdir) / "cities.txt"
        data_file.write_text("Austin\nBoston\nChicago\n")
        
        rule = CityNameRenameRule(data_file=str(data_file), shuffle=False)
        
        # Create test file items
        file1 = FileItem(
            full_path="/test/file1.txt",
            directory="/test",
            name="file1.txt",
            extension=".txt",
            size_bytes=100,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        file2 = FileItem(
            full_path="/test/file2.jpg",
            directory="/test",
            name="file2.jpg",
            extension=".jpg",
            size_bytes=200,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        # Apply rule
        change1 = rule.apply(file1)
        change2 = rule.apply(file2)
        
        # Verify changes
        assert change1 is not None
        assert change1.original_path == "/test/file1.txt"
        assert change1.proposed_path.endswith("Austin.txt")
        assert change1.reason == "city_name_rename"
        
        assert change2 is not None
        assert change2.original_path == "/test/file2.jpg"
        assert change2.proposed_path.endswith("Boston.jpg")
        assert change2.reason == "city_name_rename"


def test_city_name_rename_rule_preserves_extension():
    """Test that city name rule preserves file extensions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data_file = Path(tmpdir) / "cities.txt"
        data_file.write_text("Seattle\n")
        
        rule = CityNameRenameRule(data_file=str(data_file), shuffle=False)
        
        file_item = FileItem(
            full_path="/test/image.png",
            directory="/test",
            name="image.png",
            extension=".png",
            size_bytes=100,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        change = rule.apply(file_item)
        assert change is not None
        assert change.proposed_path.endswith(".png")
        assert "Seattle" in change.proposed_path


def test_city_name_rename_rule_exhausts_names():
    """Test that rule returns None when names are exhausted."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data_file = Path(tmpdir) / "cities.txt"
        data_file.write_text("Austin\n")
        
        rule = CityNameRenameRule(data_file=str(data_file), shuffle=False)
        
        file1 = FileItem(
            full_path="/test/file1.txt",
            directory="/test",
            name="file1.txt",
            extension=".txt",
            size_bytes=100,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        file2 = FileItem(
            full_path="/test/file2.txt",
            directory="/test",
            name="file2.txt",
            extension=".txt",
            size_bytes=100,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        # First file should get a name
        change1 = rule.apply(file1)
        assert change1 is not None
        
        # Second file should get None (names exhausted)
        change2 = rule.apply(file2)
        assert change2 is None


def test_person_name_rename_rule_basic():
    """Test basic person name rename rule functionality."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test data file
        data_file = Path(tmpdir) / "persons.txt"
        data_file.write_text("Alice\nBob\nCharlie\n")
        
        rule = PersonNameRenameRule(data_file=str(data_file), shuffle=False)
        
        file1 = FileItem(
            full_path="/test/file1.txt",
            directory="/test",
            name="file1.txt",
            extension=".txt",
            size_bytes=100,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        change = rule.apply(file1)
        
        assert change is not None
        assert change.original_path == "/test/file1.txt"
        assert change.proposed_path.endswith("Alice.txt")
        assert change.reason == "person_name_rename"


def test_person_name_rename_rule_shuffle():
    """Test that shuffle option works for person name rule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        data_file = Path(tmpdir) / "persons.txt"
        data_file.write_text("Alice\nBob\nCharlie\nDiana\n")
        
        # Create two rules with shuffle
        rule1 = PersonNameRenameRule(data_file=str(data_file), shuffle=True)
        rule2 = PersonNameRenameRule(data_file=str(data_file), shuffle=True)
        
        file_item = FileItem(
            full_path="/test/file.txt",
            directory="/test",
            name="file.txt",
            extension=".txt",
            size_bytes=100,
            created_at=datetime.now(),
            modified_at=datetime.now(),
        )
        
        # Both should produce changes, but order may differ
        change1 = rule1.apply(file_item)
        change2 = rule2.apply(file_item)
        
        assert change1 is not None
        assert change2 is not None
        # Names should be from the list (order may vary due to shuffle)
        assert any(name in change1.proposed_path for name in ["Alice", "Bob", "Charlie", "Diana"])


def test_rename_rules_with_scan():
    """Integration test: use rename rules with actual directory scan."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        (test_dir / "file3.jpg").write_text("content3")
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        assert snapshot.summary.total_files == 3
        
        # Create rule with test data
        data_file = Path(tmpdir) / "cities.txt"
        data_file.write_text("Austin\nBoston\nChicago\n")
        
        rule = CityNameRenameRule(data_file=str(data_file), shuffle=False)
        
        # Apply rule to all files
        changes = []
        for file_item in snapshot.files:
            change = rule.apply(file_item)
            if change:
                changes.append(change)
        
        # Verify we got changes for all files
        assert len(changes) == 3
        
        # Verify extensions preserved
        txt_changes = [c for c in changes if c.proposed_path.endswith(".txt")]
        jpg_changes = [c for c in changes if c.proposed_path.endswith(".jpg")]
        assert len(txt_changes) == 2
        assert len(jpg_changes) == 1


def test_pattern_rename_rule_basic():
    """Test basic PatternRenameRule functionality."""
    from datetime import datetime
    
    rule = PatternRenameRule(prefix="test", start_counter=1)
    
    file_item = FileItem(
        full_path="/test/file.txt",
        directory="/test",
        name="file.txt",
        extension=".txt",
        size_bytes=100,
        created_at=datetime.now(),
        modified_at=datetime.now(),
    )
    
    change = rule.apply(file_item)
    
    assert change is not None
    assert change.original_path == "/test/file.txt"
    assert change.proposed_path.endswith("test_1.txt")
    assert change.reason == "pattern_rename"


def test_pattern_rename_rule_counter_increment():
    """Test that PatternRenameRule counter increments correctly."""
    from datetime import datetime
    
    rule = PatternRenameRule(prefix="file", start_counter=10)
    
    file1 = FileItem(
        full_path="/test/a.txt",
        directory="/test",
        name="a.txt",
        extension=".txt",
        size_bytes=100,
        created_at=datetime.now(),
        modified_at=datetime.now(),
    )
    
    file2 = FileItem(
        full_path="/test/b.txt",
        directory="/test",
        name="b.txt",
        extension=".txt",
        size_bytes=100,
        created_at=datetime.now(),
        modified_at=datetime.now(),
    )
    
    change1 = rule.apply(file1)
    change2 = rule.apply(file2)
    
    assert change1.proposed_path.endswith("file_10.txt")
    assert change2.proposed_path.endswith("file_11.txt")


def test_pattern_rename_rule_preserves_extension():
    """Test that PatternRenameRule preserves file extensions."""
    from datetime import datetime
    
    rule = PatternRenameRule(prefix="renamed", start_counter=1)
    
    file_item = FileItem(
        full_path="/test/image.jpg",
        directory="/test",
        name="image.jpg",
        extension=".jpg",
        size_bytes=100,
        created_at=datetime.now(),
        modified_at=datetime.now(),
    )
    
    change = rule.apply(file_item)
    
    assert change.proposed_path.endswith(".jpg")
    assert "renamed_1" in change.proposed_path

