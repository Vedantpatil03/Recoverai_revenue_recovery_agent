# RecoverAI — AI-Powered Revenue Recovery Agent

RecoverAI is an AI-powered revenue recovery system designed to help businesses recover revenue lost through failed payments.

The system detects revenue at risk, analyzes failed-payment context, determines the appropriate recovery intervention, executes a bounded recovery workflow, verifies successful payments, and maintains an audit trail of recovery actions.

---

##  Track

**Razorpay Buildathon — Track 03: AI Revenue Recovery**

> Find revenue that's slipping away and win it back.

---

##  Problem Statement

Businesses lose revenue when customer payments fail.

A failed payment is easy to identify, but deciding what to do next is more difficult:

- Should the payment be retried?
- Should the customer receive a reminder?
- Has the retry limit already been reached?
- Should the case be escalated for manual review?
- Was the revenue actually recovered?

Repeated automatic retries can be inappropriate and may violate merchant recovery policies.

RecoverAI addresses this problem by providing an automated, bounded recovery workflow from failed-payment detection to recovery outcome.

---

##  Solution

RecoverAI acts as an AI-powered recovery orchestration agent.

It follows the workflow:

```text
Failed Payment
      ↓
Revenue at Risk Detection
      ↓
RecoverAI Agent
      ↓
Recovery Decision Engine
      ↓
Policy Engine
      ↓
┌────────────┬──────────────┬─────────────┐
│            │              │             │
▼            ▼              ▼
RETRY      REMINDER      ESCALATE
│            │              │
▼            ▼              ▼
Razorpay   Customer       Manual Review
Recovery   Follow-up
│
▼
Payment Verification
      ↓
Recovery Result
      ↓
Audit Trail
      ↓
Dashboard

```

## Technology Stack

- **Backend:** Python, FastAPI, Pydantic, PyMongo
- **Database:** MongoDB
- **Payments:** Razorpay SDK and signature verification
- **Frontend:** React 19, Vite, Axios
- **Quality checks:** Pytest-style Python tests, ESLint, and Vite production build

## API Reference

All request bodies are JSON. FastAPI returns HTTP 422 for invalid request payloads.

### Health

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Confirm the API is running |
| `GET` | `/health` | Health check |

### Create records

| Method | Endpoint | Required fields |
| --- | --- | --- |
| `POST` | `/merchants` | `merchant_id`, `business_name`, `email` |
| `POST` | `/customers` | `customer_id`, `merchant_id`, `name`, `email` |
| `POST` | `/transactions` | `transaction_id`, `merchant_id`, `customer_id`, `order_id`, `amount`, `status` |
| `POST` | `/payments` | `payment_id`, `transaction_id`, `merchant_id`, `customer_id`, `amount`, `payment_method`, `status` |
| `POST` | `/recovery-cases` | `case_id`, `merchant_id`, `customer_id`, `case_type`, `source_id`, `amount_at_risk` |
| `POST` | `/recovery-actions` | See `app.models.recovery_action.RecoveryAction` |
| `POST` | `/policies` | `policy_id`, `merchant_id` |
| `POST` | `/audit-logs` | See `app.models.audit_log.AuditLog` |

### Recovery workflow

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/recovery-agent/{payment_id}/run` | Detect a failed payment, create/update its case, decide an action, and execute it |
| `GET` | `/recovery-cases` | List all recovery cases |
| `GET` | `/recovery-cases/{case_id}` | Fetch one recovery case |
| `POST` | `/recovery-cases/{case_id}/execute` | Prepare the payment recovery action |
| `POST` | `/recovery-cases/{case_id}/reminder` | Send a recovery reminder |
| `POST` | `/recovery-cases/{case_id}/escalate` | Escalate a recovery case |
| `GET` | `/recovery-cases/{case_id}/activity` | Return audit activity for a case |
| `POST` | `/payments/razorpay/verify` | Verify a Razorpay payment signature |

The Razorpay verification endpoint accepts `razorpay_order_id`, `razorpay_payment_id`, and `razorpay_signature` as query parameters.



### Merchant Dashboard
<img width="1867" height="922" alt="image" src="https://github.com/user-attachments/assets/c8ac8929-e1c2-4ca0-b2ae-a0038a89ca8c" />

<img width="1892" height="925" alt="image" src="https://github.com/user-attachments/assets/68bf111b-784f-45f7-905f-04e69f13395d" />



