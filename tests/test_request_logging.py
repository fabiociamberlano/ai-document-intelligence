from fastapi.testclient import (
    TestClient,
)

from app.main import app


client = TestClient(
    app
)


def test_health_has_request_id():

    response = client.get(
        "/api/health"
    )

    assert (
        response.status_code
        == 200
    )

    request_id = (
        response.headers.get(
            "X-Request-ID"
        )
    )

    assert request_id is not None

    assert len(request_id) > 0