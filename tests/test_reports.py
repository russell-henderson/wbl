"""
Tests for report generation functionality.
"""

import csv
import tempfile
from pathlib import Path

import pytest

from wbl_core.models import DirectorySnapshot
from wbl_core.reports import write_path_list, write_tabular_report, write_tree_report
from wbl_core.scan import scan_directory


def test_write_tree_report_basic():
    """Test basic tree report generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        (test_dir / "subdir").mkdir()
        (test_dir / "subdir" / "file3.txt").write_text("content3")
        
        # Scan and generate report
        snapshot = scan_directory(str(test_dir))
        report_path = Path(tmpdir) / "tree_report.txt"
        write_tree_report(snapshot, str(report_path))
        
        # Verify report file exists
        assert report_path.exists()
        
        # Read and verify content
        content = report_path.read_text(encoding="utf-8")
        
        # Check header
        assert "Directory Tree Report" in content
        assert str(test_dir) in content
        assert "Scanned at" in content
        
        # Check summary statistics
        assert "Total Files: 3" in content
        assert "File Type Breakdown" in content
        assert ".txt" in content
        
        # Check that files are mentioned
        assert "file1.txt" in content
        assert "file2.txt" in content
        assert "file3.txt" in content


def test_write_tree_report_nested_structure():
    """Test tree report with nested directory structure."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create nested structure
        (test_dir / "root.txt").write_text("root")
        (test_dir / "level1").mkdir()
        (test_dir / "level1" / "level1.txt").write_text("level1")
        (test_dir / "level1" / "level2").mkdir()
        (test_dir / "level1" / "level2" / "level2.txt").write_text("level2")
        
        # Scan and generate report
        snapshot = scan_directory(str(test_dir))
        report_path = Path(tmpdir) / "tree_report.txt"
        write_tree_report(snapshot, str(report_path))
        
        # Verify report
        content = report_path.read_text(encoding="utf-8")
        assert "root.txt" in content
        assert "level1.txt" in content
        assert "level2.txt" in content
        assert "Total Files: 3" in content


def test_write_tree_report_extension_summary():
    """Test that extension summary is included in tree report."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files with different extensions
        (test_dir / "a.txt").write_text("text")
        (test_dir / "b.txt").write_text("text")
        (test_dir / "c.jpg").write_text("image")
        (test_dir / "d.py").write_text("code")
        
        # Scan and generate report
        snapshot = scan_directory(str(test_dir))
        report_path = Path(tmpdir) / "tree_report.txt"
        write_tree_report(snapshot, str(report_path))
        
        # Verify extension breakdown
        content = report_path.read_text(encoding="utf-8")
        assert ".txt" in content or "txt" in content
        assert ".jpg" in content or "jpg" in content
        assert ".py" in content or "py" in content


def test_write_tabular_report_basic():
    """Test basic tabular (CSV) report generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        # Scan and generate report
        snapshot = scan_directory(str(test_dir))
        report_path = Path(tmpdir) / "tabular_report.csv"
        write_tabular_report(snapshot, str(report_path))
        
        # Verify report file exists
        assert report_path.exists()
        
        # Read and verify CSV structure
        with open(report_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        # Check header
        assert len(rows) > 0
        header = rows[0]
        assert "Full Path" in header
        assert "Directory" in header
        assert "Name" in header
        assert "Extension" in header
        assert "Size (bytes)" in header
        assert "Created" in header
        assert "Modified" in header
        
        # Check data rows (should have 2 files)
        assert len(rows) == 3  # 1 header + 2 data rows
        
        # Verify file data
        file_names = {row[2] for row in rows[1:]}  # Name is column 2
        assert "file1.txt" in file_names
        assert "file2.txt" in file_names


def test_write_tabular_report_all_fields():
    """Test that all required fields are present in CSV report."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        test_file = test_dir / "test.txt"
        test_file.write_text("test content")
        
        # Scan and generate report
        snapshot = scan_directory(str(test_dir))
        report_path = Path(tmpdir) / "tabular_report.csv"
        write_tabular_report(snapshot, str(report_path))
        
        # Read CSV
        with open(report_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        # Verify data row has all fields
        assert len(rows) == 2  # header + 1 data row
        data_row = rows[1]
        assert len(data_row) == 7  # All 7 columns
        
        # Verify field values
        assert data_row[2] == "test.txt"  # Name
        assert data_row[3] == ".txt"  # Extension
        assert data_row[4].isdigit()  # Size is numeric
        assert len(data_row[5]) > 0  # Created timestamp
        assert len(data_row[6]) > 0  # Modified timestamp


def test_write_tabular_report_sorted():
    """Test that CSV report rows are sorted by full path."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files in non-alphabetical order
        (test_dir / "zebra.txt").write_text("z")
        (test_dir / "apple.txt").write_text("a")
        (test_dir / "banana.txt").write_text("b")
        
        # Scan and generate report
        snapshot = scan_directory(str(test_dir))
        report_path = Path(tmpdir) / "tabular_report.csv"
        write_tabular_report(snapshot, str(report_path))
        
        # Read CSV
        with open(report_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        # Verify sorting (skip header)
        data_rows = rows[1:]
        assert len(data_rows) == 3
        
        # Extract file names and verify they're sorted
        file_names = [row[2] for row in data_rows]
        assert file_names == sorted(file_names)


def test_write_reports_empty_directory():
    """Test report generation for empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Scan empty directory
        snapshot = scan_directory(str(test_dir))
        
        # Generate tree report
        tree_report = Path(tmpdir) / "tree_report.txt"
        write_tree_report(snapshot, str(tree_report))
        assert tree_report.exists()
        content = tree_report.read_text(encoding="utf-8")
        assert "Total Files: 0" in content
        
        # Generate tabular report
        tabular_report = Path(tmpdir) / "tabular_report.csv"
        write_tabular_report(snapshot, str(tabular_report))
        assert tabular_report.exists()
        
        # CSV should have only header
        with open(tabular_report, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            rows = list(reader)
        assert len(rows) == 1  # Only header row


def test_write_path_list_basic():
    """Test basic path list generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        (test_dir / "subdir").mkdir()
        (test_dir / "subdir" / "file3.txt").write_text("content3")
        
        # Scan and generate path list
        snapshot = scan_directory(str(test_dir))
        path_list_file = Path(tmpdir) / "path_list.txt"
        write_path_list(snapshot, str(path_list_file))
        
        # Verify file exists
        assert path_list_file.exists()
        
        # Read and verify content
        paths = path_list_file.read_text(encoding="utf-8").strip().split("\n")
        
        # Should have 3 paths
        assert len(paths) == 3
        
        # Verify all files are included
        path_set = set(paths)
        assert any("file1.txt" in p for p in path_set)
        assert any("file2.txt" in p for p in path_set)
        assert any("file3.txt" in p for p in path_set)
        
        # Verify paths are sorted
        assert paths == sorted(paths)


def test_write_path_list_empty():
    """Test path list generation for empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        snapshot = scan_directory(str(test_dir))
        path_list_file = Path(tmpdir) / "path_list.txt"
        write_path_list(snapshot, str(path_list_file))
        
        # File should exist but be empty or have no paths
        assert path_list_file.exists()
        content = path_list_file.read_text(encoding="utf-8")
        # Should be empty or just newlines
        assert len(content.strip()) == 0

