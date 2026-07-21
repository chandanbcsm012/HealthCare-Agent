import pytest
from shared_py.config import BaseAppSettings


@pytest.fixture
def settings() -> BaseAppSettings:
    return BaseAppSettings(service_name="test-service")
