"""
Apply endpoint for WBL Studio backend.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException

from wbl_core.executor import apply_plan
from wbl_core.planner import build_plan
from wbl_core.scan import scan_directory
from wbl_gui.backend.api.plan import create_rule
from wbl_gui.backend.models import ApplyRequest, ApplyResponse

router = APIRouter(prefix="/apply", tags=["apply"])


@router.post("", response_model=ApplyResponse)
def apply_transformation(request: ApplyRequest):
    """
    Apply a transformation plan to the filesystem.

    Request body: ApplyRequest JSON

    Returns:
        ApplyResponse with execution results
    """
    # Validate root_path
    path_obj = Path(request.root_path)
    if not path_obj.exists():
        raise HTTPException(
            status_code=400,
            detail=f"Path does not exist: {request.root_path}",
        )
    
    if not path_obj.is_dir():
        raise HTTPException(
            status_code=400,
            detail=f"Path is not a directory: {request.root_path}",
        )
    
    try:
        # Regenerate plan on the fly
        snapshot = scan_directory(request.root_path)
        rule = create_rule(request.rule_name, request.rule_options)
        plan = build_plan(snapshot, rule)
        
        # Apply plan
        result = apply_plan(plan, dry_run=request.dry_run)
        
        # Collect error messages (first 10)
        error_messages = [
            f"{err.original_path}: {err.message}"
            for err in result.errors[:10]
        ]
        
        return ApplyResponse(
            root_path=result.plan_metadata["root_path"],
            rule_name=result.plan_metadata["rule_name"],
            dry_run=request.dry_run,
            success_count=result.success_count,
            failure_count=result.failure_count,
            error_messages=error_messages,
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error applying plan: {str(e)}",
        )

