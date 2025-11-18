"""
Plan execution logic for WBL Studio.

This module provides functions to apply TransformPlan objects to the filesystem,
handling both dry-run mode and actual file operations.
"""

import shutil
from datetime import datetime
from pathlib import Path

from wbl_core.logging_utils import get_log_path, write_log_entry
from wbl_core.models import ErrorRecord, OperationResult, TransformPlan


def validate_plan(plan: TransformPlan) -> bool:
    """
    Validate that a plan is safe to execute.

    Checks for critical issues that would prevent execution:
    - Unresolved conflicts
    - Invalid paths
    - Missing source files

    Args:
        plan: The TransformPlan to validate

    Returns:
        True if plan is valid, False otherwise
    """
    # Check for unresolved conflicts
    if plan.conflicts:
        return False
    
    # Verify all source files exist
    for change in plan.changes:
        source_path = Path(change.original_path)
        if not source_path.exists():
            return False
        
        # Validate path formats
        try:
            proposed_path = Path(change.proposed_path)
            # Check if path is valid (doesn't raise exception)
            proposed_path.resolve()
        except (OSError, ValueError):
            return False
    
    return True


def apply_plan(plan: TransformPlan, dry_run: bool = True) -> OperationResult:
    """
    Apply a TransformPlan to the filesystem.

    Executes the proposed changes in the plan, either in dry-run mode
    (preview only) or actual mode (performs file operations).

    Args:
        plan: The TransformPlan to execute
        dry_run: If True, only preview changes without modifying filesystem

    Returns:
        OperationResult containing success/failure counts and error details

    Raises:
        ValueError: If the plan contains unresolved conflicts
    """
    # Validate plan
    if not validate_plan(plan):
        if plan.conflicts:
            raise ValueError(f"Plan contains {len(plan.conflicts)} unresolved conflicts")
        else:
            raise ValueError("Plan validation failed: missing files or invalid paths")
    
    started_at = datetime.now()
    success_count = 0
    failure_count = 0
    errors: list[ErrorRecord] = []
    
    # Create log file
    log_path = get_log_path("apply", "logs")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Write initial log entry
    write_log_entry(log_path, {
        "operation": "apply_plan",
        "plan_root_path": plan.root_path,
        "rule_name": plan.rule_name,
        "dry_run": dry_run,
        "started_at": started_at.isoformat(),
        "total_changes": len(plan.changes),
    })
    
    # Process each change
    for change in plan.changes:
        source_path = Path(change.original_path)
        target_path = Path(change.proposed_path)
        
        try:
            if dry_run:
                # Dry run: just log what would happen
                write_log_entry(log_path, {
                    "action": "would_rename",
                    "original_path": change.original_path,
                    "proposed_path": change.proposed_path,
                    "reason": change.reason,
                })
                success_count += 1
            else:
                # Actual execution: perform the operation
                if source_path == target_path:
                    # No change needed
                    success_count += 1
                    continue
                
                # Ensure target directory exists
                target_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Perform rename or move
                if source_path.parent == target_path.parent:
                    # Same directory: rename
                    source_path.rename(target_path)
                else:
                    # Different directory: move
                    shutil.move(str(source_path), str(target_path))
                
                write_log_entry(log_path, {
                    "action": "renamed",
                    "original_path": change.original_path,
                    "proposed_path": change.proposed_path,
                    "reason": change.reason,
                })
                success_count += 1
                
        except Exception as e:
            # Record error
            error_record = ErrorRecord(
                original_path=change.original_path,
                proposed_path=change.proposed_path,
                error_type=type(e).__name__,
                message=str(e),
            )
            errors.append(error_record)
            failure_count += 1
            
            write_log_entry(log_path, {
                "action": "error",
                "original_path": change.original_path,
                "proposed_path": change.proposed_path,
                "error_type": error_record.error_type,
                "error_message": error_record.message,
            })
    
    finished_at = datetime.now()
    
    # Write final log entry
    write_log_entry(log_path, {
        "operation": "apply_plan_complete",
        "finished_at": finished_at.isoformat(),
        "success_count": success_count,
        "failure_count": failure_count,
    })
    
    # Build operation result
    return OperationResult(
        plan_metadata={
            "root_path": plan.root_path,
            "rule_name": plan.rule_name,
            "total_changes": len(plan.changes),
        },
        started_at=started_at,
        finished_at=finished_at,
        success_count=success_count,
        failure_count=failure_count,
        errors=errors,
        log_path=str(log_path),
    )

