"""
Tests for directory scanning functionality.
"""

import os
import tempfile
from datetime import datetime
from pathlib import Path

import pytest

from wbl_core.models import DirectorySnapshot, ExtensionStats, FileItem
from wbl_core.scan import scan_directory


def test_scan_directory_basic():
    """Test basic directory scanning with a simple directory structure."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test files
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files with different extensions
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        (test_dir / "file3.jpg").write_text("image content")
        (test_dir / "file4.py").write_text("# python code")
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        
        # Verify snapshot structure
        assert isinstance(snapshot, DirectorySnapshot)
        assert snapshot.root_path == str(test_dir.resolve())
        assert len(snapshot.files) == 4
        assert snapshot.summary.total_files == 4
        
        # Verify all files are captured
        file_names = {f.name for f in snapshot.files}
        assert file_names == {"file1.txt", "file2.txt", "file3.jpg", "file4.py"}
        
        # Verify FileItem structure
        for file_item in snapshot.files:
            assert isinstance(file_item, FileItem)
            assert file_item.full_path
            assert file_item.directory
            assert file_item.name
            assert file_item.extension in [".txt", ".jpg", ".py", ""]
            assert file_item.size_bytes >= 0
            assert isinstance(file_item.created_at, datetime)
            assert isinstance(file_item.modified_at, datetime)


def test_scan_directory_nested():
    """Test scanning nested directory structures."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create nested structure
        (test_dir / "file1.txt").write_text("root file")
        (test_dir / "subdir1").mkdir()
        (test_dir / "subdir1" / "file2.txt").write_text("nested file")
        (test_dir / "subdir1" / "subdir2").mkdir()
        (test_dir / "subdir1" / "subdir2" / "file3.txt").write_text("deep nested")
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        
        # Verify all files are found
        assert snapshot.summary.total_files == 3
        file_names = {f.name for f in snapshot.files}
        assert file_names == {"file1.txt", "file2.txt", "file3.txt"}


def test_scan_directory_extension_stats():
    """Test that extension statistics are calculated correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files with known extensions and sizes
        (test_dir / "a.txt").write_text("x" * 100)  # 100 bytes
        (test_dir / "b.txt").write_text("x" * 200)  # 200 bytes
        (test_dir / "c.jpg").write_text("x" * 300)  # 300 bytes
        (test_dir / "d.jpg").write_text("x" * 400)  # 400 bytes
        (test_dir / "e.jpg").write_text("x" * 500)  # 500 bytes
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        
        # Verify extension statistics
        assert snapshot.summary.total_files == 5
        assert snapshot.summary.total_size_bytes == 1500
        
        # Check .txt extension
        txt_stats = snapshot.summary.by_extension.get(".txt")
        assert txt_stats is not None
        assert isinstance(txt_stats, ExtensionStats)
        assert txt_stats.extension == ".txt"
        assert txt_stats.file_count == 2
        assert txt_stats.total_size_bytes == 300
        
        # Check .jpg extension
        jpg_stats = snapshot.summary.by_extension.get(".jpg")
        assert jpg_stats is not None
        assert isinstance(jpg_stats, ExtensionStats)
        assert jpg_stats.extension == ".jpg"
        assert jpg_stats.file_count == 3
        assert jpg_stats.total_size_bytes == 1200


def test_scan_directory_no_extension():
    """Test handling of files without extensions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create file without extension
        (test_dir / "README").write_text("no extension")
        (test_dir / "file.txt").write_text("with extension")
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        
        # Verify both files are captured
        assert snapshot.summary.total_files == 2
        
        # Check extension handling
        extensions = {f.extension for f in snapshot.files}
        assert "" in extensions or "." not in extensions
        assert ".txt" in extensions


def test_scan_directory_empty():
    """Test scanning an empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Scan empty directory
        snapshot = scan_directory(str(test_dir))
        
        # Verify empty snapshot
        assert snapshot.summary.total_files == 0
        assert snapshot.summary.total_size_bytes == 0
        assert len(snapshot.files) == 0
        assert len(snapshot.summary.by_extension) == 0


def test_scan_directory_nonexistent():
    """Test that scanning a nonexistent path raises FileNotFoundError."""
    with tempfile.TemporaryDirectory() as tmpdir:
        nonexistent = Path(tmpdir) / "nonexistent"
        
        with pytest.raises(FileNotFoundError):
            scan_directory(str(nonexistent))


def test_scan_directory_not_a_directory():
    """Test that scanning a file (not directory) raises ValueError."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "file.txt"
        test_file.write_text("content")
        
        with pytest.raises(ValueError, match="not a directory"):
            scan_directory(str(test_file))


def test_scan_directory_timestamps():
    """Test that file timestamps are captured correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        test_file = test_dir / "file.txt"
        test_file.write_text("content")
        
        # Get file stats for comparison
        stat = test_file.stat()
        expected_created = datetime.fromtimestamp(stat.st_ctime)
        expected_modified = datetime.fromtimestamp(stat.st_mtime)
        
        # Scan directory
        snapshot = scan_directory(str(test_dir))
        
        # Verify timestamps are captured
        assert len(snapshot.files) == 1
        file_item = snapshot.files[0]
        
        # Timestamps should be close (within 1 second for test timing)
        assert abs((file_item.created_at - expected_created).total_seconds()) < 1
        assert abs((file_item.modified_at - expected_modified).total_seconds()) < 1

