"""EventProducer/Consumer wiring, topic constants, and payload schemas for admin-portal-service.

Milestone 0 publishes nothing yet. Milestone 4 is expected to add an
`onboarding_request.approved` (or similar) event once approving a request actually provisions a
hospital/doctor/lab record in doctor-service/lab-service — add the topic to
`docs/architecture/04-event-catalog.md` in the same change that introduces the producer.
"""

from __future__ import annotations
