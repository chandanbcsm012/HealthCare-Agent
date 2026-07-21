# Data Flow: AI Chat-Driven Booking

Example: *"Book my father's cardiologist appointment next Friday after 5 PM."*

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend (chat UI)
    participant AI as ai-conversation-service
    participant LLM as Ollama (LLM Factory)
    participant Doc as doctor-service
    participant Fam as auth-service (family members)
    participant Appt as appointment-service

    User->>FE: types message
    FE->>AI: POST /api/v1/conversations/{id}/messages (WebSocket or SSE stream)
    AI->>AI: LangGraph: classify_intent node
    AI->>LLM: generate() — intent + entity extraction
    LLM-->>AI: intent=BOOK_APPOINTMENT, entities={relation: father, specialty: cardiologist, day: next Friday, after: 17:00}
    AI->>Fam: GET /api/v1/family-members?relation=father (resolve which family member)
    Fam-->>AI: family_member_id
    AI->>Doc: GET /api/v1/doctors?specialty=cardiologist&available_after=17:00&date=<resolved Friday>
    Doc-->>AI: candidate doctors + slots
    AI->>AI: plan node — if >1 strong candidate, ask a clarifying question; else proceed
    alt needs clarification
        AI-->>FE: "I found 2 cardiologists available after 5 PM — Dr. Rao (4.8, 2km) or Dr. Iyer (4.6, 5km). Which one?"
        User->>FE: picks one
    end
    AI->>Appt: POST /api/v1/appointments (tool call, on behalf of family_member_id)
    Appt-->>AI: 201 { appointment_id, status }
    AI->>LLM: generate() — compose natural-language confirmation
    LLM-->>AI: "Booked! Dr. Rao, Friday 5:30 PM. Want a reminder 2 hours before?"
    AI-->>FE: streamed response
```

## LangGraph node mapping

See [09-langgraph-workflows.md](../09-langgraph-workflows.md) for the full graph definition. The
nodes exercised above: `classify_intent` → `resolve_entities` (family member, specialty, time
window) → `plan` (decide: clarify vs. act) → `call_tools` (Doctor search, Appointment booking,
tool wrappers over each service's REST API) → `respond` (LLM composes the final message,
streamed back over the same connection).

## Why entity resolution calls Auth (family members) before Doctor search

Family member resolution must happen first because "cardiologist" + "next Friday after 5 PM" are
meaningless without knowing *whose* calendar/insurance/location context applies — the Doctor
search call is parameterized by the resolved family member's city/insurance, not the logged-in
user's.
