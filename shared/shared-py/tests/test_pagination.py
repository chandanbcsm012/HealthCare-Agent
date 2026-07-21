from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from shared_py.pagination import Page, PageParams, page_params


def _build_app() -> FastAPI:
    app = FastAPI()

    @app.get("/items")
    async def list_items(params: Annotated[PageParams, Depends(page_params)]) -> Page[str]:
        all_items = [f"item-{i}" for i in range(1, 51)]
        page_items = all_items[params.offset : params.offset + params.size]
        return Page.create(page_items, total=len(all_items), params=params)

    return app


def test_default_pagination() -> None:
    client = TestClient(_build_app())
    response = client.get("/items")
    body = response.json()
    assert body["page"] == 1
    assert body["size"] == 20
    assert body["total"] == 50
    assert body["total_pages"] == 3
    assert len(body["items"]) == 20


def test_explicit_page_and_size() -> None:
    client = TestClient(_build_app())
    response = client.get("/items", params={"page": 3, "size": 20})
    body = response.json()
    assert body["page"] == 3
    assert body["items"] == [
        "item-41",
        "item-42",
        "item-43",
        "item-44",
        "item-45",
        "item-46",
        "item-47",
        "item-48",
        "item-49",
        "item-50",
    ]


def test_size_capped_at_100() -> None:
    client = TestClient(_build_app())
    response = client.get("/items", params={"size": 500})
    assert response.status_code == 422


def test_sort_parsing_descending_and_ascending() -> None:
    params = page_params(page=1, size=20, sort="-created_at,name")
    assert params.sort[0].field == "created_at"
    assert params.sort[0].descending is True
    assert params.sort[1].field == "name"
    assert params.sort[1].descending is False
