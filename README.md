# RecoverAI — AI-Powered Revenue Recovery Agent

 **Razorpay AI Buildathon 2026 — Track 03: AI Revenue Recovery**

RecoverAI is an AI-powered revenue recovery agent that detects revenue at risk from failed payments, determines the appropriate recovery intervention, and executes a bounded recovery workflow.

The system follows a simple principle:

**Detect → Decide → Act → Recover → Record**

---

##  Problem Statement

Failed payments create direct revenue risk for merchants. However, every failed payment should not be handled in the same way.

For example:

- A temporary bank/network failure may be suitable for a retry.
- A payment that has reached its retry limit should not be retried indefinitely.
- Repeated failures may require manual intervention.
- Some failures should be handled with a customer reminder rather than another payment attempt.

RecoverAI addresses this problem by automatically analyzing failed payments and selecting an appropriate recovery action while respecting predefined recovery policies and boundaries.

---

##  Solution

RecoverAI acts as an intelligent orchestration layer between failed payments and recovery actions.

For each failed payment, the system:

1. Detects the payment failure.
2. Identifies the amount at risk.
3. Analyzes the payment context.
4. Determines the appropriate recovery action.
5. Checks recovery policies and retry boundaries.
6. Executes the permitted action.
7. Records the result.
8. Maintains an audit trail.
9. Displays the recovery status to the merchant.

### Supported Recovery Actions

ActionWhen Used **Retry Payment**Temporary failures where another attempt is allowed **Send Reminder**Cases where automatic retry is not appropriate **Escalate**Repeated failures or high-risk cases requiring manual review

---

#  System Architecture

```
                     FAILED PAYMENT
                           │
                           ▼
                  ┌──────────────────┐
                  │  RecoverAI Agent │
                  │   Orchestrator   │
                  └────────┬─────────┘
                           │
                           ▼
              ┌─────────────────────────┐
              │ Recovery Decision Engine│
              └────────────┬────────────┘
                           │
                           ▼
                  ┌──────────────────┐
                  │   Policy Engine  │
                  │ Retry Boundaries │
                  └────────┬─────────┘
                           │
                           ▼
                    ACTION SELECTION
                           │
             ┌─────────────┼─────────────┐
             ▼             ▼             ▼
          RETRY         REMINDER      ESCALATE
             │             │             │
             ▼             ▼             ▼
         Razorpay       Recovery      Manual
         Test Mode       Action        Review
             │             │             │
             └─────────────┼─────────────┘
                           ▼
                   RECOVERY RESULT
                           │
                           ▼
                  ┌──────────────────┐
                  │     MongoDB      │
                  │ Cases / Actions  │
                  │   / Audit Logs   │
                  └────────┬─────────┘
                           │
                           ▼
                  Merchant Dashboard
```

---

#  AI Agent Workflow

The core agent is implemented in:

```
app/agents/recover_agent.py
```

The RecoverAI Agent acts as the orchestration layer.

It coordinates:

```
Payment Context
      ↓
Decision Engine
      ↓
Policy Validation
      ↓
Action Selection
      ↓
Action Execution
      ↓
Recovery Result
      ↓
Audit Trail
```

The Agent can dispatch one of three bounded actions:

```
retry_payment
send_reminder
escalate
```

---

#  Recovery Decision Engine

Implemented in:

```
app/services/recovery_decision_engine.py
```

The Decision Engine analyzes payment information such as:

- Failure reason
- Payment attempt number
- Payment amount
- Merchant retry policy

### Example Decision Logic

**Temporary failure:**

```
temporary_failure
timeout
network_error
bank_timeout
technical_failure
```

→ `retry_payment`

**Repeated payment attempts:**

```
attempt_number >= 3
```

→ `escalate`

**High-value payment:**

```
amount >= ₹50,000
```

→ `escalate`

**Permanent failure:**

```
invalid_account
account_closed
invalid_card
permanent_failure
card_expired
```

→ `send_reminder`

This prevents the system from blindly retrying every failed payment.

---

#  Policy & Bounded Recovery

RecoverAI is designed around **bounded execution**.

The system does not continuously retry failed payments without limits.

The Policy Engine checks whether an action is allowed before execution.

This provides:

- Retry boundaries
- Controlled automation
- Prevention of endless retries
- Manual escalation when required
- Traceability of decisions

Example:

```
Payment Failure
      ↓
Is retry allowed?
      ↓
   YES ─────→ Retry
      │
      NO
      ↓
Reminder / Escalation
```

---

#  Razorpay Integration

RecoverAI integrates with **Razorpay Test Mode** for the payment recovery workflow.

For a retryable failed payment:

```
RecoverAI
    ↓
Retry Decision
    ↓
Create Razorpay Test Order
    ↓
Razorpay Checkout
    ↓
Successful Test Payment
    ↓
Server-Side Verification
    ↓
Recovery Recorded
```

The project uses Razorpay Test Mode for demonstration and development.

**No real money is moved during the demonstration.**

The payment verification workflow validates the payment using the server-side Razorpay payment details and signature verification before recording the recovery result.

---

#  Merchant Dashboard

The React-based merchant dashboard provides visibility into recovery cases.

The dashboard displays:

- Recovery case
- Payment ID
- Amount at risk
- Recovery status
- AI recommendation
- Priority
- Decision reason
- Recovery activity
- Recovered amount

Example:

```
REC003
Payment: PAY003
Amount at Risk: ₹2,499
Action: RETRY PAYMENT
Priority: NORMAL
Status: RECOVERED
Recovered Amount: ₹2,499
```

The dashboard also allows the merchant to execute appropriate actions such as:

- Execute Recovery
- Send Reminder
- Escalate Case

---

#  MongoDB Data Model

RecoverAI uses MongoDB for persistent storage.

### `payments`

Stores payment information and failure context.

Example fields:

```
payment_id
amount
currency
status
failure_reason
attempt_number
customer_id
```

### `recovery_cases`

Stores recovery decisions and case status.

Example fields:

```
case_id
payment_id
amount_at_risk
status
recommended_action
decision_reason
decision_priority
recovered_amount
```

### `recovery_actions`

Stores actions performed by RecoverAI.

Example:

```
action_id
case_id
action_type
status
result
```

### `audit_logs`

Maintains traceability of recovery operations.

Example events include:

```
RECOVERY_REMINDER_SENT
RECOVERY_ESCALATED
PAYMENT_RECOVERED
```

---

#  Example Recovery Scenarios

## Scenario 1 — Successful Retry

```
Payment: PAY010
Amount: ₹2,499
Failure: temporary_failure
Attempt: 1
```

RecoverAI decides:

```
Action: retry_payment
Priority: normal
```

Then:

```
Razorpay Test Order
        ↓
Test Payment
        ↓
Successful Verification
        ↓
Recovered
```

---

## Scenario 2 — Retry Limit Reached

```
Payment: PAY006
```

If the maximum retry limit has been reached:

```
Action: send_reminder
```

RecoverAI does not continue automatic retries.

---

## Scenario 3 — Multiple Failed Attempts

```
Payment: PAY009
Attempt: 3
```

RecoverAI determines:

```
Action: escalate
Priority: high
```

The case is sent for manual review instead of continuing automatic recovery.

---

#  API Endpoints

The backend is built using FastAPI.

### Recovery Agent

```
POST /recovery-agent/{payment_id}/run
```

Example:

```
POST /recovery-agent/PAY009/run
```

Example response:

```
{
  "agent": "RecoverAI",
  "action": "escalate",
  "priority": "high",
  "reason": "Multiple payment attempts have already failed."
}
```

### Recovery Execution

The recovery workflow creates and manages recovery cases based on the payment context and selected action.



### Reminder

Handles the reminder recovery action.


### Escalation

Handles high-risk or repeated-failure escalation.


---

#  Tech Stack

### Backend

- Python
- FastAPI
- Pydantic

### AI / Decision Layer

- RecoverAI Agent
- Recovery Decision Engine
- Policy Engine
- Rule-based recovery decision logic

### Database

- MongoDB Atlas

### Payment Gateway

- Razorpay Test Mode

### Frontend

- React
- Vite
- JavaScript

### API Testing

- Swagger / OpenAPI

---

#  Security

RecoverAI follows secure payment-processing practices.

- Razorpay secret keys are stored in environment variables.
- Secrets are not hardcoded in source code.
- Razorpay payment verification is performed server-side.
- Test Mode is used for development and demonstration.
- Recovery actions are recorded for auditability.
- Automatic recovery is bounded by policy.

### Environment Variables

Create a `.env` file:

```
MONGODB_URI=your_mongodb_connection_string

RAZORPAY_KEY_ID=rzp_test_your_key
RAZORPAY_KEY_SECRET=your_secret_key
```

**Never commit `.env` or secret credentials to GitHub.**

Add:

```
.env
```

to `.gitignore`.

---

#  Installation & Setup

## 1. Clone the Repository

```
git clone https://github.com/YOUR_USERNAME/recoverai-revenue-recovery-agent.git
cd recoverai-revenue-recovery-agent
```

Replace `YOUR_USERNAME` with your GitHub username.

---

## 2. Create Virtual Environment

```
python -m venv .venv
```

### Windows

```
.venv\Scripts\activate
```

---

## 3. Install Backend Dependencies

```
pip install -r requirements.txt
```

---

## 4. Configure Environment Variables

Create:

```
.env
```

Add your MongoDB and Razorpay Test Mode credentials:

```
MONGODB_URI=your_mongodb_uri
RAZORPAY_KEY_ID=rzp_test_xxxxx
RAZORPAY_KEY_SECRET=xxxxx
```

---

## 5. Start FastAPI

```
uvicorn app.main:app --reload
```

Backend:

```
http://127.0.0.1:8000
```

Swagger:

```
http://127.0.0.1:8000/docs
```

---

#  Frontend Setup

Open another terminal:

```
cd frontend
npm install
npm run dev
```

The Vite development server will provide the local dashboard URL.

Open the displayed URL in your browser.


---

###  Demonstration Cases

The project demonstrates three important recovery scenarios:

###  Retry

```
Temporary Payment Failure
        ↓
RecoverAI
        ↓
Retry Payment
        ↓
Razorpay Test Mode
        ↓
Successful Recovery
```

###  Reminder

```
Retry Limit Reached
        ↓
RecoverAI
        ↓
Send Reminder
        ↓
Action Recorded
```

###  Escalation

```
Multiple Failed Attempts
        ↓
RecoverAI
        ↓
High Priority Escalation
        ↓
Manual Review
```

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

## Built for:

**Razorpay AI Buildathon 2026**

**Track 03 — AI Revenue Recovery**

---

##  Core Idea

> **RecoverAI doesn't just identify lost revenue — it decides what should happen next and acts on it safely.**

**Detect → Decide → Act → Recover → Record**

