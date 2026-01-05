# 📄 Product Requirements Document (PRD)

## Product: Voice-based Crop & Input Readiness System

**Telephony-first, Agentic Voice AI for Small & Marginal Farmers**

---

## 1. Product Summary

The Voice-based Crop & Input Readiness System is a **telephony-first, multilingual Voice AI product** designed to support small and marginal farmers in India during crop planning and early-season readiness. The system proactively or reactively engages farmers through voice calls to assess crop plans, availability of seeds and fertilizers, irrigation access, and seasonal concerns. Based on responses, it delivers simple, non-prescriptive advisories in local languages and captures structured readiness data at scale.

The product is built to be **accessible on feature phones**, compliant with data protection principles, and scalable across states and languages. Telegram and WhatsApp are supported as **secondary engagement channels** for follow-ups and reminders.

---

## 2. Problem Statement

### 2.1 User Problem

Small and marginal farmers often:
- Make crop decisions with limited, late, or unclear information
- Lack timely awareness of input availability (seeds, fertilizers)
- Receive advisories that are not local-language or timely
- Are excluded from app-based digital agriculture solutions

### 2.2 Systemic Problem

Government departments and social sector organisations:
- Lack real-time, structured data on farmer readiness
- Depend on manual surveys that are slow and expensive
- Cannot reach farmers at scale using digital-only channels

---

## 3. Goals & Success Criteria

### 3.1 Product Goals
- Reach farmers through **voice calls in local languages**
- Improve early-season preparedness and risk awareness
- Capture reliable, structured readiness data at scale
- Enable low-cost pilots that can scale to state or national programs

### 3.2 Success Metrics (Pilot)

| Metric | Target |
|------|--------|
| Farmers reached | 50–300 |
| Call completion rate | ≥ 60% |
| Avg call duration | ≤ 180 sec |
| Advisory delivered | ≥ 90% of completed calls |
| Language coverage | 2–3 languages |

---

## 4. Target Users & Personas

### 4.1 Primary Persona – Small Farmer
- Owns <2 hectares of land
- Uses a feature phone or basic smartphone
- Prefers local language communication
- Limited access to extension officers

### 4.2 Secondary Persona – Agriculture Program Manager
- Works in state agriculture department / NGO / FPO
- Needs aggregate readiness insights
- Uses dashboards or reports (future phase)

---

## 5. User Journeys

### 5.1 Inbound Missed Call Journey (Primary)
1. Farmer gives a missed call to advertised number
2. System calls back automatically
3. Language selection
4. Consent confirmation
5. Crop readiness conversation
6. Advisory delivery
7. Optional WhatsApp/Telegram opt-in
8. Call ends

### 5.2 WhatsApp / Telegram Follow-up Journey
- Farmer receives voice note or text summary
- Farmer can trigger “Call me again” option

---

## 6. In-Scope & Out-of-Scope

### 6.1 In-Scope (MVP)
- Telephony-based inbound calls
- Multilingual voice interaction
- Consent capture and logging
- Rule-based advisories
- Structured data collection
- Basic metrics and logs

### 6.2 Out-of-Scope (Initial)
- Image-based diagnosis
- Human expert handoff
- Complex ML predictions
- Smartphone-only features

---

## 7. Functional Requirements

### 7.1 Language & Accessibility
- Support Indian languages (Kannada, Hindi, Marathi, Telugu, Tamil)
- Simple prompts and slow speech rate
- DTMF fallback where speech fails

### 7.2 Consent & Compliance
- Mandatory consent prompt at call start
- Ability to exit if consent not provided
- Consent event logged with timestamp

### 7.3 Crop Readiness Data Capture

Mandatory fields:
- Crop planned
- Seed availability (Yes/No)
- Fertilizer availability (Yes/No)
- Irrigation type
- Primary concern

### 7.4 Advisory Delivery
- Rule-based advisory selection
- Short (30–45 sec) voice advisory
- Language-aligned content

### 7.5 Multi-Channel Support
- WhatsApp / Telegram opt-in
- Voice-note advisories
- Text summaries

---

## 8. Non-Functional Requirements

### 8.1 Performance
- ASR response < 2 seconds
- TTS generation < 1.5 seconds
- Silence timeout ≤ 5 seconds

### 8.2 Scalability
- Pilot: ≤ 10 concurrent calls
- Scale: ≥ 1,000 concurrent calls

### 8.3 Reliability
- Single retry on call failure
- Partial data persistence on disconnect

### 8.4 Cost Constraints
- Avg call duration ≤ 3 minutes
- Push long content to async channels

---

## 9. Data & Privacy Requirements

### 9.1 Data Minimisation

Stored:
- Hashed phone number
- Language
- District (optional)
- Crop & readiness indicators
- Advisory type
- Consent timestamp

Not stored:
- Name
- Exact address
- Aadhaar

### 9.2 Retention
- Audio retained short-term for QA
- Aggregated analytics retained longer

---

## 10. Metrics & Analytics

### 10.1 Core Metrics
- Calls initiated
- Calls completed
- Drop-off stage
- Avg call duration
- Advisory delivery rate

### 10.2 Impact Metrics
- Farmers reached
- Readiness gaps identified
- Repeat engagement

---

## 11. Rollout & Phasing

### Phase 1 – Pilot
- Inbound calls only
- 1–2 states
- 2–3 languages

### Phase 2 – Expansion
- WhatsApp/Telegram engagement
- Additional languages
- Advisory refinement

### Phase 3 – Scale
- Outbound opt-in calls
- Partner integrations
- Dashboards for stakeholders

---

## 12. Dependencies & Assumptions

### Dependencies
- Telephony provider
- Voice AI platform
- Messaging APIs

### Assumptions
- Farmers prefer voice over apps
- Inbound missed-call model ensures consent
- Partners support scale distribution

---

## 13. Risks & Mitigations

| Risk | Mitigation |
|-----|-----------|
| Low call completion | Shorter prompts, retries |
| Language ASR errors | DTMF fallback |
| Overlong calls | Agent-driven cutoffs |
| Misinterpretation | Non-prescriptive advisories |

---

## 14. Open Questions (For Pilot)

- Which crops to prioritise per state?
- Best timing for pre-season calls?
- Optimal advisory length per language?

---

## 15. Definition of Success

The product is successful if it:
- Runs a stable multilingual pilot
- Demonstrates farmer engagement
- Collects usable readiness data
- Shows a clear path to scale

---

**End of PRD**