"""Standard pagination query params + response envelope (docs/architecture/05-api-conventions.md).

`sort=-created_at,name` -> descending on created_at, then ascending on name. Resource-specific
filter fields are defined by each service; this module only standardizes paging/sorting shape.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Query
from pydantic import BaseModel, Field


class SortField(BaseModel):
    field: str
    descending: bool = False


class PageParams(BaseModel):
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    sort: list[SortField] = Field(default_factory=list)

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size


def page_params(
    page: Annotated[int, Query(ge=1, description="1-indexed page number")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Items per page, max 100")] = 20,
    sort: Annotated[
        str | None, Query(description="Comma-separated fields, prefix with '-' for descending")
    ] = None,
) -> PageParams:
    sort_fields = []
    if sort:
        for raw_field in sort.split(","):
            raw_field = raw_field.strip()
            if not raw_field:
                continue
            descending = raw_field.startswith("-")
            sort_fields.append(SortField(field=raw_field.lstrip("-"), descending=descending))
    return PageParams(page=page, size=size, sort=sort_fields)


class Page[ItemT](BaseModel):
    items: list[ItemT]
    page: int
    size: int
    total: int
    total_pages: int

    @classmethod
    def create(cls, items: list[ItemT], *, total: int, params: PageParams) -> Page[ItemT]:
        total_pages = (total + params.size - 1) // params.size if params.size else 0
        return cls(
            items=items, page=params.page, size=params.size, total=total, total_pages=total_pages
        )
