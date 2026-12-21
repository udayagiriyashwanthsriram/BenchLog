
from datetime import datetime, timezone
from threading import Lock

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Asset, MaintenanceReport, RepairHistory

from backend.schemas import (
    MaintenanceReportCreate,
    MaintenanceReportRead,
    MaintenanceReportStatusUpdate,
    RepairHistoryRead
)

from backend.services.duplicate_detection import find_duplicate_report


router = APIRouter(
    prefix="/reports",
    tags=["Maintenance Reports"]
)

_REPORT_LOCK = Lock()

ALLOWED_TRANSITIONS = {
    "Open": {"In Progress", "Resolved"},
    "In Progress": {"Open", "Resolved"},
    "Resolved": {"Open"}
}


def utc_now():
    return datetime.now(timezone.utc)


# CREATE MAINTENANCE REPORT
@router.post(
    "/",
    response_model=MaintenanceReportRead,
    status_code=status.HTTP_201_CREATED
)
def create_report(
    report_data: MaintenanceReportCreate,
    db: Session = Depends(get_db)
):
    try:
        with _REPORT_LOCK:

            asset = db.get(Asset, report_data.asset_id)

            if asset is None:
                raise HTTPException(
                    status_code=404,
                    detail="Asset not found."
                )

            duplicate = find_duplicate_report(
                db=db,
                asset_id=report_data.asset_id,
                title=report_data.title
            )

            if duplicate is not None:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Duplicate maintenance report detected. "
                        f"Existing report ID: {duplicate.id}. "
                        f"Current status: {duplicate.status}."
                    )
                )

            report = MaintenanceReport(
                **report_data.model_dump(),
                status="Open"
            )

            db.add(report)
            db.flush()

            history = RepairHistory(
                report_id=report.id,
                old_status=None,
                new_status="Open",
                note="Maintenance report created."
            )

            db.add(history)
            db.commit()
            db.refresh(report)

        return report

    except Exception:
        db.rollback()
        raise


# GET ALL REPORTS
@router.get(
    "/",
    response_model=list[MaintenanceReportRead]
)
def get_reports(db: Session = Depends(get_db)):

    statement = (
        select(MaintenanceReport)
        .order_by(MaintenanceReport.id.desc())
    )

    return db.scalars(statement).all()


# GET ONE REPORT
@router.get(
    "/{report_id}",
    response_model=MaintenanceReportRead
)
def get_report(
    report_id: int,
    db: Session = Depends(get_db)
):
    report = db.get(MaintenanceReport, report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance report not found."
        )

    return report


# UPDATE REPORT STATUS
@router.patch(
    "/{report_id}/status",
    response_model=MaintenanceReportRead
)
def update_report_status(
    report_id: int,
    update_data: MaintenanceReportStatusUpdate,
    db: Session = Depends(get_db)
):
    try:
        with _REPORT_LOCK:

            report = db.get(MaintenanceReport, report_id)

            if report is None:
                raise HTTPException(
                    status_code=404,
                    detail="Maintenance report not found."
                )

            old_status = report.status
            new_status = update_data.status

            if old_status == new_status:
                raise HTTPException(
                    status_code=409,
                    detail="Report already has this status."
                )

            allowed = ALLOWED_TRANSITIONS.get(
                old_status,
                set()
            )

            if new_status not in allowed:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        f"Cannot change status from "
                        f"{old_status} to {new_status}."
                    )
                )

            # Every status change must have an activity note.
            activity_note = (update_data.note or "").strip()

            if not activity_note:
                raise HTTPException(
                    status_code=422,
                    detail=(
                        "An activity note is required "
                        "when changing maintenance status."
                    )
                )

            current_time = utc_now()

            report.status = new_status
            report.updated_at = current_time

            if new_status == "Resolved":
                report.resolved_at = current_time
            else:
                report.resolved_at = None

            history = RepairHistory(
                report_id=report.id,
                old_status=old_status,
                new_status=new_status,
                note=activity_note
            )

            db.add(history)
            db.commit()
            db.refresh(report)

        return report

    except Exception:
        db.rollback()
        raise


# GET REPORT REPAIR HISTORY
@router.get(
    "/{report_id}/history",
    response_model=list[RepairHistoryRead]
)
def get_report_history(
    report_id: int,
    db: Session = Depends(get_db)
):
    report = db.get(MaintenanceReport, report_id)

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Maintenance report not found."
        )

    statement = (
        select(RepairHistory)
        .where(RepairHistory.report_id == report_id)
        .order_by(RepairHistory.id)
    )

    return db.scalars(statement).all()
