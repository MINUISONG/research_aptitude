from fastapi import APIRouter

router = APIRouter()

@router.get("/stats")
async def get_stats():
    # Phase 2에서 DB 연동
    return {"total": 0, "by_character": {}}
