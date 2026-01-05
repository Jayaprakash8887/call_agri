# System Architecture

## Overview
This document describes the overall architecture for the **Voice-based Crop & Input Readiness System**. The system is telephony-first, agent-driven, and supports WhatsApp/Telegram as secondary channels.

## High-Level Architecture

```
Farmer (Feature Phone / Smartphone)
        |
        v
Telephony Gateway (Inbound / Outbound)
        |
        v
Voice AI Layer (ASR / TTS)
        |
        v
Agent Orchestration Service
  - State Machine
  - Consent Manager
  - Decision Engine
  - Advisory Engine
  - Channel Router
        |
        v
Data Stores
  - PostgreSQL (persistent data)
  - Redis (conversation state)
        |
        v
Analytics & Monitoring
```

## Key Design Principles
- Telephony-first, feature-phone compatible
- Agent-driven (no static IVR trees)
- Channel-agnostic backend
- DPDP-aligned data minimization
- Pilot-friendly, scalable design

## Component Responsibilities

### Telephony Gateway
- Missed-call detection
- Outbound callback initiation
- DTMF and audio streaming

### Voice AI Layer
- Automatic Speech Recognition (ASR)
- Text-to-Speech (TTS)
- Language-specific models

### Agent Orchestration Service
- Maintains conversation state
- Decides next prompt or action
- Enforces consent
- Optimizes call duration
- Routes follow-ups to WhatsApp/Telegram

### Data Layer
- Stores anonymized farmer responses
- Logs consent and call metadata
- Supports analytics queries

---
End of Architecture.md

