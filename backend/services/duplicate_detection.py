
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import MaintenanceReport


ACTIVE_STATUSES = ("Open", "In Progress")


def normalize_title(title: str) -> str:
    """
    Normalize a maintenance title.

    Converts text to lowercase and removes
    unnecessary spaces.
    """
    return " ".join(title.casefold().split())


def find_duplicate_report(
    db: Session,
    asset_id: int,
    title: str
) -> MaintenanceReport | None:
    """
    Find an existing active report for the same asset
    with an equivalent normalized title.
    """

    statement = (
        select(MaintenanceReport)
        .where(
            MaintenanceReport.asset_id == asset_id,
            MaintenanceReport.status.in_(ACTIVE_STATUSES)
        )
        .order_by(MaintenanceReport.id)
    )

    existing_reports = db.scalars(statement).all()

    requested_title = normalize_title(title)

    for report in existing_reports:
        existing_title = normalize_title(report.title)

        if existing_title == requested_title:
            return report

    return None
