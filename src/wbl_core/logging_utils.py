"""
Structured logging helpers for WBL Studio.

This module provides utilities for creating structured, machine-readable
operation logs in a logs/ directory.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any


def create_operation_log(operation_name: str, logs_directory: str = "logs") -> Path:
    """
    Create a new operation log file.

    Creates a timestamped log file in the logs directory for tracking
    an operation (scan, plan, apply, etc.).

    Args:
        operation_name: Name of the operation (e.g., 'scan', 'apply')
        logs_directory: Directory where logs should be stored

    Returns:
        Path to the created log file
    """
    log_path = get_log_path(operation_name, logs_directory)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create log file with initial metadata
    initial_entry = {
        "operation": operation_name,
        "created_at": datetime.now().isoformat(),
    }
    write_log_entry(log_path, initial_entry)
    
    return log_path


def write_log_entry(log_path: Path, entry: dict[str, Any]) -> None:
    """
    Write a structured log entry to a log file.

    Appends a JSON-formatted log entry to the specified log file.

    Args:
        log_path: Path to the log file
        entry: Dictionary containing log entry data

    Raises:
        IOError: If the log file cannot be written
    """
    # Add timestamp to entry
    entry_with_timestamp = {
        "timestamp": datetime.now().isoformat(),
        **entry,
    }
    
    try:
        # Append JSON entry as a single line
        with open(log_path, "a", encoding="utf-8") as f:
            import json
            f.write(json.dumps(entry_with_timestamp) + "\n")
    except IOError as e:
        raise IOError(f"Failed to write log entry to {log_path}: {e}")


def get_log_path(operation_name: str, logs_directory: str = "logs") -> Path:
    """
    Generate a log file path for an operation.

    Args:
        operation_name: Name of the operation
        logs_directory: Directory where logs are stored

    Returns:
        Path object for the log file
    """
    logs_dir = Path(logs_directory)
    logs_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return logs_dir / f"{operation_name}_{timestamp}.log"

