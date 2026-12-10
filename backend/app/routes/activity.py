
from fastapi import APIRouter, Depends
from ..database import database
from ..dependencies import get_current_user

router = APIRouter(
    prefix="/activity",
    tags=["Activity Logs"]
)


@router.get("/admin/all")
def get_all_activity_logs(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "flat_admin":
        from fastapi import HTTPException
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    logs = list(
        database.activity_logs.find().sort("created_at", -1).limit(100)
    )

    for log in logs:
        log["_id"] = str(log["_id"])

    return {
        "total_records": database.activity_logs.count_documents({}),
        "returned_records": len(logs),
        "activity_logs": logs
    }
