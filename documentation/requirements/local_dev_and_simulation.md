# Local Development & Simulation

## Purpose
Allows development without live telephony integration.

---

## Call Simulation

- Simulate calls via REST API
- Feed text input as ASR output
- Observe state transitions

---

## Example Curl

```bash
curl -X POST http://localhost:8000/calls/start \
  -H "Content-Type: application/json" \
  -d '{"call_id":"test-1","phone_hash":"abc"}'
```

---

## Local Stack

- FastAPI
- Redis (docker)
- PostgreSQL (docker)

---
End of LOCAL_DEV_AND_SIMULATION.md

