# BenchLog — Laboratory Equipment & Maintenance Tracker

BenchLog is a lightweight web application for managing laboratory equipment and maintenance work orders. It helps a college computer laboratory keep an organised equipment register, record faults, track repair progress, preserve status history, and monitor maintenance activity from one dashboard.

![BenchLog dashboard](docs/screenshots/dashboard.png)

## Features

- **Equipment register:** add and view equipment with a unique asset code, category, laboratory, and location.
- **Maintenance work orders:** report equipment faults with a title, description, priority, and reporter details.
- **Status tracking:** follow work orders through `Open`, `In Progress`, and `Resolved` states.
- **Repair history:** retain a timestamped history of status changes and technician notes.
- **Duplicate-report detection:** prevent a second active report with the same normalised title for the same asset while an existing report is `Open` or `In Progress`.
- **Operational dashboard:** view equipment totals, work-order totals, status counts, active work, and active high-priority work.
- **REST API:** interact with the backend through documented FastAPI endpoints.
- **Automated tests:** validate core API behaviour using pytest and FastAPI's test client.

## Technology stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Database | SQLite, SQLAlchemy |
| Frontend | HTML, CSS, JavaScript |
| API server | Uvicorn |
| Testing | Pytest, FastAPI TestClient |

## Project structure

```text
BenchLog/
├── backend/
│   ├── routers/
│   │   ├── assets.py
│   │   ├── dashboard.py
│   │   └── reports.py
│   ├── services/
│   │   └── duplicate_detection.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── database/
│   └── .gitkeep
├── docs/
│   ├── screenshots/
│   │   └── dashboard.png
│   ├── data-model.md
│   └── project-plan.md
├── frontend/
│   ├── scripts/app.js
│   ├── styles/style.css
│   ├── favicon.svg
│   └── index.html
├── tests/
│   └── test_health.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Run locally

### 1. Clone the repository

```powershell
git clone https://github.com/udayagiriyashwanthsriram/BenchLog.git
cd BenchLog
```

### 2. Create and activate a virtual environment

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run the project interpreter directly in the later commands using `\.venv\Scripts\python.exe`.

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the application

Run from the project root:

```powershell
python -m uvicorn backend.main:app --reload
```

Open the application at:

- **Dashboard:** http://127.0.0.1:8000/
- **API documentation:** http://127.0.0.1:8000/docs
- **Health check:** http://127.0.0.1:8000/health

The SQLite database is created/used locally in the `database/` directory. Database files are excluded from Git so local lab records are not uploaded with the source code.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Check service health |
| `GET` | `/api/assets/` | List registered equipment |
| `POST` | `/api/assets/` | Register equipment |
| `GET` | `/api/assets/{asset_id}` | Retrieve one equipment record |
| `GET` | `/api/reports/` | List maintenance work orders |
| `POST` | `/api/reports/` | Create a maintenance work order |
| `GET` | `/api/reports/{report_id}` | Retrieve one work order |
| `PATCH` | `/api/reports/{report_id}/status` | Update work-order status and add a note |
| `GET` | `/api/reports/{report_id}/history` | Retrieve status-change history |
| `GET` | `/api/dashboard/summary` | Retrieve dashboard statistics |

Interactive request schemas and response examples are available in the FastAPI documentation at `/docs` while the application is running.

## Data model

BenchLog uses three main entities:

- **Asset:** equipment identity, asset code, category, laboratory, and location.
- **MaintenanceReport:** the reported issue, linked asset, priority, current status, reporter, and timestamps.
- **RepairHistory:** each recorded status transition, the previous and new status, a note, and its timestamp.

An asset can have multiple maintenance reports. A maintenance report can have multiple repair-history entries.

## Run tests

From the project root, with the virtual environment active:

```powershell
python -m pytest tests/test_health.py -v
```

The current test suite covers health checks, asset registration and retrieval, duplicate handling, work-order creation, status updates, repair history, and dashboard statistics.

## Current design and operational notes

- BenchLog is intended as a lightweight academic/laboratory operations project, not a production maintenance-management platform.
- Duplicate detection and the in-process report lock protect normal single-server use. The lock does not coordinate multiple application worker processes; a multi-worker deployment should use database-enforced concurrency controls.
- The project currently uses SQLite for local persistence. A larger multi-user deployment should evaluate an appropriate production database, authentication, authorisation, backups, and operational monitoring.
- Do not commit the local SQLite database, virtual environment, secrets, or environment-specific files.

## Future improvements

Possible next steps include role-based access for lab staff and technicians, equipment search and filtering, exportable maintenance reports, notifications, and deployment with a production database.

## License

No open-source license has been specified yet. All rights remain with the project owner unless a license is added to this repository.
