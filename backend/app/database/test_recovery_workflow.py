from app.services.recovery_workflow import process_failed_payment


result = process_failed_payment("PAY001")

print(result)