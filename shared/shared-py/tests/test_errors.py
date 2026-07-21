from fastapi import FastAPI
from fastapi.testclient import TestClient
from shared_py.errors import NotFoundError, register_exception_handlers


def _build_app() -> FastAPI:
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/boom-domain")
    async def boom_domain() -> None:
        raise NotFoundError("Doctor not found", details={"doctor_id": "123"})

    @app.get("/boom-unexpected")
    async def boom_unexpected() -> None:
        raise ValueError("something went sideways")

    @app.get("/boom-validated/{value}")
    async def boom_validated(value: int) -> dict[str, int]:
        return {"value": value}

    return app


def test_domain_error_envelope() -> None:
    client = TestClient(_build_app(), raise_server_exceptions=False)
    response = client.get("/boom-domain")
    assert response.status_code == 404
    body = response.json()
    assert body["error"]["code"] == "NOT_FOUND"
    assert body["error"]["message"] == "Doctor not found"
    assert body["error"]["details"] == {"doctor_id": "123"}
    assert "trace_id" in body["error"]


def test_unexpected_error_returns_500_envelope() -> None:
    client = TestClient(_build_app(), raise_server_exceptions=False)
    response = client.get("/boom-unexpected")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"


def test_validation_error_returns_422_envelope() -> None:
    client = TestClient(_build_app(), raise_server_exceptions=False)
    response = client.get("/boom-validated/not-an-int")
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
