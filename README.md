
# BenchLog

### Laboratory Equipment & Maintenance Tracker

BenchLog is a lightweight web application for managing laboratory equipment and maintenance records.

It provides a central place to register equipment, report faults, track maintenance progress and maintain a history of repair activities.

The project focuses on simplifying routine equipment management in college computer laboratories.

---

## Features

- Equipment registration and retrieval.
- Maintenance report creation and tracking.
- Maintenance status management:
  - Open
  - In Progress
  - Resolved
- Repair history with activity notes and timestamps.
- Duplicate active report detection for the same equipment and normalized issue title.
- Dashboard statistics for equipment and maintenance activity.
- Responsive web interface.
- REST API documentation through Swagger UI.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data validation | Pydantic |
| Frontend | HTML, CSS, JavaScript |
| API testing | Swagger UI |
| Automated testing | Pytest |
| Development environment | Visual Studio Code |

## Application Structure

```text
BenchLog/
│
├── backend/
│   ├── routers/
│   │   ├── assets.py
│   │   ├── reports.py
│   │   └── dashboard.py
│   │
│   ├── services/
│   │   └── duplicate_detection.py
│   │
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
│
├── frontend/
│   ├── styles/
│   │   └── style.css
│   │
│   ├── scripts/
│   │   └── app.js
│   │
│   ├── favicon.svg
│   └── index.html
│
├── database/
│   └── benchlog.db
│
├── docs/
│   └── data-model.md
│
├── tests/
│   └── test_health.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

The SQLite database is created locally when the application is initialized.

## Getting Started

### Requirements

- Python 3.13
- pip
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd BenchLog
```

Replace the repository URL with your actual GitHub repository address.

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Start the application

```bash
python -m uvicorn backend.main:app --reload
```

### 6. Open BenchLog

Application:

http://127.0.0.1:8000/

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## API Overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/assets/ | Retrieve equipment |
| POST | /api/assets/ | Register equipment |
| GET | /api/assets/{asset_id} | Retrieve one asset |
| GET | /api/reports/ | Retrieve maintenance reports |
| POST | /api/reports/ | Create maintenance report |
| GET | /api/reports/{report_id} | Retrieve one report |
| PATCH | /api/reports/{report_id}/status | Update maintenance status |
| GET | /api/reports/{report_id}/history | Retrieve repair history |
| GET | /api/dashboard/summary | Retrieve dashboard statistics |

## Duplicate Detection

BenchLog checks for an existing active maintenance report before creating a new one.

The check considers:
- The same equipment.
- The normalized issue title.
- Existing reports with Open or In Progress status.

Title normalization ignores capitalization and repeated spaces.

The current application-level synchronization applies within a single server process. Multi-worker deployment requires additional database-level concurrency protection.

## Testing

The backend has an automated Pytest suite.

Run:

```bash
python -m pytest tests/test_health.py -v
```

The current verified suite contains 13 passing tests.

Tests use an isolated in-memory SQLite database, leaving the local application database untouched.

## Current Limitations

BenchLog is a local development MVP.

The following capabilities require further development before institutional deployment:

- User authentication and authorization.
- Multi-user access control.
- Database migration management.
- Backup and recovery.
- Production deployment.
- Database-level protection for concurrent duplicate submissions across multiple processes.

## Project Objective

The objective of BenchLog is to provide a straightforward and maintainable system for managing laboratory equipment and its maintenance lifecycle.

The project demonstrates practical application development using Python, REST APIs, relational databases and frontend integration.
