"""
Scan endpoint for WBL Studio backend.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException

from wbl_core.scan import scan_directory
from wbl_gui.backend.models import FileTypeSummary, ScanRequest, ScanSummaryResponse

router = APIRouter(prefix="/scan", tags=["scan"])


@router.post("", response_model=ScanSummaryResponse)
def scan_directory_endpoint(request: ScanRequest):
    """
    Scan a directory and return summary statistics.

    Request body:
        {
            "root_path": "C:\\path\\to\\folder"
        }

    Returns:
        ScanSummaryResponse with file counts and extension statistics
    """
    root_path = request.root_path
    
    # Validate path exists and is a directory
    path_obj = Path(root_path)
    if not path_obj.exists():
        raise HTTPException(
            status_code=400,
            detail=f"Path does not exist: {root_path}",
        )
    
    if not path_obj.is_dir():
        raise HTTPException(
            status_code=400,
            detail=f"Path is not a directory: {root_path}",
        )
    
    try:
        # Scan directory
        snapshot = scan_directory(root_path)
        
        # Transform to response model
        by_extension = [
            FileTypeSummary(
                extension=ext,
                file_count=stats.file_count,
                total_size_bytes=stats.total_size_bytes,
            )
            for ext, stats in snapshot.summary.by_extension.items()
        ]
        
        return ScanSummaryResponse(
            root_path=snapshot.root_path,
            total_files=snapshot.summary.total_files,
            total_size_bytes=snapshot.summary.total_size_bytes,
            by_extension=by_extension,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error scanning directory: {str(e)}",
        )

