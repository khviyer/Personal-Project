from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["evaluation"])


@router.get("/evaluations")
async def list_evaluations():
    """List all evaluations."""
    return {"evaluations": []}


@router.post("/evaluations")
async def create_evaluation():
    """Create a new evaluation run."""
    return {"status": "created", "id": "placeholder"}