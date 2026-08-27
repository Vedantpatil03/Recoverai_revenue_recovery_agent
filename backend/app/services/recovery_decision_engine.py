from app.services.policy_engine import check_payment_retry_policy


def decide_recovery_action(
    merchant_id: str,
    amount_at_risk: float,
    failure_reason: str,
    attempt_number: int
):
    """
    Decide the most appropriate recovery action
    for a failed payment.
    """

    # =========================================================
    # 1. Normalize input
    # =========================================================

    failure_reason = (
        failure_reason or ""
    ).lower().strip()

    # =========================================================
    # 2. Permanent failure
    # =========================================================

    permanent_failures = [
        "invalid_account",
        "account_closed",
        "invalid_card",
        "permanent_failure",
        "card_expired"
    ]

    if failure_reason in permanent_failures:

        return {
            "action": "send_reminder",
            "reason": (
                "Payment failure appears permanent; "
                "automatic retry is not recommended."
            ),
            "priority": "normal"
        }

    # =========================================================
    # 3. Maximum retry attempts
    #
    # IMPORTANT:
    # This check comes BEFORE merchant retry policy.
    # =========================================================

    if attempt_number >= 3:

        return {
            "action": "escalate",
            "reason": (
                "Multiple payment attempts have already failed."
            ),
            "priority": "high"
        }

    # =========================================================
    # 4. High-value recovery
    # =========================================================

    if amount_at_risk >= 50000:

        return {
            "action": "escalate",
            "reason": (
                "Amount at risk is high and requires "
                "additional review."
            ),
            "priority": "high"
        }

    # =========================================================
    # 5. Check merchant retry policy
    # =========================================================

    policy_result = check_payment_retry_policy(
        merchant_id=merchant_id,
        attempt_number=attempt_number
    )

    if not policy_result["allowed"]:

        return {
            "action": "send_reminder",
            "reason": policy_result["reason"],
            "priority": "normal"
        }

    # =========================================================
    # 6. Temporary failure
    # =========================================================

    temporary_failures = [
        "temporary_failure",
        "timeout",
        "network_error",
        "bank_timeout",
        "technical_failure"
    ]

    if failure_reason in temporary_failures:

        return {
            "action": "retry_payment",
            "reason": (
                "Payment failure appears temporary and "
                "retry policy allows another attempt."
            ),
            "priority": "normal"
        }

    # =========================================================
    # 7. Default decision
    # =========================================================

    return {
        "action": "send_reminder",
        "reason": (
            "Failure reason is not suitable for "
            "automatic payment retry."
        ),
        "priority": "normal"
    }