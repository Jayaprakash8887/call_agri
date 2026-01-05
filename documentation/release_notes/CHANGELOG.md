# Changelog

All notable changes to the Voice-based Crop & Input Readiness System will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [Unreleased]

### Planned
- Telephony integration (SIP/VoIP)
- WhatsApp Business API integration
- Telegram Bot integration
- ML-based advisory recommendations
- Weather API integration
- Multi-tenant support

---

## [0.1.0] - 2026-01-05

### Added

#### Core Features
- Agent state machine with 8 states (INIT → LANGUAGE_SELECTION → CONSENT → FARMER_PROFILE → CROP_READINESS → ADVISORY → FOLLOW_UP_OFFER → END)
- Multi-language support for 6 Indian languages (Kannada, Hindi, Marathi, Telugu, Tamil, English)
- DTMF and speech-based language selection
- Consent management with audit logging
- Farmer profile collection (district, landholding, irrigation type)
- Crop readiness assessment (crop planned, seed/fertilizer availability, irrigation status)

#### Voice Integration
- Provider-agnostic ASR/TTS abstraction layer
- Sarvam AI voice provider implementation
- Bhashini voice provider implementation
- Google Cloud Speech/TTS provider implementation
- Voice provider factory with singleton pattern

#### LLM Integration
- LiteLLM-based provider abstraction
- Support for OpenAI, Anthropic, Azure, Cohere, Mistral, Sarvam
- Intent extraction service
- Clarification question generation
- Multi-language translation

#### Advisory System
- Rule-based advisory engine with priority scoring
- 4 advisory categories (seed, fertilizer, water, general)
- Multilingual advisory content
- Advisory delivery tracking

#### API Layer
- Health check endpoints (`/health`, `/ready`, `/live`)
- Call management endpoints (`/calls/*`)
- Agent interaction endpoints (`/agent/*`)
- Advisory endpoints (`/advisory/*`)
- Channel notification endpoints (`/channel/*`)
- Simulation endpoints for local testing (`/simulate/*`)

#### Infrastructure
- FastAPI async web framework
- DocumentDB (MongoDB API) for persistence
- Redis for state management with TTL
- Celery for background task processing
- Docker Compose configuration
- Structured logging with structlog
- OpenTelemetry instrumentation

#### Developer Experience
- Comprehensive test suite (31 tests)
- Call simulation endpoint for testing without telephony
- Local development documentation
- Environment configuration templates

### Security
- Consent-first data collection
- PII masking in logs
- Session-based state isolation

---

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 0.1.0 | 2026-01-05 | Initial alpha release |

---

## Upgrade Guide

### From Pre-release to 0.1.0

This is the initial release. No upgrade path required.

---

## Deprecation Notices

None in this release.
