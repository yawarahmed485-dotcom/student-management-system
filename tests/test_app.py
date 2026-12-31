
import pytest
import database
from app import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database, "DB_PATH", tmp_path / "test_students.db"
    )

    database.init_db()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def student_data():
    return {
        "name": "Ali Khan",
        "roll_number": "CS-001",
        "email": "ali@example.com",
        "department": "Computer Science",
        "semester": "5"
    }


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Student Management System" in response.data


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}


def test_add_student_page(client):
    response = client.get("/add")

    assert response.status_code == 200
    assert b"Add New Student" in response.data


def test_add_student(client):
    response = client.post(
        "/add",
        data=student_data(),
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Ali Khan" in response.data
    assert b"CS-001" in response.data


def test_duplicate_roll_number(client):
    client.post("/add", data=student_data())

    response = client.post(
        "/add",
        data=student_data()
    )

    assert b"This roll number already exists." in response.data


def test_invalid_semester(client):
    data = student_data()
    data["semester"] = "10"

    response = client.post("/add", data=data)

    assert b"Semester must be between 1 and 8." in response.data


def test_search_student(client):
    client.post("/add", data=student_data())

    response = client.get("/?search=Ali")

    assert b"Ali Khan" in response.data

    response = client.get("/?search=Unknown")

    assert b"No students found." in response.data


def test_edit_student(client):
    client.post("/add", data=student_data())

    data = student_data()
    data["name"] = "Ali Ahmed"
    data["semester"] = "6"

    response = client.post(
        "/edit/1",
        data=data,
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Ali Ahmed" in response.data
    assert b"Ali Khan" not in response.data


def test_delete_student(client):
    client.post("/add", data=student_data())

    response = client.post(
        "/delete/1",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Ali Khan" not in response.data
    assert b"No students found." in response.data


def test_student_not_found(client):
    response = client.get("/edit/999")

    assert response.status_code == 404

# ==========================================
# Version 2.1 - Dashboard Analytics Tests
# ==========================================


def test_analytics_empty_database(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b'id="total-students">0</h2>' in response.data
    assert b'id="total-departments">0</h2>' in response.data
    assert b'id="average-semester">0.0</h2>' in response.data
    assert b'id="matching-records">0</h2>' in response.data


def test_analytics_total_students(client):
    client.post("/add", data=student_data())

    second = student_data()
    second["name"] = "Ahmed Khan"
    second["roll_number"] = "CS-002"
    second["email"] = "ahmed@example.com"

    client.post("/add", data=second)

    response = client.get("/")

    assert response.status_code == 200
    assert b'id="total-students">2</h2>' in response.data


def test_analytics_total_departments(client):
    client.post("/add", data=student_data())

    second = student_data()
    second["roll_number"] = "SE-002"
    second["department"] = "Software Engineering"

    client.post("/add", data=second)

    third = student_data()
    third["roll_number"] = "CS-003"

    client.post("/add", data=third)

    response = client.get("/")

    assert b'id="total-students">3</h2>' in response.data
    assert b'id="total-departments">2</h2>' in response.data


def test_analytics_average_semester(client):
    first = student_data()
    first["semester"] = "3"

    client.post("/add", data=first)

    second = student_data()
    second["roll_number"] = "CS-002"
    second["semester"] = "6"

    client.post("/add", data=second)

    response = client.get("/")

    assert b'id="average-semester">4.5</h2>' in response.data


def test_analytics_matching_records(client):
    client.post("/add", data=student_data())

    second = student_data()
    second["name"] = "Ahmed Khan"
    second["roll_number"] = "CS-002"

    client.post("/add", data=second)

    response = client.get("/?search=Ali")

    assert b'id="total-students">2</h2>' in response.data
    assert b'id="matching-records">1</h2>' in response.data

    response = client.get("/?search=Unknown")

    assert b'id="matching-records">0</h2>' in response.data


def test_analytics_after_edit_and_delete(client):
    client.post("/add", data=student_data())

    updated = student_data()
    updated["semester"] = "7"

    client.post("/edit/1", data=updated)

    response = client.get("/")

    assert b'id="average-semester">7.0</h2>' in response.data

    client.post("/delete/1")

    response = client.get("/")

    assert b'id="total-students">0</h2>' in response.data
    assert b'id="total-departments">0</h2>' in response.data
    assert b'id="average-semester">0.0</h2>' in response.data
    assert b'id="matching-records">0</h2>' in response.data
