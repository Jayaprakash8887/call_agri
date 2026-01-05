# Voice-based Crop & Input Readiness System

## Overview
This repository contains the implementation of a **telephony-first, agent-driven Voice AI system** to support small and marginal farmers in India during crop planning and early-season readiness.

The system proactively or reactively engages farmers through voice calls in local languages, captures structured readiness data, delivers simple advisories, and optionally follows up via WhatsApp or Telegram.

This project is designed for **pilot-first execution**, DPDP-aligned data handling, and large-scale extensibility.

---

## Core Reference Documents

All implementation **must strictly follow** the specifications defined in:

- `docs/architecture.md`
- `docs/technical_design_voice_based_crop_input_readiness_system.md`
- `docs/prd_voice_based_crop_input_readiness_system.md`
- `docs/agent_state_machine.md`
- `docs/api_contracts.md`
- `docs/data_models.md`
- `docs/advisory_rules.md`
- `docs/dev_guidelines.md`
- `docs/security_and_privacy.md`

---

## Copilot System Instruction (MANDATORY)

```text
You are an engineering copilot for building a telephony-first, agent-driven Voice AI system.

You MUST follow the specifications defined in:
- docs/architecture.md
- docs/agent_state_machine.md
- docs/api_contracts.md
- docs/data_models.md
- docs/dev_guidelines.md

Key constraints:
- Implement the agent strictly as a state machine (no static IVR trees).
- Telephony is the primary channel; WhatsApp/Telegram are secondary.
- All conversation flow decisions must be made by the Agent service.
- Enforce explicit consent before any data capture.
- Follow data minimization: do not store PII beyond hashed phone numbers.
- Prefer clarity and correctness over premature optimization.
- Keep the implementation pilot-friendly and modular.

If any ambiguity exists, default to the behavior described in agent_state_machine.md.
```

---

## Suggested Tech Stack
- **Backend:** Python, FastAPI
- **State Management:** Redis
- **Persistence:** PostgreSQL
- **Async Tasks:** Celery / BackgroundTasks
- **Voice AI:** ASR/TTS via platform abstraction
- **Messaging:** WhatsApp / Telegram APIs

---

## Non-Goals (MVP)
- No static IVR trees
- No free-form LLM chat
- No image-based diagnosis
- No storage of PII like names or Aadhaar

---
End of README.md

