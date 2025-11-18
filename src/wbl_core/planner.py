"""
Transform plan building logic for WBL Studio.

This module provides functions to build TransformPlan objects from
DirectorySnapshot and TransformRule instances.
"""

import os
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from wbl_core.models import Conflict, DirectorySnapshot, ProposedChange, TransformPlan, TransformRule


def build_plan(snapshot: DirectorySnapshot, rule: TransformRule) -> TransformPlan:
    """
    Build a TransformPlan by applying a rule to a directory snapshot.

    Applies the given rule to each file in the snapshot, collects proposed
    changes, and detects conflicts such as duplicate names or missing directories.

    Args:
        snapshot: The DirectorySnapshot to plan transformations for
        rule: The TransformRule to apply

    Returns:
        TransformPlan containing all proposed changes and detected conflicts
    """
    changes: list[ProposedChange] = []
    
    # Apply rule to each file in the snapshot
    for file_item in snapshot.files:
        proposed_change = rule.apply(file_item)
        if proposed_change is not None:
            changes.append(proposed_change)
    
    # Detect conflicts
    conflicts = detect_conflicts(changes)
    
    # Build and return the plan
    return TransformPlan(
        root_path=snapshot.root_path,
        generated_at=datetime.now(),
        rule_name=rule.name,
        changes=changes,
        conflicts=conflicts,
    )


def detect_conflicts(changes: list[ProposedChange]) -> list[Conflict]:
    """
    Detect conflicts in a list of proposed changes.

    Checks for issues such as:
    - Duplicate proposed paths
    - Missing target directories
    - Invalid path characters

    Args:
        changes: List of ProposedChange objects

    Returns:
        List of Conflict objects representing detected issues
    """
    conflicts: list[Conflict] = []
    
    # Check for duplicate proposed paths
    proposed_path_counts: dict[str, list[str]] = defaultdict(list)
    for change in changes:
        proposed_path_counts[change.proposed_path].append(change.original_path)
    
    for proposed_path, original_paths in proposed_path_counts.items():
        if len(original_paths) > 1:
            conflicts.append(Conflict(
                type="duplicate_name",
                details={
                    "proposed_path": proposed_path,
                    "original_paths": original_paths,
                    "count": len(original_paths),
                },
            ))
    
    # Check for invalid path characters and missing directories
    invalid_chars = set('<>"|?*')
    for change in changes:
        proposed_path_obj = Path(change.proposed_path)
        
        # Check for invalid characters in filename
        filename = proposed_path_obj.name
        if any(char in filename for char in invalid_chars):
            conflicts.append(Conflict(
                type="invalid_path_characters",
                details={
                    "proposed_path": change.proposed_path,
                    "original_path": change.original_path,
                    "invalid_chars": [c for c in filename if c in invalid_chars],
                },
            ))
        
        # Check if target directory exists (for moves, not renames in same dir)
        target_dir = proposed_path_obj.parent
        original_dir = Path(change.original_path).parent
        
        if target_dir != original_dir and not target_dir.exists():
            # Check if it's a move operation (different directory)
            # This is a potential issue - directory doesn't exist
            conflicts.append(Conflict(
                type="missing_directory",
                details={
                    "proposed_path": change.proposed_path,
                    "original_path": change.original_path,
                    "target_directory": str(target_dir),
                },
            ))
    
    return conflicts

