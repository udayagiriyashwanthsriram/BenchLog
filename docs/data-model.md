
# BenchLog - Database Design

## 1. Assets

Stores registered laboratory equipment.

- id: Primary key
- asset_code: Unique equipment identifier
- name: Equipment name
- category: Equipment category
- lab_name: Laboratory name
- location: Physical location
- created_at: Registration timestamp

## 2. Maintenance Reports

Stores equipment fault reports.

- id: Primary key
- asset_id: Foreign key referencing Assets
- title: Problem title
- description: Problem details
- priority: Low, Medium, or High
- status: Open, In Progress, or Resolved
- reported_by: Reporter's name
- created_at: Creation timestamp
- updated_at: Last update timestamp
- resolved_at: Resolution timestamp

## 3. Repair History

Stores maintenance activities and status changes.

- id: Primary key
- report_id: Foreign key referencing Maintenance Reports
- old_status: Previous status
- new_status: New status
- note: Activity description
- created_at: Activity timestamp

## Relationships

- One Asset can have multiple Maintenance Reports.
- One Maintenance Report can have multiple Repair History entries.

## Database

SQLite

## ORM

SQLAlchemy
