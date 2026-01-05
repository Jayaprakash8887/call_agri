# Development Guidelines

## Purpose
This document defines **mandatory engineering rules** to ensure consistency, safety, and correctness across the codebase.

---

## Architectural Rules

- The **Agent State Machine is the single source of truth** for conversation flow
- No business logic inside API route handlers
- No direct database access from the state machine
- Channel-specific logic must be isolated (telephony vs WhatsApp)

---

## Coding Standards

- Use explicit enums for agent states
- Each state must have:
  - Entry action
  - Input handler
  - Exit condition
- Avoid deep nesting; prefer readable branching

---

## Error Handling

- All external failures must degrade gracefully
- Never crash a call due to ASR/TTS issues
- Silence or low-confidence input → retry once, then skip

---

## Logging

- Log state transitions explicitly
- Do not log raw audio or transcripts
- Phone numbers must always be hashed before logging

---

## Testing Rules

- Unit tests for state transitions
- Mock ASR/TTS during tests
- Simulate call flows without telephony dependency

---
End of DEV_GUIDELINES.md

