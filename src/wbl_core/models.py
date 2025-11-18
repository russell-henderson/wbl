"""
Domain model types for WBL Studio.

This module defines the core data structures used throughout wbl_core:
- FileItem: Represents a single file in the filesystem
- DirectorySnapshot: Result of scanning a directory tree
- SnapshotSummary: Summary statistics for a snapshot
- ExtensionStats: Statistics for a file extension
- TransformRule: Base class for transformation rules
- ProposedChange: A single proposed file transformation
- TransformPlan: A complete plan of proposed changes
- OperationResult: Outcome of applying a plan
- ErrorRecord: Details about a failed operation
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class FileItem:
    """
    Represents a single file in the filesystem.

    Fields:
        full_path: Complete path to the file
        directory: Parent directory path
        name: File name without directory
        extension: Normalized extension (e.g., '.jpg')
        size_bytes: File size in bytes
        created_at: File creation timestamp
        modified_at: File modification timestamp
    """

    full_path: str
    directory: str
    name: str
    extension: str
    size_bytes: int
    created_at: datetime
    modified_at: datetime


@dataclass
class ExtensionStats:
    """
    Statistics for a file extension.

    Fields:
        extension: The file extension (e.g., '.jpg')
        file_count: Number of files with this extension
        total_size_bytes: Total size of all files with this extension
    """

    extension: str
    file_count: int
    total_size_bytes: int


@dataclass
class SnapshotSummary:
    """
    Summary statistics for a directory snapshot.

    Fields:
        total_files: Total number of files scanned
        total_size_bytes: Total size of all files
        by_extension: Dictionary mapping extensions to ExtensionStats
    """

    total_files: int
    total_size_bytes: int
    by_extension: dict[str, ExtensionStats]


@dataclass
class DirectorySnapshot:
    """
    Represents the result of scanning a directory tree.

    Fields:
        root_path: The root directory that was scanned
        files: List of all FileItem objects found
        scanned_at: Timestamp when the scan was performed
        summary: Summary statistics for the snapshot
    """

    root_path: str
    files: list[FileItem]
    scanned_at: datetime
    summary: SnapshotSummary


@dataclass
class ProposedChange:
    """
    Represents a single proposed transformation for one file.

    Fields:
        original_path: Original file path
        proposed_path: Proposed new file path
        reason: Rule name or short explanation for the change
    """

    original_path: str
    proposed_path: str
    reason: str


@dataclass
class Conflict:
    """
    Represents a conflict detected in a transform plan.

    Fields:
        type: Type of conflict (e.g., 'duplicate_name', 'missing_directory')
        details: Dictionary with additional conflict details
    """

    type: str
    details: dict


@dataclass
class TransformPlan:
    """
    Represents a full plan created from applying a rule set to a snapshot.

    Fields:
        root_path: Root directory for the plan
        generated_at: Timestamp when the plan was generated
        rule_name: Name of the rule used to generate the plan
        changes: List of proposed changes
        conflicts: List of conflicts detected in the plan
    """

    root_path: str
    generated_at: datetime
    rule_name: str
    changes: list[ProposedChange]
    conflicts: list[Conflict]


@dataclass
class ErrorRecord:
    """
    Minimal details about a failed operation.

    Fields:
        original_path: Original file path that failed
        proposed_path: Proposed path that failed
        error_type: Type of error that occurred
        message: Human-readable error message
    """

    original_path: str
    proposed_path: str
    error_type: str
    message: str


@dataclass
class OperationResult:
    """
    Represents the outcome of applying a plan to the filesystem.

    Fields:
        plan_metadata: Dictionary with plan metadata (root path, rule name, counts)
        started_at: Timestamp when the operation started
        finished_at: Timestamp when the operation finished
        success_count: Number of successful operations
        failure_count: Number of failed operations
        errors: List of error records for failed operations
        log_path: Path to the detailed log file
    """

    plan_metadata: dict
    started_at: datetime
    finished_at: datetime
    success_count: int
    failure_count: int
    errors: list[ErrorRecord]
    log_path: str


class TransformRule(ABC):
    """
    Abstract base class for transformation rules.

    Rules describe the logic for proposing changes to FileItem objects.
    They do not touch the filesystem directly - they only propose changes.

    Subclasses must implement:
        - name: str - Name of the rule
        - description: str - Description of what the rule does
        - apply(item: FileItem) -> ProposedChange | None - Apply the rule to a file item
    """

    name: str
    description: str

    @abstractmethod
    def apply(self, item: FileItem) -> Optional[ProposedChange]:
        """
        Apply this rule to a FileItem and return a ProposedChange if applicable.

        Args:
            item: The FileItem to evaluate

        Returns:
            ProposedChange if the rule applies, None otherwise
        """
        pass

