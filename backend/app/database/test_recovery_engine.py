from app.services.recovery_engine import analyze_failed_payment


result = analyze_failed_payment("PAY001")

print(result)