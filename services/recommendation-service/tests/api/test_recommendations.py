"""API tests for `/api/v1/recommendations`:

- `POST` persists a `RecommendationEvent` + its `RecommendationItem`s exactly as given (seeding
  endpoint — no real generation logic in Milestone 0).
- `GET` returns the items of the most recent event for a `user_id` in the standard `Page` shape
  (docs/architecture/05-api-conventions.md), or an empty page if the user has no event yet.
"""

from __future__ import annotations

from typing import Any
from uuid import uuid4

import pytest
from httpx import AsyncClient


def _create_payload(user_id: str) -> dict[str, Any]:
    return {
        "user_id": user_id,
        "context_type": "post_booking",
        "items": [
            {"item_type": "doctor", "item_ref": str(uuid4()), "score": 0.91},
            {"item_type": "lab_package", "item_ref": str(uuid4()), "score": 0.62},
        ],
    }


@pytest.mark.asyncio
async def test_create_recommendation_persists_event_and_items(client: AsyncClient) -> None:
    user_id = str(uuid4())

    response = await client.post("/api/v1/recommendations", json=_create_payload(user_id))

    assert response.status_code == 201
    body = response.json()
    assert body["event"]["user_id"] == user_id
    assert body["event"]["context_type"] == "post_booking"
    assert body["event"]["id"]
    assert body["event"]["created_at"]
    assert len(body["items"]) == 2
    item_types = {item["item_type"] for item in body["items"]}
    assert item_types == {"doctor", "lab_package"}
    for item in body["items"]:
        assert item["recommendation_event_id"] == body["event"]["id"]


@pytest.mark.asyncio
async def test_get_recommendations_returns_items_for_most_recent_event(
    client: AsyncClient,
) -> None:
    user_id = str(uuid4())
    create_response = await client.post("/api/v1/recommendations", json=_create_payload(user_id))
    assert create_response.status_code == 201

    response = await client.get("/api/v1/recommendations", params={"user_id": user_id})

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["page"] == 1
    assert body["size"] == 20
    assert len(body["items"]) == 2
    scores = {item["score"] for item in body["items"]}
    assert scores == {0.91, 0.62}


@pytest.mark.asyncio
async def test_get_recommendations_with_no_data_returns_empty_page(client: AsyncClient) -> None:
    response = await client.get("/api/v1/recommendations", params={"user_id": str(uuid4())})

    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["total"] == 0
    assert body["total_pages"] == 0
