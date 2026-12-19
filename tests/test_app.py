def test_healthcheck_returns_ok(client):
    response = client.get("/healthcheck")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_create_student(client):
    response = client.post(
        "/api/v1/students", json={"name": "Asha", "age": 21, "course": "CSE"})
    assert response.status_code == 201
    assert response.get_json() == {
        "id": 1, "name": "Asha", "age": 21, "course": "CSE"}


def test_create_student_requires_name(client):
    response = client.post("/api/v1/students", json={"age": 21})
    assert response.status_code == 400


def test_get_all_students(client):
    client.post("/api/v1/students", json={"name": "Asha"})
    client.post("/api/v1/students", json={"name": "Ravi"})
    response = client.get("/api/v1/students")
    assert response.status_code == 200
    assert [s["name"] for s in response.get_json()] == ["Asha", "Ravi"]


def test_get_one_student(client):
    client.post("/api/v1/students", json={"name": "Asha"})
    response = client.get("/api/v1/students/1")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Asha"


def test_get_missing_student_returns_404(client):
    response = client.get("/api/v1/students/99")
    assert response.status_code == 404


def test_update_student_changes_only_sent_fields(client):
    client.post("/api/v1/students",
                json={"name": "Asha", "age": 21, "course": "CSE"})
    response = client.put("/api/v1/students/1", json={"age": 22})
    assert response.status_code == 200
    assert response.get_json() == {
        "id": 1, "name": "Asha", "age": 22, "course": "CSE"}


def test_update_missing_student_returns_404(client):
    response = client.put("/api/v1/students/99", json={"age": 22})
    assert response.status_code == 404


def test_delete_student(client):
    client.post("/api/v1/students", json={"name": "Asha"})
    response = client.delete("/api/v1/students/1")
    assert response.status_code == 204
    assert client.get("/api/v1/students/1").status_code == 404


def test_delete_missing_student_returns_404(client):
    response = client.delete("/api/v1/students/99")
    assert response.status_code == 404
