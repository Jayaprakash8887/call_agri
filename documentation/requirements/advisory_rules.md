# Advisory Rules

## Purpose
Defines deterministic, rule-based advisories. No ML or free-form generation is allowed in MVP.

---

## Rule Table

| Condition | Advisory ID | Description |
|---------|-------------|-------------|
| seed_available == false | ADV_SEED_001 | Guidance on seed sourcing |
| fertilizer_available == false | ADV_FERT_001 | Fertilizer access advisory |
| irrigation == rainfed | ADV_WATER_001 | Rainfall risk advisory |
| default | ADV_GENERAL_001 | General seasonal advice |

---

## Advisory Principles
- Non-prescriptive
- Informational only
- 30–45 seconds duration
- Local-language only

---
End of ADVISORY_RULES.md

