"""
Directory scanning logic for WBL Studio.

This module provides functions to scan directories and build DirectorySnapshot objects.
"""

import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from wbl_core.models import DirectorySnapshot, ExtensionStats, FileItem, SnapshotSummary


def scan_directory(path: str) -> DirectorySnapshot:
    """
    Scan a directory tree and return a DirectorySnapshot.

    Recursively walks the directory tree starting at the given path,
    collecting file metadata and building summary statistics.

    Args:
        path: Root directory path to scan

    Returns:
        DirectorySnapshot containing all files and summary statistics

    Raises:
        FileNotFoundError: If the path does not exist
        PermissionError: If access to the path is denied
    """
    root_path = Path(path).resolve()
    
    if not root_path.exists():
        raise FileNotFoundError(f"Path does not exist: {path}")
    
    if not root_path.is_dir():
        raise ValueError(f"Path is not a directory: {path}")
    
    files: list[FileItem] = []
    extension_stats: dict[str, list[int]] = defaultdict(list)  # extension -> [sizes]
    scanned_at = datetime.now()
    
    try:
        for root, dirs, filenames in os.walk(root_path):
            for filename in filenames:
                file_path = Path(root) / filename
                
                try:
                    stat = file_path.stat()
                    
                    # Normalize extension (ensure it starts with .)
                    ext = file_path.suffix.lower()
                    if ext == "":
                        ext = ""  # No extension
                    elif not ext.startswith("."):
                        ext = f".{ext}"
                    
                    # Create FileItem
                    file_item = FileItem(
                        full_path=str(file_path),
                        directory=str(file_path.parent),
                        name=filename,
                        extension=ext,
                        size_bytes=stat.st_size,
                        created_at=datetime.fromtimestamp(stat.st_ctime),
                        modified_at=datetime.fromtimestamp(stat.st_mtime),
                    )
                    
                    files.append(file_item)
                    extension_stats[ext].append(stat.st_size)
                    
                except (OSError, PermissionError):
                    # Skip files we can't access
                    continue
    
    except PermissionError:
        raise PermissionError(f"Permission denied accessing path: {path}")
    
    # Build extension statistics
    by_extension: dict[str, ExtensionStats] = {}
    for ext, sizes in extension_stats.items():
        by_extension[ext] = ExtensionStats(
            extension=ext,
            file_count=len(sizes),
            total_size_bytes=sum(sizes),
        )
    
    # Build summary
    total_files = len(files)
    total_size_bytes = sum(item.size_bytes for item in files)
    
    summary = SnapshotSummary(
        total_files=total_files,
        total_size_bytes=total_size_bytes,
        by_extension=by_extension,
    )
    
    # Create and return snapshot
    return DirectorySnapshot(
        root_path=str(root_path),
        files=files,
        scanned_at=scanned_at,
        summary=summary,
    )

