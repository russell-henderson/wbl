"""
Chart generation for WBL Studio using matplotlib.

This module provides functions to generate visualizations from
DirectorySnapshot objects.
"""

from pathlib import Path

import matplotlib.pyplot as plt

from wbl_core.models import DirectorySnapshot


def write_extension_chart(snapshot: DirectorySnapshot, output_path: str) -> None:
    """
    Generate and save a chart showing file extension distribution.

    Creates a bar chart showing the count of files by extension,
    saved as a PNG image.

    Args:
        snapshot: The DirectorySnapshot to chart
        output_path: Path where the chart image should be saved

    Raises:
        IOError: If the chart file cannot be written
        ImportError: If matplotlib is not available
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # Extract extension statistics
    extensions = []
    counts = []
    
    # Sort by count (descending) for better visualization
    sorted_extensions = sorted(
        snapshot.summary.by_extension.items(),
        key=lambda x: x[1].file_count,
        reverse=True,
    )
    
    for ext, stats in sorted_extensions:
        ext_display = ext if ext else "(no extension)"
        extensions.append(ext_display)
        counts.append(stats.file_count)
    
    if not extensions:
        # No files to chart
        return
    
    # Create bar chart
    plt.figure(figsize=(12, 6))
    plt.bar(extensions, counts)
    plt.xlabel("File Extension")
    plt.ylabel("File Count")
    plt.title(f"File Type Breakdown - {snapshot.root_path}")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    
    # Save chart
    try:
        plt.savefig(output_file, dpi=150, bbox_inches="tight")
        plt.close()
    except Exception as e:
        plt.close()
        raise IOError(f"Failed to write chart to {output_path}: {e}")

