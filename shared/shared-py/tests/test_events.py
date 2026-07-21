import pytest
from pydantic import BaseModel
from shared_py.events import EventEnvelope, validate_topic_name
from shared_py.testing import FakeEventProducer


class _AppointmentBookedPayload(BaseModel):
    appointment_id: str


@pytest.mark.parametrize(
    "topic",
    [
        "healthcare.appointment.booked.v1",
        "healthcare.lab.availability-changed.v2",
        "healthcare.auth.user-registered.v1",
    ],
)
def test_valid_topic_names(topic: str) -> None:
    validate_topic_name(topic)  # should not raise


@pytest.mark.parametrize(
    "topic",
    [
        "appointment.booked.v1",  # missing 'healthcare' prefix
        "healthcare.appointment.booked",  # missing version
        "healthcare.Appointment.Booked.v1",  # uppercase not allowed
        "healthcare..booked.v1",
    ],
)
def test_invalid_topic_names_raise(topic: str) -> None:
    with pytest.raises(ValueError):
        validate_topic_name(topic)


async def test_fake_event_producer_records_publishes() -> None:
    producer = FakeEventProducer()

    envelope = EventEnvelope[_AppointmentBookedPayload](
        event_type="appointment.booked",
        producer="appointment-service",
        payload=_AppointmentBookedPayload(appointment_id="abc"),
    )
    await producer.publish("healthcare.appointment.booked.v1", envelope, key="abc")

    assert len(producer.published) == 1
    topic, published_envelope, key = producer.published[0]
    assert topic == "healthcare.appointment.booked.v1"
    assert published_envelope.payload.appointment_id == "abc"
    assert key == "abc"
