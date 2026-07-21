"""Framework-free domain entities.

Deliberately plain (a `dataclass`, not a Pydantic/SQLAlchemy model) so business logic in
`domain/services.py` stays testable without FastAPI or a database — see
docs/architecture/08-backend-architecture.md ("Why domain models != ORM models"). The ORM mapping
lives separately in `infra/db/models.py`.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(slots=True)
class Doctor:
    id: UUID
    name: str
    specialty: str
    gender: str
    city: str
    rating: float = 0.0
    # TODO(milestone-1): populated via shared_py's embedding provider factory
    # (name + specialty + bio -> vector) and used for pgvector similarity search in the doctor
    # search/matching endpoint. The column/type exists now (see infra/db/models.py) purely to
    # prove out the pgvector extension + migration mechanics; no embedding is computed yet.
    embedding: list[float] | None = None
