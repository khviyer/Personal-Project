from fastapi import APIRouter

router = APIRouter(prefix="/api/v1", tags=["datasets"])


@router.get("/datasets")
async def list_datasets():
    """List all available datasets."""
    return {"datasets": []}


@router.post("/datasets")
async def create_dataset():
    """Upload or register a new dataset."""
    return {"status": "created", "id": "placeholder"}


@router.get("/datasets/{dataset_id}")
async def get_dataset(dataset_id: str):
    """Get details of a specific dataset."""
    return {"id": dataset_id, "status": "not_found"}