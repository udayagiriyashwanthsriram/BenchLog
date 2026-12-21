
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Asset, MaintenanceReport


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):

    # Count registered equipment
    total_assets = db.scalar(
        select(func.count()).select_from(Asset)
    ) or 0

    # Count all maintenance reports
    total_reports = db.scalar(
        select(func.count()).select_from(MaintenanceReport)
    ) or 0

    # Count open reports
    open_reports = db.scalar(
        select(func.count())
        .select_from(MaintenanceReport)
        .where(MaintenanceReport.status == "Open")
    ) or 0

    # Count reports currently being repaired
    in_progress_reports = db.scalar(
        select(func.count())
        .select_from(MaintenanceReport)
        .where(MaintenanceReport.status == "In Progress")
    ) or 0

    # Count resolved reports
    resolved_reports = db.scalar(
        select(func.count())
        .select_from(MaintenanceReport)
        .where(MaintenanceReport.status == "Resolved")
    ) or 0

    # Count high-priority reports that are not resolved
    high_priority_active = db.scalar(
        select(func.count())
        .select_from(MaintenanceReport)
        .where(
            MaintenanceReport.priority == "High",
            MaintenanceReport.status.in_(["Open", "In Progress"])
        )
    ) or 0

    return {
        "total_assets": total_assets,
        "total_reports": total_reports,
        "open_reports": open_reports,
        "in_progress_reports": in_progress_reports,
        "resolved_reports": resolved_reports,
        "active_reports": open_reports + in_progress_reports,
        "high_priority_active": high_priority_active
    }
