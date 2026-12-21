
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base


# Generate the current UTC date and time
def utc_now():
    return datetime.now(timezone.utc)


# TABLE 1: ASSETS
class Asset(Base):
    __tablename__ = "assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    asset_code: Mapped[str] = mapped_column(
        String(50), unique=True, index=True, nullable=False
    )

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    lab_name: Mapped[str] = mapped_column(String(100), nullable=False)
    location: Mapped[str] = mapped_column(String(150), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    reports: Mapped[list["MaintenanceReport"]] = relationship(
        back_populates="asset"
    )


# TABLE 2: MAINTENANCE REPORTS
class MaintenanceReport(Base):
    __tablename__ = "maintenance_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    asset_id: Mapped[int] = mapped_column(
        ForeignKey("assets.id"), nullable=False
    )

    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    priority: Mapped[str] = mapped_column(
        String(20), default="Medium", nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), default="Open", nullable=False
    )

    reported_by: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now,
        nullable=False
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    asset: Mapped["Asset"] = relationship(
        back_populates="reports"
    )

    history: Mapped[list["RepairHistory"]] = relationship(
        back_populates="report"
    )


# TABLE 3: REPAIR HISTORY
class RepairHistory(Base):
    __tablename__ = "repair_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    report_id: Mapped[int] = mapped_column(
        ForeignKey("maintenance_reports.id"), nullable=False
    )

    old_status: Mapped[str | None] = mapped_column(
        String(20), nullable=True
    )

    new_status: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    note: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    report: Mapped["MaintenanceReport"] = relationship(
        back_populates="history"
    )
