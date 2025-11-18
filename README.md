# WBL Studio

**Version:** 0.1.0  
**Status:** Alpha Development

WBL Studio is a local workspace organizer for Windows that scans folders, analyzes file structures, and safely applies bulk organization rules. It provides a clear view of what's on your drives and a controlled way to rename, move, and report on files at scale.

## Overview

WBL Studio is built around a composable core library (`wbl_core`) that provides:
- **Directory scanning** - Recursively scan directories and build structured snapshots
- **Report generation** - Generate tree-style reports, CSV exports, and path lists
- **Visualization** - Create charts showing file type distribution
- **Rule-based transformations** - Apply rename and organization rules with preview and safety

The system is designed to be extensible, with a stable domain model that allows new rules, workflows, and interfaces to be added without rewriting the foundation.

## Features

### Current Features (v0.1.0)

✅ **Directory Scanning**
- Recursively scan directory trees
- Collect file metadata (path, name, extension, size, timestamps)
- Build extension statistics and summaries

✅ **Report Generation**
- Tree-style text reports with directory structure
- CSV reports with full file metadata
- Simple path list exports

✅ **Visualization**
- Bar charts showing file count by extension
- PNG output with proper formatting

✅ **Rename Rules**
- City name renaming (from predefined list)
- Person name renaming (from predefined list)
- Sequential assignment with extension preservation

✅ **Legacy Script Migration**
- `tree.py` wrapper for backward compatibility
- PowerShell scripts marked as legacy utilities

### Planned Features

- CLI interface (`wbl scan`, `wbl plan`, `wbl apply`)
- Local web GUI (FastAPI backend + React/Vue frontend)
- Additional rename rules (pattern-based, extension-based folder organization)
- Plan preview and conflict detection
- Safe execution with dry-run mode and logging

## Installation

### Requirements

- Python 3.8 or higher
- Windows (primary target platform)

### Install from Source

```bash
# Clone or download the repository
cd wbl

# Install in editable mode
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

### Dependencies

- `matplotlib>=3.5.0` - For chart generation

### Development Dependencies

- `pytest>=7.0.0` - Testing framework
- `pytest-cov>=4.0.0` - Test coverage
- `black>=22.0.0` - Code formatting
- `ruff>=0.1.0` - Linting

## Quick Start

### Using the Python API

```python
from wbl_core.scan import scan_directory
from wbl_core.reports import write_tree_report, write_tabular_report, write_path_list
from wbl_core.charts import write_extension_chart
from wbl_core.rules import CityNameRenameRule

# Scan a directory
snapshot = scan_directory("C:/Users/YourName/Documents")

# Generate reports
write_tree_report(snapshot, "tree_report.txt")
write_tabular_report(snapshot, "file_report.csv")
write_path_list(snapshot, "path_list.txt")

# Generate chart
write_extension_chart(snapshot, "file_types.png")

# Use rename rules
rule = CityNameRenameRule()
for file_item in snapshot.files:
    change = rule.apply(file_item)
    if change:
        print(f"{change.original_path} -> {change.proposed_path}")
```

### Using the Legacy tree.py Script

```bash
# Scan directory and generate all reports
python tree.py "C:/Users/YourName/Documents" --report-dir ./reports
```

This generates:
- `directory_report.txt` - Tree-style report
- `directory_report.csv` - CSV report
- `file_type_breakdown.png` - Extension chart

## Architecture

WBL Studio follows a layered architecture:

```
┌─────────────────────────────────────┐
│  CLI / GUI (planned)                │  ← User interfaces
├─────────────────────────────────────┤
│  wbl_core                            │  ← Core library
│  ├── models.py      (domain model)   │
│  ├── scan.py        (directory scan) │
│  ├── reports.py     (report gen)    │
│  ├── charts.py      (visualization) │
│  ├── rules.py       (rename rules)  │
│  ├── planner.py     (plan building) │
│  └── executor.py    (plan execution)│
└─────────────────────────────────────┘
```

### Core Components

- **`wbl_core.models`** - Domain model types (`FileItem`, `DirectorySnapshot`, `TransformRule`, etc.)
- **`wbl_core.scan`** - Directory scanning logic
- **`wbl_core.reports`** - Text and CSV report generation
- **`wbl_core.charts`** - Matplotlib-based visualization
- **`wbl_core.rules`** - Transform rule implementations
- **`wbl_core.planner`** - Build transformation plans (planned)
- **`wbl_core.executor`** - Execute plans safely (planned)

## Project Structure

```
wbl/
├── src/
│   └── wbl_core/          # Core library
│       ├── models.py       # Domain model
│       ├── scan.py         # Directory scanning
│       ├── reports.py      # Report generation
│       ├── charts.py       # Chart generation
│       ├── rules.py        # Rename rules
│       ├── planner.py      # Plan building (scaffolding)
│       ├── executor.py     # Plan execution (scaffolding)
│       ├── config.py       # Configuration (scaffolding)
│       └── logging_utils.py # Logging (scaffolding)
├── cli/                    # CLI entry point (planned)
├── tests/                  # Test suite
│   ├── test_scan.py
│   ├── test_reports.py
│   ├── test_charts.py
│   └── test_rules.py
├── data/                   # Data files
│   ├── city_names.txt
│   └── person_names.txt
├── docs/                   # Documentation
├── ARCHITECTURE.md         # Architecture documentation
├── PRD.md                  # Product requirements
├── TODO.md                 # Implementation roadmap
├── TASK_LIST.md            # Task checklist
├── pyproject.toml          # Project configuration
└── wbl_config.json         # Default configuration
```

## Usage Examples

### Scanning and Reporting

```python
from wbl_core.scan import scan_directory
from wbl_core.reports import write_tree_report, write_tabular_report

# Scan a directory
snapshot = scan_directory("F:/Backup")

# Check summary statistics
print(f"Total files: {snapshot.summary.total_files}")
print(f"Total size: {snapshot.summary.total_size_bytes:,} bytes")

# View extension breakdown
for ext, stats in snapshot.summary.by_extension.items():
    print(f"{ext}: {stats.file_count} files")

# Generate reports
write_tree_report(snapshot, "backup_tree.txt")
write_tabular_report(snapshot, "backup_files.csv")
```

### Using Rename Rules

```python
from wbl_core.scan import scan_directory
from wbl_core.rules import CityNameRenameRule, PersonNameRenameRule

# Scan directory
snapshot = scan_directory("C:/Photos")

# Create rename rule
rule = CityNameRenameRule(shuffle=True)

# Apply rule to files
for file_item in snapshot.files:
    change = rule.apply(file_item)
    if change:
        print(f"Would rename: {change.original_path}")
        print(f"          to: {change.proposed_path}")
```

### Custom Data Files

```python
from wbl_core.rules import CityNameRenameRule

# Use custom city names file
rule = CityNameRenameRule(
    data_file="my_cities.txt",
    shuffle=False
)
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=wbl_core --cov-report=html

# Run specific test file
pytest tests/test_scan.py -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Lint code
ruff check src/ tests/
```

### Project Status

- ✅ Core domain model implemented
- ✅ Directory scanning implemented
- ✅ Report generation implemented
- ✅ Chart generation implemented
- ✅ Rename rules implemented
- ⏳ CLI interface (planned)
- ⏳ Plan building and execution (planned)
- ⏳ Local web GUI (planned)

See `TODO.md` for the complete implementation roadmap.

## Configuration

Default configuration is stored in `wbl_config.json`:

```json
{
  "default_root_path": "",
  "report_output_directory": "reports",
  "data_files": {
    "city_names": "data/city_names.txt",
    "person_names": "data/person_names.txt"
  },
  "logs_directory": "logs",
  "default_rule": "",
  "dry_run_default": true
}
```

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[PRD.md](PRD.md)** - Product requirements and specifications
- **[TODO.md](TODO.md)** - Implementation roadmap and task list
- **[TASK_LIST.md](TASK_LIST.md)** - First-run analysis checklist

## Legacy Scripts

The following PowerShell scripts are maintained for reference but marked as legacy:

- `mass.ps1` - City name renaming (migrated to `CityNameRenameRule`)
- `RenameFiles.ps1` - Person name renaming (migrated to `PersonNameRenameRule`)
- `export-directory-structure.ps1` - Path list export (migrated to `write_path_list`)

Use the `wbl_core` Python library for new implementations.

## License

MIT License

## Contributing

This project is in active development. See `TODO.md` for areas where contributions would be helpful.

For development guidelines, see `CONTRIBUTING.md` (planned).

## Roadmap

### Near-term (v0.2.0)
- CLI interface implementation
- Plan building and conflict detection
- Plan execution with dry-run mode

### Future (v0.3.0+)
- Local web GUI
- Additional rename rules
- Advanced analysis features
- Plugin system for custom rules

---

**Note:** WBL Studio is currently in alpha development. The API may change between versions. Use with caution on important data.

