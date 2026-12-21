
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ASSET SCHEMAS

class AssetCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    asset_code: str = Field(min_length=2, max_length=50)
    name: str = Field(min_length=2, max_length=100)
    category: str = Field(min_length=2, max_length=50)
    lab_name: str = Field(min_length=2, max_length=100)
    location: str = Field(min_length=2, max_length=150)


class AssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_code: str
    name: str
    category: str
    lab_name: str
    location: str
    created_at: datetime


# MAINTENANCE REPORT SCHEMAS

class MaintenanceReportCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    asset_id: int = Field(gt=0)
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=5)
    priority: Literal["Low", "Medium", "High"] = "Medium"
    reported_by: str = Field(min_length=2, max_length=100)


class MaintenanceReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: int
    title: str
    description: str
    priority: str
    status: str
    reported_by: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


# MAINTENANCE STATUS UPDATE SCHEMA

class MaintenanceReportStatusUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    status: Literal["Open", "In Progress", "Resolved"]
    note: str | None = Field(default=None, max_length=1000)


# REPAIR HISTORY SCHEMA

class RepairHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    old_status: str | None
    new_status: str
    note: str | None
    created_at: datetime
