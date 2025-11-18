"""
Legacy script wrapper for WBL Studio.

This script is now a thin wrapper around wbl_core functionality.
The original logic has been migrated to wbl_core.scan, wbl_core.reports, and wbl_core.charts.

Usage:
    python tree.py <directory> [--report-dir <output_dir>]
"""

import argparse
import sys
from pathlib import Path

from wbl_core.charts import write_extension_chart
from wbl_core.reports import write_tabular_report, write_tree_report
from wbl_core.scan import scan_directory


def main():
    """Main entry point for tree.py legacy wrapper."""
    parser = argparse.ArgumentParser(
        description="Scan directory and generate reports (legacy wrapper)"
    )
    parser.add_argument("directory", help="Directory to scan")
    parser.add_argument(
        "--report-dir",
        default=".",
        help="Output directory for reports (default: current directory)",
    )
    
    args = parser.parse_args()
    
    try:
        # Scan directory
        snapshot = scan_directory(args.directory)
        
        # Generate reports
        report_dir = Path(args.report_dir)
        report_dir.mkdir(parents=True, exist_ok=True)
        
        tree_report = report_dir / "directory_report.txt"
        tabular_report = report_dir / "directory_report.csv"
        chart_file = report_dir / "file_type_breakdown.png"
        
        write_tree_report(snapshot, str(tree_report))
        write_tabular_report(snapshot, str(tabular_report))
        write_extension_chart(snapshot, str(chart_file))
        
        print(f"Scanned {snapshot.summary.total_files} files")
        print(f"Tree report: {tree_report}")
        print(f"Tabular report: {tabular_report}")
        print(f"Chart: {chart_file}")
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
