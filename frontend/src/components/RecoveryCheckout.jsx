import { useState } from "react";
import axios from "axios";
import { prepareRecoveryPayment } from "../services/recoveryApi";

function RecoveryCheckout({
    caseId,
    paymentId,
    amountAtRisk,
    reason,
    onRecoverySuccess
}) {

    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState("");


    // =========================================================
    // EXECUTE RECOVERY
    // =========================================================

    const executeRecovery = async () => {

        try {

            setLoading(true);
            setMessage("");


            // =================================================
            // STEP 1
            // Ask backend to prepare recovery payment
            // =================================================

            const data =
                await prepareRecoveryPayment(caseId);


            console.log(
                "Recovery preparation response:",
                data
            );


            // =================================================
            // STEP 2
            // Check backend decision
            // =================================================

            if (!data.success) {

                setMessage(
                    data.message ||
                    "Recovery cannot be started."
                );

                return;
            }


            // =================================================
            // STEP 3
            // Configure Razorpay Checkout
            // =================================================

            const options = {

                // -------------------------------------------------
                // Razorpay Key
                // -------------------------------------------------

                key:
                    data.razorpay_key_id,


                // -------------------------------------------------
                // Amount
                // Razorpay expects amount in paise
                // -------------------------------------------------

                amount:
                    data.amount,


                // -------------------------------------------------
                // Currency
                // -------------------------------------------------

                currency:
                    data.currency,


                // -------------------------------------------------
                // RecoverAI Information
                // -------------------------------------------------

                name:
                    "RecoverAI",

                description:
                    "Revenue Recovery Payment",

                order_id:
                    data.razorpay_order_id,


                // =================================================
                // STEP 4
                // SUCCESSFUL PAYMENT
                // =================================================

                handler:
                    async function (response) {

                        try {

                            console.log(
                                "Razorpay Payment Response:",
                                response
                            );


                            setMessage(
                                "Payment received. Verifying payment..."
                            );


                            // =================================================
                            // STEP 5
                            // Send Razorpay response to backend
                            // =================================================

                            const verificationResponse =
                                await axios.post(
                                    "http://127.0.0.1:8000/payments/razorpay/verify",
                                    null,
                                    {
                                        params: {

                                            razorpay_order_id:
                                                response
                                                    .razorpay_order_id,

                                            razorpay_payment_id:
                                                response
                                                    .razorpay_payment_id,

                                            razorpay_signature:
                                                response
                                                    .razorpay_signature
                                        }
                                    }
                                );


                            console.log(
                                "Verification Response:",
                                verificationResponse.data
                            );


                            // =================================================
                            // STEP 6
                            // Check verification result
                            // =================================================

                            if (
                                verificationResponse
                                    .data
                                    .success
                            ) {

                                const recoveredAmount =
                                    verificationResponse
                                        .data
                                        .recovered_amount;


                                setMessage(
                                    `Payment verified successfully! ₹${recoveredAmount} recovered.`
                                );


                                // =================================================
                                // STEP 7
                                // Refresh Dashboard
                                // =================================================

                                if (
                                    onRecoverySuccess
                                ) {

                                    await onRecoverySuccess();
                                }


                            } else {

                                setMessage(
                                    verificationResponse
                                        .data
                                        .message ||
                                    "Payment verification failed."
                                );
                            }


                        } catch (error) {

                            console.error(
                                "Payment verification error:",
                                error
                            );


                            setMessage(
                                "Payment received, but verification failed."
                            );
                        }
                    },


                // =================================================
                // CUSTOMER INFORMATION
                // =================================================

                prefill: {

                    name:
                        "Rahul Sharma",

                    email:
                        "rahul@example.com",

                    contact:
                        "+919876543210"
                },


                // =================================================
                // PAYMENT METHOD CONFIGURATION
                // =================================================
                //
                // UPI has been removed temporarily because the
                // current Razorpay Test Checkout returned:
                //
                // "No appropriate payment method found."
                //
                // We will use Cards / Netbanking / Wallet for
                // the recovery-flow demonstration.
                //
                // =================================================

                config: {

                    display: {

                        blocks: {

                            recoverai_payment: {

                                name:
                                    "Payment Methods",

                                instruments: [

                                    // -----------------------------------------
                                    // Card
                                    // -----------------------------------------

                                    {
                                        method:
                                            "card"
                                    },

                                    // -----------------------------------------
                                    // Netbanking
                                    // -----------------------------------------

                                    {
                                        method:
                                            "netbanking"
                                    },

                                    // -----------------------------------------
                                    // Wallet
                                    // -----------------------------------------

                                    {
                                        method:
                                            "wallet"
                                    }

                                ]

                            }

                        },


                        // -------------------------------------------------
                        // Payment method order
                        // -------------------------------------------------

                        sequence: [

                            "block.recoverai_payment"

                        ],


                        // -------------------------------------------------
                        // Do not add Razorpay's default blocks separately
                        // -------------------------------------------------

                        preferences: {

                            show_default_blocks:
                                false

                        }

                    }

                },


                // =================================================
                // RAZORPAY THEME
                // =================================================

                theme: {

                    color:
                        "#3399cc"
                }

            };


            // =================================================
            // STEP 8
            // Create Razorpay instance
            // =================================================

            const razorpay =
                new window.Razorpay(
                    options
                );


            // =================================================
            // STEP 9
            // HANDLE FAILED PAYMENT
            // =================================================

            razorpay.on(
                "payment.failed",
                function (response) {

                    console.log(
                        "Razorpay Payment Failed:",
                        response
                    );


                    if (
                        response &&
                        response.error
                    ) {

                        console.error(
                            "Payment Failure Details:",
                            response.error
                        );

                    }


                    setMessage(
                        "Payment failed. No revenue was recovered."
                    );

                }
            );


            // =================================================
            // STEP 10
            // OPEN RAZORPAY CHECKOUT
            // =================================================

            razorpay.open();


        } catch (error) {

            console.error(
                "Recovery execution error:",
                error
            );


            setMessage(
                "Unable to start recovery payment."
            );


        } finally {

            setLoading(false);
        }
    };


    // =========================================================
    // UI
    // =========================================================

    return (

        <div>

            <h2>
                Revenue Recovery
            </h2>


            <p>
                Payment ID:{" "}
                {paymentId}
            </p>


            <p>
                Amount at Risk: ₹
                {Number(
                    amountAtRisk || 0
                ).toLocaleString("en-IN")}
            </p>


            <p>
                Reason:{" "}
                {reason}
            </p>


            <button
                onClick={
                    executeRecovery
                }
                disabled={
                    loading
                }
            >

                {loading
                    ? "Preparing..."
                    : "Execute Recovery"}

            </button>


            {message && (

                <p>
                    {message}
                </p>

            )}

        </div>
    );
}

export default RecoveryCheckout;