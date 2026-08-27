import { useState } from "react";
import axios from "axios";

function RecoveryAction({
    caseId,
    recommendedAction,
    onActionComplete
}) {

    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState("");


    // =========================================================
    // SEND REMINDER
    // =========================================================

    const sendReminder = async () => {

        try {

            setLoading(true);
            setMessage("");


            const response = await axios.post(
                `http://127.0.0.1:8000/recovery-cases/${caseId}/reminder`
            );


            console.log(
                "Reminder response:",
                response.data
            );


            if (response.data.success) {

                setMessage(
                    "Payment reminder sent successfully."
                );


                if (onActionComplete) {

                    await onActionComplete();

                }

            } else {

                setMessage(
                    response.data.message ||
                    "Unable to send payment reminder."
                );

            }

        } catch (error) {

            console.error(
                "Reminder error:",
                error
            );


            setMessage(
                "Failed to send payment reminder."
            );

        } finally {

            setLoading(false);

        }
    };


    // =========================================================
    // ESCALATE CASE
    // =========================================================

    const escalateCase = async () => {

        try {

            setLoading(true);
            setMessage("");


            const response = await axios.post(
                `http://127.0.0.1:8000/recovery-cases/${caseId}/escalate`
            );


            console.log(
                "Escalation response:",
                response.data
            );


            if (response.data.success) {

                setMessage(
                    "Recovery case escalated successfully."
                );


                if (onActionComplete) {

                    await onActionComplete();

                }

            } else {

                setMessage(
                    response.data.message ||
                    "Unable to escalate recovery case."
                );

            }

        } catch (error) {

            console.error(
                "Escalation error:",
                error
            );


            setMessage(
                "Failed to escalate recovery case."
            );

        } finally {

            setLoading(false);

        }
    };


    // =========================================================
    // RETRY PAYMENT
    // =========================================================

    if (
        recommendedAction === "retry_payment"
    ) {

        return null;

    }


    // =========================================================
    // RECOVERED CASE
    // =========================================================

    if (
        recommendedAction === "recovered"
    ) {

        return (

            <div>

                <p>
                    Payment already recovered.
                </p>

            </div>

        );

    }


    // =========================================================
    // SEND REMINDER
    // =========================================================

    if (
        recommendedAction === "send_reminder"
    ) {

        return (

            <div>

                <button
                    onClick={sendReminder}
                    disabled={loading}
                >

                    {loading
                        ? "Sending..."
                        : "Send Reminder"}

                </button>


                {message && (

                    <p>
                        {message}
                    </p>

                )}

            </div>

        );

    }


    // =========================================================
    // ESCALATE
    // =========================================================

    if (
        recommendedAction === "escalate"
    ) {

        return (

            <div>

                <button
                    onClick={escalateCase}
                    disabled={loading}
                >

                    {loading
                        ? "Escalating..."
                        : "Escalate Case"}

                </button>


                {message && (

                    <p>
                        {message}
                    </p>

                )}

            </div>

        );

    }


    // =========================================================
    // UNKNOWN ACTION
    // =========================================================

    return (

        <p>
            No automated action available.
        </p>

    );
}

export default RecoveryAction;