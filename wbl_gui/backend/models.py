"""
Pydantic models for API requests and responses.

These models provide trimmed views of wbl_core domain objects
for the HTTP API.
"""

from typing import Any

from pydantic import BaseModel


class FileTypeSummary(BaseModel):
    """Summary statistics for a file extension."""

    extension: str
    file_count: int
    total_size_bytes: int


class ScanRequest(BaseModel):
    """Request model for scan endpoint."""

    root_path: str


class ScanSummaryResponse(BaseModel):
    """Response model for scan endpoint."""

    root_path: str
    total_files: int
    total_size_bytes: int
    by_extension: list[FileTypeSummary]


class PlanRequest(BaseModel):
    """Request model for plan endpoint."""

    root_path: str
    rule_name: str  # e.g., "pattern", "city_names", "person_names"
    rule_options: dict[str, Any] = {}  # e.g., {"prefix": "file", "start_counter": 1}


class PlanSummaryResponse(BaseModel):
    """Response model for plan endpoint."""

    root_path: str
    rule_name: str
    total_candidates: int  # Number of files considered
    proposed_changes: int  # Number of ProposedChange instances
    conflict_count: int
    conflict_types: list[str]  # Unique conflict type names


class ApplyRequest(BaseModel):
    """Request model for apply endpoint."""

    root_path: str
    rule_name: str
    rule_options: dict[str, Any] = {}
    dry_run: bool = True


class ApplyResponse(BaseModel):
    """Response model for apply endpoint."""

    root_path: str
    rule_name: str
    dry_run: bool
    success_count: int
    failure_count: int
    error_messages: list[str]  # First N error messages from ErrorRecord entries

