"""Domain entities — plain Python, framework-free (separate from `infra.db.models` ORM classes).

Milestone 0 scaffolds `LabCenter` only. `LabPackage`, `PackagePricing`, and
`LabAvailabilitySlot` (see docs/architecture/10-database-schema.md#lab-service-lab_db) land in
Milestone 1 alongside real pricing/availability logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class LabCenter:
    id: UUID
    name: str
    city: str
    home_collection_available: bool
    created_at: datetime
