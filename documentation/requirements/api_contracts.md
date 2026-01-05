# API Contracts

## Overview
This document defines the core APIs between telephony, voice AI, the agent service, and messaging channels.

---

## 1. Start Call Session
### POST /calls/start

**Request**
```json
{
  "call_id": "uuid",
  "phone_hash": "sha256",
  "direction": "inbound",
  "timestamp": "ISO-8601"
}
```

**Response**
```json
{
  "agent_state": "LANGUAGE_SELECTION",
  "prompt": {
    "text": "For Kannada press 1...",
    "language": "multi"
  }
}
```

---

## 2. Agent Input (Speech)
### POST /agent/input

```json
{
  "call_id": "uuid",
  "input_type": "speech",
  "text": "Kannada",
  "confidence": 0.92
}
```

---

## 3. Agent Input (DTMF)
### POST /agent/dtmf

```json
{
  "call_id": "uuid",
  "digit": "1"
}
```

---

## 4. Generate Advisory
### POST /advisory/generate

```json
{
  "language": "kn",
  "context": {
    "crop": "paddy",
    "seed_available": false,
    "irrigation": "rainfed"
  }
}
```

**Response**
```json
{
  "advisory_id": "ADV_SEED_001",
  "text": "For paddy farmers without seeds...",
  "duration_sec": 35
}
```

---

## 5. Channel Notification
### POST /channel/notify

```json
{
  "call_id": "uuid",
  "channel": "whatsapp",
  "language": "kn",
  "payload": {
    "type": "voice_note",
    "advisory_id": "ADV_SEED_001"
  }
}
```

---

## 6. End Call Session
### POST /calls/end

```json
{
  "call_id": "uuid",
  "duration": 165,
  "completion_status": "completed"
}
```

---
End of API_Contracts.md

