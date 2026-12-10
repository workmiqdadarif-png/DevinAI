import pytest
from fastapi.testclient import TestClient

from app.main import app, store


@pytest.fixture()
def client():
    store.reset()
    yield TestClient(app)


def valid_employee(**overrides):
    data = {
        "name": "Jane Doe",
        "email": "jane.doe@example.com",
        "department": "engineering",
        "role": "Software Engineer",
        "salary": 75000.0,
    }
    data.update(overrides)
    return data


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


class TestCreateEmployee:
    def test_create_employee(self, client):
        response = client.post("/employees", json=valid_employee())
        assert response.status_code == 201
        body = response.json()
        assert body["id"] == 1
        assert body["name"] == "Jane Doe"
        assert body["email"] == "jane.doe@example.com"
        assert body["department"] == "engineering"
        assert body["role"] == "Software Engineer"
        assert body["salary"] == 75000.0

    def test_create_employee_assigns_incrementing_ids(self, client):
        first = client.post("/employees", json=valid_employee()).json()
        second = client.post(
            "/employees", json=valid_employee(email="john@example.com")
        ).json()
        assert first["id"] == 1
        assert second["id"] == 2

    def test_create_employee_rejects_invalid_email(self, client):
        response = client.post("/employees", json=valid_employee(email="not-an-email"))
        assert response.status_code == 422

    def test_create_employee_rejects_negative_salary(self, client):
        response = client.post("/employees", json=valid_employee(salary=-1))
        assert response.status_code == 422

    def test_create_employee_rejects_missing_fields(self, client):
        response = client.post("/employees", json={"name": "Jane Doe"})
        assert response.status_code == 422

    def test_create_employee_rejects_invalid_department(self, client):
        response = client.post(
            "/employees", json=valid_employee(department="not-a-department")
        )
        assert response.status_code == 422


class TestGetEmployee:
    def test_get_employee(self, client):
        created = client.post("/employees", json=valid_employee()).json()
        response = client.get(f"/employees/{created['id']}")
        assert response.status_code == 200
        assert response.json() == created

    def test_get_employee_not_found(self, client):
        response = client.get("/employees/999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Employee 999 not found"


class TestListEmployees:
    def test_list_employees_empty(self, client):
        response = client.get("/employees")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_employees(self, client):
        client.post("/employees", json=valid_employee())
        client.post("/employees", json=valid_employee(email="a@b.com", department="hr"))
        response = client.get("/employees")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_list_employees_filter_by_department(self, client):
        client.post("/employees", json=valid_employee())
        client.post("/employees", json=valid_employee(email="a@b.com", department="hr"))
        response = client.get("/employees", params={"department": "hr"})
        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["department"] == "hr"


class TestUpdateEmployee:
    def test_update_employee(self, client):
        created = client.post("/employees", json=valid_employee()).json()
        response = client.put(
            f"/employees/{created['id']}",
            json={"role": "Senior Engineer", "salary": 95000.0},
        )
        assert response.status_code == 200
        body = response.json()
        assert body["role"] == "Senior Engineer"
        assert body["salary"] == 95000.0
        # untouched fields are preserved
        assert body["name"] == "Jane Doe"
        assert body["email"] == "jane.doe@example.com"

    def test_update_employee_not_found(self, client):
        response = client.put("/employees/999", json={"role": "X"})
        assert response.status_code == 404

    def test_update_employee_rejects_invalid_data(self, client):
        created = client.post("/employees", json=valid_employee()).json()
        response = client.put(
            f"/employees/{created['id']}", json={"salary": -100}
        )
        assert response.status_code == 422

    def test_update_employee_empty_payload_is_noop(self, client):
        created = client.post("/employees", json=valid_employee()).json()
        response = client.put(f"/employees/{created['id']}", json={})
        assert response.status_code == 200
        assert response.json() == created


class TestDeleteEmployee:
    def test_delete_employee(self, client):
        created = client.post("/employees", json=valid_employee()).json()
        response = client.delete(f"/employees/{created['id']}")
        assert response.status_code == 204
        assert client.get(f"/employees/{created['id']}").status_code == 404

    def test_delete_employee_not_found(self, client):
        response = client.delete("/employees/999")
        assert response.status_code == 404
