from fastapi.testclient import TestClient

from app.api.main import app


def test_health_response_contains_request_id_header() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.headers.get("x-request-id")
