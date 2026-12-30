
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
