"""
Text and CSV report generation for WBL Studio.

This module provides functions to generate human-readable reports
from DirectorySnapshot objects.
"""

import csv
import os
from collections import defaultdict
from pathlib import Path

from wbl_core.models import DirectorySnapshot


def write_tree_report(snapshot: DirectorySnapshot, output_path: str) -> None:
    """
    Write a tree-style text report for a directory snapshot.

    Generates a human-readable tree view showing the directory structure
    and file organization.

    Args:
        snapshot: The DirectorySnapshot to report on
        output_path: Path where the report file should be written

    Raises:
        IOError: If the output file cannot be written
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    lines: list[str] = []
    
    # Header
    lines.append(f"Directory Tree Report: {snapshot.root_path}")
    lines.append(f"Scanned at: {snapshot.scanned_at.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 80)
    lines.append("")
    
    # Build directory tree structure
    root_path = Path(snapshot.root_path)
    dir_tree: dict[str, list[str]] = defaultdict(list)
    
    for file_item in snapshot.files:
        file_path = Path(file_item.full_path)
        try:
            relative_path = file_path.relative_to(root_path)
            dir_path = str(relative_path.parent) if relative_path.parent != Path(".") else ""
            dir_tree[dir_path].append(relative_path.name)
        except ValueError:
            # File is outside root path (shouldn't happen, but handle gracefully)
            continue
    
    # Sort directories for consistent output
    sorted_dirs = sorted(dir_tree.keys())
    
    # Generate tree structure
    for dir_path in sorted_dirs:
        if dir_path:
            # Show directory
            parts = dir_path.split(os.sep)
            indent = "  " * (len(parts) - 1)
            lines.append(f"{indent}{parts[-1]}/")
        
        # Show files in this directory
        files = sorted(dir_tree[dir_path])
        for filename in files:
            if dir_path:
                parts = dir_path.split(os.sep)
                indent = "  " * len(parts)
            else:
                indent = ""
            lines.append(f"{indent}{filename}")
    
    lines.append("")
    lines.append("=" * 80)
    lines.append("Summary Statistics")
    lines.append("=" * 80)
    lines.append(f"Total Files: {snapshot.summary.total_files}")
    lines.append(f"Total Size: {snapshot.summary.total_size_bytes:,} bytes")
    lines.append("")
    lines.append("File Type Breakdown:")
    
    # Sort extensions by count (descending)
    sorted_extensions = sorted(
        snapshot.summary.by_extension.items(),
        key=lambda x: x[1].file_count,
        reverse=True,
    )
    
    for ext, stats in sorted_extensions:
        ext_display = ext if ext else "(no extension)"
        lines.append(
            f"  {ext_display:20s} {stats.file_count:6d} files, {stats.total_size_bytes:15,} bytes"
        )
    
    # Write to file
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    except IOError as e:
        raise IOError(f"Failed to write tree report to {output_path}: {e}")


def write_tabular_report(snapshot: DirectorySnapshot, output_path: str) -> None:
    """
    Write a tabular (CSV) report for a directory snapshot.

    Generates a CSV file with one row per file, including all metadata.

    Args:
        snapshot: The DirectorySnapshot to report on
        output_path: Path where the CSV file should be written

    Raises:
        IOError: If the output file cannot be written
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                "Full Path",
                "Directory",
                "Name",
                "Extension",
                "Size (bytes)",
                "Created",
                "Modified",
            ])
            
            # Write file rows
            for file_item in sorted(snapshot.files, key=lambda x: x.full_path):
                writer.writerow([
                    file_item.full_path,
                    file_item.directory,
                    file_item.name,
                    file_item.extension,
                    file_item.size_bytes,
                    file_item.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    file_item.modified_at.strftime("%Y-%m-%d %H:%M:%S"),
                ])
    
    except IOError as e:
        raise IOError(f"Failed to write tabular report to {output_path}: {e}")


def write_path_list(snapshot: DirectorySnapshot, output_path: str) -> None:
    """
    Write a simple list of all file paths, one per line.

    This function replaces the functionality of export-directory-structure.ps1,
    generating a text file with one full path per line.

    Args:
        snapshot: The DirectorySnapshot to export
        output_path: Path where the path list file should be written

    Raises:
        IOError: If the output file cannot be written
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            # Write one path per line, sorted for consistency
            for file_item in sorted(snapshot.files, key=lambda x: x.full_path):
                f.write(f"{file_item.full_path}\n")
    except IOError as e:
        raise IOError(f"Failed to write path list to {output_path}: {e}")

