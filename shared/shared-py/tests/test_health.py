from fastapi import FastAPI
from fastapi.testclient import TestClient
from shared_py.health import build_health_router


def test_healthz_always_ok() -> None:
    app = FastAPI()
    app.include_router(build_health_router(service_name="doctor-service"))
    client = TestClient(app)

    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readyz_ok_when_all_checks_pass() -> None:
    async def db_ok() -> bool:
        return True

    app = FastAPI()
    app.include_router(
        build_health_router(service_name="doctor-service", checks={"database": db_ok})
    )
    client = TestClient(app)

    response = client.get("/readyz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": True}}


def test_readyz_degraded_when_a_check_fails() -> None:
    async def db_down() -> bool:
        return False

    async def redis_ok() -> bool:
        return True

    app = FastAPI()
    app.include_router(
        build_health_router(
            service_name="doctor-service", checks={"database": db_down, "redis": redis_ok}
        )
    )
    client = TestClient(app)

    response = client.get("/readyz")

    assert response.status_code == 503
    assert response.json()["status"] == "degraded"


def test_readyz_degraded_when_check_raises() -> None:
    async def db_raises() -> bool:
        raise RuntimeError("connection refused")

    app = FastAPI()
    app.include_router(
        build_health_router(service_name="doctor-service", checks={"database": db_raises})
    )
    client = TestClient(app)

    response = client.get("/readyz")

    assert response.status_code == 503
