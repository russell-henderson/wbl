"""
Plan endpoint for WBL Studio backend.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException

from wbl_core.models import TransformRule
from wbl_core.planner import build_plan
from wbl_core.rules import CityNameRenameRule, PersonNameRenameRule, PatternRenameRule
from wbl_core.scan import scan_directory
from wbl_gui.backend.models import PlanRequest, PlanSummaryResponse

router = APIRouter(prefix="/plan", tags=["plan"])


def create_rule(rule_name: str, rule_options: dict) -> TransformRule:
    """
    Create a TransformRule instance from rule name and options.

    Args:
        rule_name: Name of the rule ("pattern", "city_names", "person_names")
        rule_options: Dictionary with rule-specific options

    Returns:
        TransformRule instance

    Raises:
        ValueError: If rule_name is unknown
    """
    if rule_name == "pattern":
        return PatternRenameRule(
            prefix=rule_options.get("prefix", "file"),
            start_counter=rule_options.get("start_counter", 1),
        )
    elif rule_name == "city_names":
        return CityNameRenameRule()
    elif rule_name == "person_names":
        return PersonNameRenameRule()
    else:
        raise ValueError(f"Unknown rule: {rule_name}")


@router.post("", response_model=PlanSummaryResponse)
def create_plan(request: PlanRequest):
    """
    Create a transformation plan for a directory.

    Request body: PlanRequest JSON

    Returns:
        PlanSummaryResponse with plan summary statistics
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
        # Scan directory
        snapshot = scan_directory(request.root_path)
        
        # Create rule
        rule = create_rule(request.rule_name, request.rule_options)
        
        # Build plan
        plan = build_plan(snapshot, rule)
        
        # Extract conflict types
        conflict_types = sorted(list(set(c.type for c in plan.conflicts)))
        
        return PlanSummaryResponse(
            root_path=plan.root_path,
            rule_name=plan.rule_name,
            total_candidates=len(snapshot.files),
            proposed_changes=len(plan.changes),
            conflict_count=len(plan.conflicts),
            conflict_types=conflict_types,
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error creating plan: {str(e)}",
        )

