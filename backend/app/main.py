from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import db
from app.services.razorpay_verification import verify_razorpay_payment

from app.models.merchant import Merchant
from app.models.customer import Customer
from app.models.transaction import Transaction
from app.models.payment import Payment
from app.models.recovery_case import RecoveryCase
from app.models.recovery_action import RecoveryAction
from app.models.policy import Policy
from app.models.audit_log import AuditLog

from app.services.merchant_service import create_merchant
from app.services.customer_service import create_customer
from app.services.transaction_service import create_transaction
from app.services.payment_service import create_payment
from app.services.recovery_case_service import create_recovery_case
from app.services.recovery_action_service import create_recovery_action
from app.services.policy_service import create_policy
from app.services.audit_service import create_audit_log
from app.services.reminder_service import send_recovery_reminder
from app.services.escalation_service import escalate_recovery_case

from app.services.recovery_execution import prepare_recovery_payment
from app.agents.recovery_agent import run_recovery_agent

from app.database.connection import db


# ============================================================
# FastAPI Application
# ============================================================

app = FastAPI(
    title="RecoverAI",
    description="AI-Powered Revenue Recovery Platform",
    version="1.0.0"
)


# ============================================================
# CORS Configuration
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# Basic Routes
# ============================================================

@app.get("/")
def root():
    return {
        "message": "RecoverAI API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# ============================================================
# Merchant
# ============================================================

@app.post("/merchants")
def add_merchant(merchant: Merchant):
    return create_merchant(
        merchant.model_dump()
    )


# ============================================================
# Customer
# ============================================================

@app.post("/customers")
def add_customer(customer: Customer):
    return create_customer(
        customer.model_dump()
    )


# ============================================================
# Transaction
# ============================================================

@app.post("/transactions")
def add_transaction(transaction: Transaction):
    return create_transaction(
        transaction.model_dump()
    )


# ============================================================
# Payment
# ============================================================

@app.post("/payments")
def add_payment(payment: Payment):
    return create_payment(
        payment.model_dump()
    )


# ============================================================
# Recovery Case - CREATE
# ============================================================

@app.post("/recovery-cases")
def add_recovery_case(case: RecoveryCase):
    return create_recovery_case(
        case.model_dump()
    )


# ============================================================
# Recovery Case - GET ALL
# ============================================================

@app.get("/recovery-cases")
def get_recovery_cases():

    cases = list(
        db.recovery_cases.find(
            {},
            {
                "_id": 0
            }
        )
    )

    return {
        "success": True,
        "count": len(cases),
        "cases": cases
    }


# ============================================================
# Recovery Case - GET ONE
# ============================================================

@app.get("/recovery-cases/{case_id}")
def get_recovery_case(case_id: str):

    case = db.recovery_cases.find_one(
        {
            "case_id": case_id
        },
        {
            "_id": 0
        }
    )

    if not case:
        return {
            "success": False,
            "message": "Recovery case not found"
        }

    return {
        "success": True,
        "case": case
    }


# ============================================================
# Recovery Action
# ============================================================

@app.post("/recovery-actions")
def add_recovery_action(action: RecoveryAction):
    return create_recovery_action(
        action.model_dump()
    )


# ============================================================
# Policy
# ============================================================

@app.post("/policies")
def add_policy(policy: Policy):
    return create_policy(
        policy.model_dump()
    )


# ============================================================
# Audit Log
# ============================================================

@app.post("/audit-logs")
def add_audit_log(log: AuditLog):
    return create_audit_log(
        log.model_dump()
    )


# ============================================================
# Recovery Execution
# ============================================================

@app.post("/recovery-cases/{case_id}/execute")
def execute_recovery(case_id: str):

    return prepare_recovery_payment(
        case_id
    )


# ============================================================
# Razorpay Payment Verification
# ============================================================

@app.post("/payments/razorpay/verify")
def verify_payment(
    razorpay_order_id: str,
    razorpay_payment_id: str,
    razorpay_signature: str
):

    return verify_razorpay_payment(
        razorpay_order_id=razorpay_order_id,
        razorpay_payment_id=razorpay_payment_id,
        razorpay_signature=razorpay_signature
    )

# ============================================================
# Send Recovery Reminder
# ============================================================

@app.post("/recovery-cases/{case_id}/reminder")
def send_reminder(case_id: str):

    return send_recovery_reminder(
        case_id
    )


# ============================================================
# Escalate Recovery Case
# ============================================================

@app.post("/recovery-cases/{case_id}/escalate")
def escalate_case(case_id: str):

    return escalate_recovery_case(
        case_id
    )
# ============================================================
# Recovery Activity / Audit History
# ============================================================

@app.get("/recovery-cases/{case_id}/activity")
def get_recovery_activity(case_id: str):

    logs = list(
        db.audit_logs.find(
            {
                "case_id": case_id
            },
            {
                "_id": 0
            }
        ).sort(
            "_id",
            -1
        )
    )

    return {
        "success": True,
        "case_id": case_id,
        "activities": logs

    }

# ============================================================
# RecoverAI Agent
# ============================================================

@app.post("/recovery-agent/{payment_id}/run")
def run_recovery_agent_endpoint(payment_id: str):

    return run_recovery_agent(
        payment_id
    )