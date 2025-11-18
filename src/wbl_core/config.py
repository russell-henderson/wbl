"""
Configuration loading and defaults for WBL Studio.

This module provides functions to load and manage configuration from
wbl_config.json and provide default values.
"""

import json
from pathlib import Path
from typing import Any, Optional


def load_config(config_path: Optional[str] = None) -> dict[str, Any]:
    """
    Load configuration from wbl_config.json.

    If no config_path is provided, looks for wbl_config.json in the
    current directory or project root.

    Args:
        config_path: Optional path to config file. If None, searches for wbl_config.json

    Returns:
        Dictionary containing configuration values

    Raises:
        FileNotFoundError: If config file cannot be found
        json.JSONDecodeError: If config file is not valid JSON
    """
    # TODO: Implement config loading logic
    # - Locate wbl_config.json (check current dir, project root, etc.)
    # - Load and parse JSON
    # - Merge with defaults
    # - Return config dictionary
    raise NotImplementedError("load_config() not yet implemented")


def get_default_config() -> dict[str, Any]:
    """
    Get default configuration values.

    Returns:
        Dictionary with default configuration values
    """
    return {
        "default_root_path": "",
        "report_output_directory": "reports",
        "data_files": {
            "city_names": "data/city_names.txt",
            "person_names": "data/person_names.txt",
        },
        "logs_directory": "logs",
        "default_rule": "",
        "dry_run_default": True,
    }

