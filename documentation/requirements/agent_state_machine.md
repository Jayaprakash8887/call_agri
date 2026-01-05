# Agent Decision Flow & State Machine

## Purpose
This document defines the **agentic decision flow** that governs all farmer interactions. The agent acts as a state machine with clear transitions, retries, and exit conditions.

## State Overview

```
INIT
 → LANGUAGE_SELECTION
   → CONSENT
     → FARMER_PROFILE
       → CROP_READINESS
         → ADVISORY
           → FOLLOW_UP_OFFER
             → END
```

## State Definitions

### INIT
- Triggered when call connects
- Initializes session and retry counters

### LANGUAGE_SELECTION
- Prompts user to choose language
- Accepts DTMF or speech
- Fallback to default language after retries

### CONSENT (Mandatory)
- Explicit opt-in for recording and data use
- If consent not given → END

### FARMER_PROFILE
- Lightweight profiling (district, landholding, irrigation)
- Skippable questions

### CROP_READINESS
- Core data capture stage
- Mandatory questions:
  - Planned crop
  - Seed availability
  - Fertilizer availability
  - Irrigation adequacy
  - Primary concern

### ADVISORY
- Rule-based advisory selection
- Short, non-prescriptive guidance

### FOLLOW_UP_OFFER
- Offer WhatsApp/Telegram follow-up
- Optional opt-in

### END
- Thank user
- Persist call summary
- Terminate call

## Retry & Failure Policy

| Scenario | Handling |
|--------|----------|
| Silence | Retry once |
| ASR low confidence | Simplify prompt |
| Repeated failure | Skip question |
| Consent denied | Immediate exit |
| Call drop | Persist partial data |

---
End of Agent_State_Machine.md

