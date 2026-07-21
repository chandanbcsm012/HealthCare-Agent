# Key UX Flows & Wireframes

Visual direction: ChatGPT (conversational primacy) + Linear (density, keyboard-first) + Stripe
Dashboard (data clarity) + Vercel/Notion (typography, whitespace) + Apple Health (personal health
data presentation) + Google Calendar (scheduling interactions). Practo/Apollo/1mg inform the
*workflow* (booking steps, family accounts, lab packages), not the visual language — this product
should read as a premium SaaS tool, not a listings marketplace.

## 1. Landing / chat-first entry

```
┌───────────────────────────────────────────────────┐
│  [Logo]                       [Search] [Sign in]   │
├───────────────────────────────────────────────────┤
│                                                     │
│         "How can I help with your health today?"   │
│                                                     │
│   ┌─────────────────────────────────────────────┐  │
│   │  Message the AI assistant...            [→] │  │
│   └─────────────────────────────────────────────┘  │
│                                                     │
│   [Find a doctor]  [Book a lab test]  [My family]   │
│                                                     │
└───────────────────────────────────────────────────┘
```

Chat input is the primary affordance (largest, centered, autofocused) — traditional search/filter
UI is available (the three quick-action chips + a persistent nav search) but never forced first.

## 2. Chat conversation (booking in progress)

```
┌───────────────────────────────────────────────────┐
│ ← Conversations                          [+ New]   │
├───────────────────────────────────────────────────┤
│  You: Book my father's cardiologist next Friday    │
│       after 5 PM                                    │
│                                                     │
│  AI:  I found 2 cardiologists available:            │
│       ┌─────────────────┐ ┌─────────────────┐      │
│       │ Dr. Rao  ★4.8   │ │ Dr. Iyer  ★4.6  │      │
│       │ 2km · 5:30 PM   │ │ 5km · 6:00 PM   │      │
│       │  [Select]        │ │  [Select]        │      │
│       └─────────────────┘ └─────────────────┘      │
│                                                     │
│  [Typing indicator when streaming]                  │
├───────────────────────────────────────────────────┤
│  [Message...]                                 [→]   │
└───────────────────────────────────────────────────┘
```

Doctor candidate cards render as rich inline components (not plain text) — the model emits a
structured tool-result the frontend renders as a card grid, per
[09-langgraph-workflows.md](09-langgraph-workflows.md)'s `respond` node contract.

## 3. Doctor profile page

Hero (photo, name, specialty, rating, verified badge) → availability calendar (Google
Calendar-style week grid, tap a slot to start booking) → about/qualifications → reviews →
"Compare" action (adds to a comparison tray, per the "Compare these doctors" example prompt).

## 4. Appointment dashboard

Card-based timeline (Stripe Dashboard-style): upcoming appointments grouped by day, each card
showing provider, time, status pill (confirmed/pending payment/completed), and inline actions
(reschedule, cancel, get directions, view report). A right-rail summary shows KPIs relevant to the
user (next appointment countdown, family members' upcoming items) using Recharts sparklines per
the `dataviz` skill's methodology once real chart work begins.

## 5. Family management

Table/card hybrid: one row per family member (avatar, name, relation, age) with an "Book for
them" quick action and a per-member appointment history drill-down. Adding a member is a
Zod-validated multi-field form (React Hook Form) with inline validation, not a modal wizard.

## 6. Notification center

Bell icon → slide-over panel, grouped by Today/Earlier, each item with channel icon
(email/SMS/WhatsApp/push), read/unread state, and a deep link to the relevant
appointment/payment. Real-time items arrive via Socket.io and animate in (Framer Motion,
respecting `prefers-reduced-motion`).

## 7. Admin portal (onboarding)

Stepper form (Linear-style: minimal chrome, clear step indicator) for hospital/doctor/lab
onboarding: entity details → documents upload → pricing → review → submit. A separate
analytics-service-backed dashboard (KPI cards + Recharts trend lines) shows bookings/revenue/
utilization/cancellation — visually distinct from the patient-facing app (denser, more
tabular, Stripe Dashboard-inspired) since its audience is internal.

## Universal states

Every flow above implements, per screen: skeleton loaders (matching final layout to avoid
layout shift), empty state (first-time user, no data yet — with a clear next action), error
state (with a retry button wired to the underlying React Query `refetch`), and toast
notifications for background action outcomes (e.g. "Appointment rescheduled") — see
[07-frontend-architecture.md](07-frontend-architecture.md) for the implementation contract.
