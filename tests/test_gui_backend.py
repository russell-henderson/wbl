"""
Tests for GUI backend API endpoints.
"""

import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from wbl_gui.backend.main import app

client = TestClient(app)


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "WBL Studio backend is running" in data["message"]


def test_scan_endpoint_success():
    """Test scan endpoint with valid directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        # Create test files
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        (test_dir / "file3.jpg").write_text("content3")
        
        response = client.post(
            "/api/scan",
            json={"root_path": str(test_dir)},
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["root_path"] == str(test_dir.resolve())
        assert data["total_files"] == 3
        assert data["total_size_bytes"] > 0
        assert len(data["by_extension"]) == 2  # .txt and .jpg
        
        # Check extension summaries
        extensions = {ext["extension"] for ext in data["by_extension"]}
        assert ".txt" in extensions
        assert ".jpg" in extensions


def test_scan_endpoint_nonexistent_path():
    """Test scan endpoint with nonexistent path."""
    response = client.post(
        "/api/scan",
        json={"root_path": "/nonexistent/path"},
    )
    
    assert response.status_code == 400
    assert "does not exist" in response.json()["detail"]


def test_scan_endpoint_file_not_directory():
    """Test scan endpoint with file path (not directory)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = Path(tmpdir) / "file.txt"
        test_file.write_text("content")
        
        response = client.post(
            "/api/scan",
            json={"root_path": str(test_file)},
        )
        
        assert response.status_code == 400
        assert "not a directory" in response.json()["detail"]


def test_plan_endpoint_pattern_rule():
    """Test plan endpoint with pattern rule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        response = client.post(
            "/api/plan",
            json={
                "root_path": str(test_dir),
                "rule_name": "pattern",
                "rule_options": {"prefix": "renamed", "start_counter": 1},
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["root_path"] == str(test_dir.resolve())
        assert data["rule_name"] == "pattern_rename"  # Actual rule name
        assert data["total_candidates"] == 2
        assert data["proposed_changes"] == 2
        assert isinstance(data["conflict_count"], int)
        assert isinstance(data["conflict_types"], list)


def test_plan_endpoint_city_names_rule():
    """Test plan endpoint with city names rule."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        
        response = client.post(
            "/api/plan",
            json={
                "root_path": str(test_dir),
                "rule_name": "city_names",
                "rule_options": {},
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["rule_name"] == "city_name_rename"  # Actual rule name
        assert data["proposed_changes"] == 1


def test_plan_endpoint_invalid_rule():
    """Test plan endpoint with invalid rule name."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        response = client.post(
            "/api/plan",
            json={
                "root_path": str(test_dir),
                "rule_name": "invalid_rule",
                "rule_options": {},
            },
        )
        
        assert response.status_code == 400
        assert "Unknown rule" in response.json()["detail"]


def test_apply_endpoint_dry_run():
    """Test apply endpoint in dry-run mode."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        response = client.post(
            "/api/apply",
            json={
                "root_path": str(test_dir),
                "rule_name": "pattern",
                "rule_options": {"prefix": "renamed", "start_counter": 1},
                "dry_run": True,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["dry_run"] is True
        assert data["success_count"] == 2
        assert data["failure_count"] == 0
        
        # Verify files were NOT renamed (dry-run)
        assert (test_dir / "file1.txt").exists()
        assert (test_dir / "file2.txt").exists()


def test_apply_endpoint_actual():
    """Test apply endpoint in actual mode."""
    with tempfile.TemporaryDirectory() as tmpdir:
        test_dir = Path(tmpdir) / "test"
        test_dir.mkdir()
        
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")
        
        response = client.post(
            "/api/apply",
            json={
                "root_path": str(test_dir),
                "rule_name": "pattern",
                "rule_options": {"prefix": "renamed", "start_counter": 1},
                "dry_run": False,
            },
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["dry_run"] is False
        assert data["success_count"] == 2
        
        # Verify files WERE renamed
        assert not (test_dir / "file1.txt").exists()
        assert not (test_dir / "file2.txt").exists()
        assert (test_dir / "renamed_1.txt").exists()
        assert (test_dir / "renamed_2.txt").exists()

