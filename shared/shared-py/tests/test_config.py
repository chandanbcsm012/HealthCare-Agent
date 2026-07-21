import pytest
from shared_py.config import BaseAppSettings, Environment


def test_defaults_are_local_and_sane() -> None:
    settings = BaseAppSettings(service_name="doctor-service")
    assert settings.service_name == "doctor-service"
    assert settings.environment == Environment.LOCAL
    assert settings.is_local is True
    assert settings.llm_provider == "ollama"
    assert settings.embedding_provider == "ollama"


def test_environment_overridable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ENVIRONMENT", "prod")
    settings = BaseAppSettings(service_name="doctor-service")
    assert settings.environment == Environment.PROD
    assert settings.is_local is False
