# Voice-based Crop & Input Readiness System

Telephony-first, Agent-driven Voice AI platform for Small & Marginal Farmers in India.

## Overview

This system enables automated voice calls to farmers to:
1. Collect crop readiness information (seed, fertilizer, irrigation status)
2. Provide localized agricultural advisories
3. Support multiple Indian languages (Kannada, Hindi, Marathi, Telugu, Tamil, English)
4. Integrate with WhatsApp/Telegram for follow-up communication

## Tech Stack

| Component | Technology |
|-----------|------------|
| **Framework** | FastAPI (Python 3.11+) |
| **Database** | DocumentDB (MongoDB API on PostgreSQL) |
| **State Management** | Redis with TTL |
| **LLM Integration** | LiteLLM (provider-agnostic) |
| **Voice ASR/TTS** | Sarvam, Bhashini, Google (pluggable) |
| **Task Queue** | Celery + Redis |
| **Containerization** | Docker + Docker Compose |

## Project Structure

```
call_agri/
├── app/
│   ├── main.py                 # FastAPI application entry
│   ├── core/
│   │   ├── config.py           # Settings and configuration
│   │   └── logging.py          # Structured logging
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── agent/
│   │   │   ├── state_machine.py # Conversation state machine
│   │   │   └── prompts.py       # Multilingual prompts
│   │   ├── voice/
│   │   │   ├── base.py          # ASR/TTS interfaces
│   │   │   ├── sarvam.py        # Sarvam AI provider
│   │   │   ├── bhashini.py      # Bhashini provider
│   │   │   ├── google.py        # Google Cloud provider
│   │   │   └── factory.py       # Provider factory
│   │   ├── llm/
│   │   │   └── provider.py      # LiteLLM integration
│   │   └── advisory/
│   │       └── engine.py        # Rule-based advisory engine
│   ├── db/
│   │   ├── mongodb.py           # MongoDB connection
│   │   ├── redis.py             # Redis state store
│   │   └── repositories.py      # Data repositories
│   ├── api/
│   │   └── routes/
│   │       ├── health.py        # Health checks
│   │       ├── calls.py         # Call management
│   │       ├── agent.py         # Agent interactions
│   │       ├── advisory.py      # Advisory delivery
│   │       ├── channels.py      # WhatsApp/Telegram
│   │       └── simulate.py      # Local simulation
│   └── workers/
│       ├── celery_app.py        # Celery configuration
│       └── tasks.py             # Async tasks
├── tests/
│   ├── test_state_machine.py
│   ├── test_advisory.py
│   └── test_voice.py
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── README.md
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Using Docker Compose

```bash
# Clone and navigate to project
cd call_agri

# Copy environment template
cp .env.example .env

# Edit .env with your API keys
vim .env

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f app

# Access API docs
open http://localhost:8000/docs
```

### Local Development

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Start Redis (required)
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Start DocumentDB (required)
docker run -d --name documentdb -p 27017:27017 \
  ghcr.io/ferretdb/ferretdb:latest \
  -e FERRETDB_POSTGRESQL_URL=postgres://...

# Run application
uvicorn app.main:app --reload --port 8000

# Run tests
pytest tests/ -v
```

## API Endpoints

### Health
- `GET /health` - Detailed health check
- `GET /ready` - Readiness probe
- `GET /live` - Liveness probe

### Call Management
- `POST /calls/start` - Start new call session
- `POST /calls/end` - End call session
- `GET /calls/status/{call_id}` - Get call status
- `GET /calls/history` - List recent calls

### Agent Interaction
- `POST /agent/input` - Process speech input
- `POST /agent/dtmf` - Process DTMF input
- `GET /agent/state/{call_id}` - Get conversation state
- `POST /agent/silence/{call_id}` - Handle silence timeout

### Advisory
- `POST /advisory/generate` - Generate advisory
- `POST /advisory/deliver/{call_id}` - Record delivery
- `GET /advisory/list` - List all advisories
- `GET /advisory/stats` - Delivery statistics

### Simulation (Development)
- `POST /simulate/start` - Start simulation
- `POST /simulate/{id}/input` - Send text input
- `POST /simulate/{id}/dtmf` - Send DTMF
- `GET /simulate/{id}/state` - Get simulation state
- `POST /simulate/full-flow` - Run full happy path

## Configuration

Key environment variables:

```bash
# Database
DOCUMENTDB_URI=mongodb://localhost:27017
DATABASE_NAME=call_agri

# Redis
REDIS_URL=redis://localhost:6379/0

# Voice Providers
SARVAM_API_KEY=your-key
BHASHINI_API_KEY=your-key
GOOGLE_CLOUD_PROJECT=your-project

# LLM Provider
LITELLM_PROVIDER=openai
OPENAI_API_KEY=your-key

# Feature Flags
DEFAULT_LANGUAGE=kannada
ASR_PROVIDER=sarvam
TTS_PROVIDER=sarvam
```

## Agent State Machine

```
INIT → LANGUAGE_SELECTION → CONSENT → FARMER_PROFILE → CROP_READINESS → ADVISORY → FOLLOW_UP_OFFER → END
                              ↓
                             END (if consent denied)
```

### States

1. **INIT** - Call initialization
2. **LANGUAGE_SELECTION** - Choose language (DTMF 1-6 or speech)
3. **CONSENT** - Recording consent
4. **FARMER_PROFILE** - Collect district, landholding, irrigation
5. **CROP_READINESS** - Collect crop, seed, fertilizer status
6. **ADVISORY** - Deliver rule-based advisory
7. **FOLLOW_UP_OFFER** - Offer WhatsApp/callback
8. **END** - Call termination

## Supported Languages

| Code | Language | DTMF |
|------|----------|------|
| kn | Kannada | 1 |
| hi | Hindi | 2 |
| mr | Marathi | 3 |
| te | Telugu | 4 |
| ta | Tamil | 5 |
| en | English | 6 |

## Advisory Rules

Advisories are selected based on:
- **Seed unavailable** → Seed procurement guidance
- **Fertilizer unavailable** → Fertilizer information
- **Rainfed/inadequate irrigation** → Water management tips
- **All inputs ready** → General crop care guidance

## Performance Targets

| Metric | Target |
|--------|--------|
| ASR Latency | < 2 seconds |
| TTS Latency | < 1.5 seconds |
| State Transition | < 500ms |
| End-to-End Turn | < 4 seconds |

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_state_machine.py -v
```

## Monitoring

- **Flower** (Celery): http://localhost:5555
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## License

MIT License

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/xyz`)
3. Commit changes (`git commit -am 'Add xyz'`)
4. Push to branch (`git push origin feature/xyz`)
5. Create Pull Request
