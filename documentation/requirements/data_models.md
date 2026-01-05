# Data Models

## Purpose
Defines canonical data models used across services. Copilot must not invent additional fields.

---

## CallSession

```json
{
  "call_id": "uuid",
  "phone_hash": "sha256",
  "language": "kn",
  "consent": true,
  "start_time": "ISO-8601",
  "end_time": "ISO-8601",
  "duration_sec": 165,
  "completion_status": "completed"
}
```

---

## FarmerResponse

```json
{
  "call_id": "uuid",
  "question_key": "seed_available",
  "answer": false,
  "confidence": 0.9
}
```

---

## Advisory

```json
{
  "advisory_id": "ADV_SEED_001",
  "language": "kn",
  "category": "seed_availability",
  "duration_sec": 35
}
```

---

## ConsentLog

```json
{
  "call_id": "uuid",
  "consent": true,
  "timestamp": "ISO-8601"
}
```

---
End of DATA_MODELS.md

