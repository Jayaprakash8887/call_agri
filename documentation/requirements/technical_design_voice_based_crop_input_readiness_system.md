# 🌾 Voice-based Crop & Input Readiness System

**Telephony-first, Agentic Voice AI for Small & Marginal Farmers**

---

## 1. Overview

This document describes the technical design for a **telephony-first, multilingual Voice AI system** aimed at supporting small and marginal farmers during crop planning and early-season readiness. The system captures structured data on crop and input readiness, provides basic advisories, and supports large-scale deployment across Indian languages.

The design prioritizes:
- Telephony-based access (feature-phone friendly)
- Agentic (decision-driven) conversation orchestration
- Consent-aware, DPDP-aligned data handling
- Incremental scale from pilot to large deployments

---

## 2. Goals & Non-Goals

### 2.1 Goals
- Enable inbound and opt-in outbound voice conversations with farmers
- Capture crop readiness indicators (crop choice, inputs, irrigation)
- Deliver simple, rule-based advisories in local languages
- Support Telegram and WhatsApp as secondary engagement channels
- Be feasible for an **individual-led pilot**
- Scale to hundreds of thousands of voice minutes

### 2.2 Non-Goals
- Image-based crop or pest diagnosis
- Predictive yield modeling
- Replacing agronomists or extension officers
- App-based onboarding or smartphone-only flows
- Mandatory farmer database at pilot stage

---

## 3. Target Users

### 3.1 Primary Beneficiaries
- Small and marginal farmers
- Feature-phone and smartphone users
- Low digital literacy, language-first users

### 3.2 Secondary Stakeholders
- State agriculture departments
- Farmer Producer Organisations (FPOs)
- NGOs and social sector partners
- Policy and planning teams (data consumers)

---

## 4. Core Use Cases

### UC1: Inbound Missed Call → Callback (Primary Pilot Flow)
1. Farmer gives a missed call to a published number
2. System automatically calls back
3. Voice AI conducts the interaction

### UC2: Outbound Opt-in Calls (Post-Pilot)
- Calls made only to farmers who explicitly opt in
- Used for reminders or follow-ups

### UC3: WhatsApp / Telegram Follow-up
- Voice-note advisories
- Text summaries
- Seasonal alerts and reminders

---

## 5. System Architecture

### 5.1 High-Level Architecture

```
Farmer
  │
  ▼
Telephony Gateway (Inbound/Outbound)
  │
  ▼
Voice AI Layer (ASR + TTS)
  │
  ▼
Agentic Orchestration Service
  │   ├─ Consent Manager
  │   ├─ Conversation State Manager
  │   ├─ Advisory Engine (Rule-based)
  │   └─ Channel Router
  │
  ▼
Data Store (Minimal, Anonymised)
  │
  ▼
Analytics & Metrics
```

### 5.2 Channel Extensions
- WhatsApp Business API (secondary)
- Telegram Bot API (secondary)

---

## 6. Functional Requirements

### 6.1 Call Lifecycle

#### FR-1: Language Selection
- Language selection as the first interaction
- Persist selected language across sessions

#### FR-2: Consent Handling
- Mandatory explicit consent before recording or data capture
- Consent captured via DTMF or voice confirmation
- Consent event logged with timestamp

#### FR-3: Farmer Profiling (Lightweight)

| Attribute | Description |
|---------|------------|
| Phone Hash | Auto-generated, anonymised |
| Language | Selected during call |
| State/District | Optional |
| Landholding Category | Small / Marginal / Other |
| Irrigation Type | Rainfed / Borewell / Canal |

No personally identifiable data (name, Aadhaar, address) is stored.

---

### 6.2 Crop Readiness Conversation

Mandatory questions:
- Crop planned for the season
- Seed availability (Yes/No)
- Fertilizer availability (Yes/No)
- Irrigation access
- Primary concern (guided open response)

Agent behavior:
- Dynamically skip irrelevant questions
- Retry once on silence
- Provide clarification prompts
- Gracefully exit on repeated failure

---

### 6.3 Advisory Delivery

- Advisories are **rule-based**, not ML-driven
- Short (30–45 seconds)
- Informational and non-prescriptive
- Delivered via call and optionally via WhatsApp/Telegram

Example rules:
- No seed availability → advisory on local sourcing
- Rainfed + water concern → drought-risk guidance
- Fertilizer unavailable → timing and alternatives

---

### 6.4 Call Completion
- Thank user
- Offer WhatsApp/Telegram follow-up
- End call cleanly

---

## 7. Agentic Orchestration Design

### 7.1 Agent Responsibilities
- Decide next question
- Manage retries and silence
- Enforce consent checks
- Maintain conversation state
- Decide channel switch (call → WhatsApp)
- Optimize call duration

### 7.2 Agent State Model

```
{
  call_id,
  language,
  consent_status,
  farmer_profile,
  current_stage,
  collected_answers,
  retry_count
}
```

---

## 8. Non-Functional Requirements

### 8.1 Scalability
- Pilot: ~10 concurrent calls
- Scale: 1,000+ concurrent calls
- Stateless services preferred
- Externalized conversation state

### 8.2 Performance
- ASR latency < 2 seconds
- TTS response < 1.5 seconds
- Silence timeout: 5 seconds

### 8.3 Reliability
- Single retry on call failure
- Graceful handling of partial data
- Safe termination on disconnect

### 8.4 Cost Control
- Target average call duration: ≤ 3 minutes
- Push long content to asynchronous channels

---

## 9. Data Management

### 9.1 Data Minimization (DPDP-Aligned)

Stored data:
- Hashed phone number
- Language
- District (optional)
- Crop type
- Boolean readiness indicators
- Advisory delivered
- Consent timestamp

Not stored:
- Names
- Exact addresses
- Aadhaar or IDs
- Long-term call recordings

---

### 9.2 Logical Data Model

#### Calls
```
call_id
start_time
duration
language
consent_given
completion_status
```

#### Responses
```
call_id
question_id
answer
confidence_score
```

#### Advisories
```
call_id
advisory_type
delivery_channel
```

---

## 10. Telephony Requirements

- Inbound number with missed-call detection
- Outbound callback capability
- DTMF and speech input support
- Configurable call recording

---

## 11. Multi-Channel Integration

### 11.1 WhatsApp / Telegram

Supported:
- Voice-note advisories
- Text summaries
- “Call me again” triggers
- Seasonal reminder pushes

Not required in MVP:
- Free-form chat
- Image uploads
- Human agent handoff

---

## 12. Security & Compliance

- Explicit voice-based consent
- Encrypted storage
- Short retention for audio
- Anonymised analytics
- Audit trail for consent events

---

## 13. Observability & Metrics

### Core Metrics
- Calls initiated
- Calls completed
- Drop-off stage
- Average call duration
- Language distribution
- Advisory delivery rate

### Optional Metrics
- Retry count
- Silence frequency
- Question confusion rate

---

## 14. MVP Implementation Plan

### Phase 1 (2–3 weeks)
- Inbound calls
- Language selection
- Consent capture
- 5–6 readiness questions
- Rule-based advisory
- Metrics logging

### Phase 2
- WhatsApp voice notes
- Additional languages
- Improved agent logic

### Phase 3
- Outbound opt-in calls
- Partner onboarding
- Policy dashboards

---

## 15. Suggested Technology Stack

- Telephony: SIP/DID provider
- Voice AI: ASR + TTS platform
- Orchestration: Python or Node.js service
- Storage: PostgreSQL + Redis
- Messaging: WhatsApp Business API, Telegram Bot API

---

## 16. Success Criteria

A successful pilot demonstrates:
- Working multilingual voice flow
- Clean consent capture
- Reliable data collection
- Farmer engagement
- Clear scalability path

---

**End of Document**

