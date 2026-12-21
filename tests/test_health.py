
import pytest

from fastapi.testclient import TestClient

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database import Base, get_db


# ============================================
# TEST DATA
# ============================================

ASSET_DATA = {
    "asset_code": "TEST-PC-001",
    "name": "Test Desktop Computer",
    "category": "Computer",
    "lab_name": "Test Laboratory",
    "location": "Block A, Room 101"
}


REPORT_DATA = {
    "asset_id": 1,
    "title": "Computer not starting",
    "description": "The test computer does not start.",
    "priority": "High",
    "reported_by": "Test Student"
}


# ============================================
# TEST DATABASE AND CLIENT
# ============================================

@pytest.fixture
def client():

    # Create an isolated in-memory SQLite database
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    # Enable SQLite foreign-key enforcement
    @event.listens_for(test_engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()

        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        finally:
            cursor.close()

    # Create test database tables
    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False
    )

    # Override the application's database dependency
    def override_get_db():
        db = TestSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)

        Base.metadata.drop_all(bind=test_engine)

        test_engine.dispose()


# ============================================
# HELPER FUNCTIONS
# ============================================

def create_test_asset(client):
    return client.post(
        "/api/assets/",
        json=ASSET_DATA
    )


def create_test_report(client, overrides=None):
    data = {**REPORT_DATA, **(overrides or {})}

    return client.post(
        "/api/reports/",
        json=data
    )


def update_status(client, report_id, new_status, note):
    return client.patch(
        f"/api/reports/{report_id}/status",
        json={
            "status": new_status,
            "note": note
        }
    )


# ============================================
# 1. HEALTH CHECK
# ============================================

def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


# ============================================
# 2. ASSET REGISTRATION
# ============================================

def test_asset_registration(client):

    response = create_test_asset(client)

    assert response.status_code == 201

    data = response.json()

    assert data["asset_code"] == "TEST-PC-001"
    assert data["name"] == "Test Desktop Computer"


# ============================================
# 3. DUPLICATE ASSET PREVENTION
# ============================================

def test_duplicate_asset_code(client):

    first = create_test_asset(client)

    second = create_test_asset(client)

    assert first.status_code == 201
    assert second.status_code == 409


# ============================================
# 4. ASSET RETRIEVAL
# ============================================

def test_asset_retrieval(client):

    create_test_asset(client)

    response = client.get("/api/assets/1")

    assert response.status_code == 200

    assert response.json()["id"] == 1


def test_missing_asset(client):

    response = client.get("/api/assets/999")

    assert response.status_code == 404


# ============================================
# 5. MAINTENANCE REPORT CREATION
# ============================================

def test_report_creation(client):

    create_test_asset(client)

    response = create_test_report(client)

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Computer not starting"
    assert data["status"] == "Open"
    assert data["priority"] == "High"


# ============================================
# 6. INVALID ASSET REPORT
# ============================================

def test_report_for_missing_asset(client):

    response = create_test_report(client)

    assert response.status_code == 404


# ============================================
# 7. DUPLICATE REPORT DETECTION
# ============================================

def test_active_duplicate_report(client):

    create_test_asset(client)

    first = create_test_report(client)

    duplicate = create_test_report(
        client,
        {
            "title": "  COMPUTER   NOT STARTING  "
        }
    )

    assert first.status_code == 201
    assert duplicate.status_code == 409


# ============================================
# 8. RESOLVED REPORT CAN BE REPORTED AGAIN
# ============================================

def test_new_report_after_resolution(client):

    create_test_asset(client)

    first = create_test_report(client)

    assert first.status_code == 201

    report_id = first.json()["id"]

    resolved = update_status(
        client,
        report_id,
        "Resolved",
        "Computer repaired successfully."
    )

    assert resolved.status_code == 200

    second = create_test_report(client)

    assert second.status_code == 201


# ============================================
# 9. STATUS UPDATE REQUIRES NOTE
# ============================================

def test_status_update_requires_note(client):

    create_test_asset(client)

    report = create_test_report(client)

    report_id = report.json()["id"]

    response = client.patch(
        f"/api/reports/{report_id}/status",
        json={
            "status": "In Progress",
            "note": "   "
        }
    )

    assert response.status_code == 422


# ============================================
# 10. STATUS TRANSITION AND HISTORY
# ============================================

def test_status_workflow_and_history(client):

    create_test_asset(client)

    report = create_test_report(client)

    assert report.status_code == 201

    report_id = report.json()["id"]

    # Open -> In Progress
    in_progress = update_status(
        client,
        report_id,
        "In Progress",
        "Technician started inspection."
    )

    assert in_progress.status_code == 200

    # In Progress -> Resolved
    resolved = update_status(
        client,
        report_id,
        "Resolved",
        "Equipment repaired successfully."
    )

    assert resolved.status_code == 200

    assert resolved.json()["resolved_at"] is not None

    # Resolved -> In Progress is not permitted
    invalid_transition = update_status(
        client,
        report_id,
        "In Progress",
        "Attempted invalid transition."
    )

    assert invalid_transition.status_code == 409

    # Verify repair history
    history = client.get(
        f"/api/reports/{report_id}/history"
    )

    assert history.status_code == 200

    records = history.json()

    assert len(records) == 3

    assert records[0]["new_status"] == "Open"
    assert records[1]["new_status"] == "In Progress"
    assert records[2]["new_status"] == "Resolved"


# ============================================
# 11. REOPEN RESOLVED REPORT
# ============================================

def test_reopen_resolved_report(client):

    create_test_asset(client)

    report = create_test_report(client)

    report_id = report.json()["id"]

    update_status(
        client,
        report_id,
        "Resolved",
        "Initial repair completed."
    )

    reopened = update_status(
        client,
        report_id,
        "Open",
        "The same problem occurred again."
    )

    assert reopened.status_code == 200

    assert reopened.json()["status"] == "Open"

    assert reopened.json()["resolved_at"] is None


# ============================================
# 12. DASHBOARD STATISTICS
# ============================================

def test_dashboard_statistics(client):

    create_test_asset(client)

    report_one = create_test_report(
        client,
        {
            "title": "Keyboard not working",
            "priority": "High"
        }
    )

    report_two = create_test_report(
        client,
        {
            "title": "Monitor display issue",
            "priority": "Medium"
        }
    )

    update_status(
        client,
        report_two.json()["id"],
        "Resolved",
        "Monitor issue fixed."
    )

    response = client.get("/api/dashboard/summary")

    assert response.status_code == 200

    data = response.json()

    assert data["total_assets"] == 1
    assert data["total_reports"] == 2
    assert data["open_reports"] == 1
    assert data["resolved_reports"] == 1
    assert data["active_reports"] == 1
    assert data["high_priority_active"] == 1


# ============================================
# TEST SUITE COMPLETE
# ============================================
