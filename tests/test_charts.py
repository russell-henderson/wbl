"""
Tests for chart generation functionality.
"""

import tempfile
from pathlib import Path

import pytest

from wbl_core.charts import write_extension_chart
from wbl_core.scan import scan_directory


def test_write_extension_chart_basic():
    """Test basic chart generation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files with different extensions
        (test_dir / "file1.txt").write_text("text1")
        (test_dir / "file2.txt").write_text("text2")
        (test_dir / "file3.jpg").write_text("image")
        (test_dir / "file4.py").write_text("code")
        
        # Scan and generate chart
        snapshot = scan_directory(str(test_dir))
        chart_path = Path(tmpdir) / "chart.png"
        write_extension_chart(snapshot, str(chart_path))
        
        # Verify chart file exists
        assert chart_path.exists()
        assert chart_path.suffix == ".png"
        
        # Verify file is not empty
        assert chart_path.stat().st_size > 0


def test_write_extension_chart_sorted():
    """Test that chart handles multiple extensions correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files with different extensions
        (test_dir / "a.txt").write_text("text")
        (test_dir / "b.txt").write_text("text")
        (test_dir / "c.txt").write_text("text")
        (test_dir / "d.jpg").write_text("image")
        (test_dir / "e.jpg").write_text("image")
        (test_dir / "f.py").write_text("code")
        
        # Scan and generate chart
        snapshot = scan_directory(str(test_dir))
        chart_path = Path(tmpdir) / "chart.png"
        write_extension_chart(snapshot, str(chart_path))
        
        # Verify chart was created
        assert chart_path.exists()
        assert chart_path.stat().st_size > 0


def test_write_extension_chart_empty_directory():
    """Test chart generation for empty directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Scan empty directory
        snapshot = scan_directory(str(test_dir))
        
        # Generate chart (should not raise error, but may not create file)
        chart_path = Path(tmpdir) / "chart.png"
        write_extension_chart(snapshot, str(chart_path))
        
        # Chart may or may not exist for empty directory (implementation dependent)
        # Just verify function doesn't raise exception


def test_write_extension_chart_no_extension():
    """Test chart generation with files that have no extension."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create files with and without extensions
        (test_dir / "README").write_text("no extension")
        (test_dir / "file.txt").write_text("with extension")
        
        # Scan and generate chart
        snapshot = scan_directory(str(test_dir))
        chart_path = Path(tmpdir) / "chart.png"
        write_extension_chart(snapshot, str(chart_path))
        
        # Verify chart was created
        assert chart_path.exists()
        assert chart_path.stat().st_size > 0

