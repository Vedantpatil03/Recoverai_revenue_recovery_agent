import { useEffect, useState } from "react";
import axios from "axios";

import RecoveryCheckout from "./RecoveryCheckout";
import RecoveryAction from "./RecoveryAction";
import RecoveryActivity from "./RecoveryActivity";


function Dashboard() {

    const [cases, setCases] = useState([]);
    const [selectedCase, setSelectedCase] = useState(null);

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");


    // =========================================================
    // LOAD RECOVERY CASES
    // =========================================================

    const loadRecoveryCases = async () => {

        try {

            setLoading(true);
            setError("");


            const response = await axios.get(
                "http://127.0.0.1:8000/recovery-cases"
            );


            console.log(
                "Recovery Cases:",
                response.data
            );


            if (response.data.success) {

                setCases(
                    response.data.cases || []
                );

            } else {

                setError(
                    "Unable to load recovery cases."
                );

            }

        } catch (error) {

            console.error(
                "Recovery cases error:",
                error
            );


            setError(
                "Unable to connect to RecoverAI backend."
            );

        } finally {

            setLoading(false);

        }

    };


    // =========================================================
    // LOAD CASES WHEN DASHBOARD OPENS
    // =========================================================

    useEffect(() => {

        loadRecoveryCases();

    }, []);


    // =========================================================
    // DASHBOARD METRICS
    // =========================================================

    const totalCases = cases.length;


    const totalAtRisk = cases.reduce(
        (total, recoveryCase) => {

            return (
                total +
                Number(
                    recoveryCase.amount_at_risk || 0
                )
            );

        },
        0
    );


    const totalRecovered = cases.reduce(
        (total, recoveryCase) => {

            return (
                total +
                Number(
                    recoveryCase.recovered_amount || 0
                )
            );

        },
        0
    );


    const recoveryRate =
        totalAtRisk > 0
            ? (
                (totalRecovered / totalAtRisk) *
                100
            ).toFixed(2)
            : "0.00";


    // =========================================================
    // STATUS COUNTS
    // =========================================================

    const recoveredCases = cases.filter(
        (recoveryCase) =>
            recoveryCase.status === "recovered"
    ).length;


    const pendingCases = cases.filter(
        (recoveryCase) =>
            recoveryCase.status !== "recovered"
    ).length;


    // =========================================================
    // DECISION COUNTS
    // =========================================================

    const retryCases = cases.filter(
        (recoveryCase) =>
            recoveryCase.recommended_action ===
            "retry_payment"
    ).length;


    const reminderCases = cases.filter(
        (recoveryCase) =>
            recoveryCase.recommended_action ===
            "send_reminder"
    ).length;


    const escalationCases = cases.filter(
        (recoveryCase) =>
            recoveryCase.recommended_action ===
            "escalate"
    ).length;


    // =========================================================
    // OPEN CASE
    // =========================================================

    const openCase = (recoveryCase) => {

        setSelectedCase(
            recoveryCase
        );

    };


    // =========================================================
    // CLOSE CASE
    // =========================================================

    const closeCase = async () => {

        setSelectedCase(null);

        await loadRecoveryCases();

    };


    // =========================================================
    // ACTION DISPLAY
    // =========================================================

    const getActionLabel = (action) => {

        switch (action) {

            case "retry_payment":

                return "RETRY PAYMENT";


            case "send_reminder":

                return "SEND REMINDER";


            case "escalate":

                return "ESCALATE";


            default:

                return action || "UNKNOWN";

        }

    };


    // =========================================================
    // ACTION STYLE
    // =========================================================

    const getActionStyle = (action) => {

        switch (action) {

            case "retry_payment":

                return {
                    ...styles.actionBadge,
                    ...styles.retryBadge
                };


            case "send_reminder":

                return {
                    ...styles.actionBadge,
                    ...styles.reminderBadge
                };


            case "escalate":

                return {
                    ...styles.actionBadge,
                    ...styles.escalateBadge
                };


            default:

                return {
                    ...styles.actionBadge
                };

        }

    };


    // =========================================================
    // STATUS LABEL
    // =========================================================

    const getStatusLabel = (status) => {

        if (status === "recovered") {

            return "RECOVERED";

        }


        if (status === "action_required") {

            return "ACTION REQUIRED";

        }


        return (
            status || "UNKNOWN"
        ).toUpperCase();

    };


    // =========================================================
    // STATUS STYLE
    // =========================================================

    const getStatusStyle = (status) => {

        if (status === "recovered") {

            return {
                ...styles.statusBadge,
                ...styles.recoveredBadge
            };

        }


        if (status === "action_required") {

            return {
                ...styles.statusBadge,
                ...styles.pendingBadge
            };

        }


        return {
            ...styles.statusBadge
        };

    };


    // =========================================================
    // PRIORITY STYLE
    // =========================================================

    const getPriorityStyle = (priority) => {

        if (priority === "high") {

            return {
                ...styles.priorityBadge,
                ...styles.highPriority
            };

        }


        return {
            ...styles.priorityBadge,
            ...styles.normalPriority
        };

    };


    // =========================================================
    // LOADING
    // =========================================================

    if (loading) {

        return (

            <div style={styles.page}>

                <h1 style={styles.title}>
                    RecoverAI
                </h1>

                <p>
                    Loading recovery cases...
                </p>

            </div>

        );

    }


    // =========================================================
    // SELECTED CASE
    // =========================================================

    if (selectedCase) {

        return (

            <div style={styles.page}>

                <button
                    onClick={closeCase}
                    style={styles.backButton}
                >

                    ← Back to Dashboard

                </button>


                <div style={styles.caseDetails}>

                    {/* =================================================
                        CASE HEADER
                    ================================================= */}

                    <div style={styles.caseHeader}>

                        <div>

                            <h1 style={styles.title}>
                                Recovery Case
                            </h1>

                            <p style={styles.caseId}>
                                {selectedCase.case_id}
                            </p>

                        </div>


                        <span
                            style={
                                getStatusStyle(
                                    selectedCase.status
                                )
                            }
                        >

                            ●{" "}

                            {
                                getStatusLabel(
                                    selectedCase.status
                                )
                            }

                        </span>

                    </div>


                    {/* =================================================
                        PAYMENT ID
                    ================================================= */}

                    <div style={styles.detailRow}>

                        <strong>
                            Payment ID
                        </strong>

                        <span>
                            {selectedCase.source_id}
                        </span>

                    </div>


                    {/* =================================================
                        AMOUNT
                    ================================================= */}

                    <div style={styles.detailRow}>

                        <strong>
                            Amount at Risk
                        </strong>

                        <span>

                            ₹
                            {Number(
                                selectedCase.amount_at_risk || 0
                            ).toLocaleString("en-IN")}

                        </span>

                    </div>


                    {/* =================================================
                        STATUS
                    ================================================= */}

                    <div style={styles.detailRow}>

                        <strong>
                            Status
                        </strong>

                        <span
                            style={
                                getStatusStyle(
                                    selectedCase.status
                                )
                            }
                        >

                            ●{" "}

                            {
                                getStatusLabel(
                                    selectedCase.status
                                )
                            }

                        </span>

                    </div>


                    {/* =================================================
                        AI RECOMMENDATION
                    ================================================= */}

                    <div style={styles.detailRow}>

                        <strong>
                            AI Recommendation
                        </strong>

                        <span
                            style={
                                getActionStyle(
                                    selectedCase.recommended_action
                                )
                            }
                        >

                            {
                                getActionLabel(
                                    selectedCase.recommended_action
                                )
                            }

                        </span>

                    </div>


                    {/* =================================================
                        PRIORITY
                    ================================================= */}

                    <div style={styles.detailRow}>

                        <strong>
                            Priority
                        </strong>

                        <span
                            style={
                                getPriorityStyle(
                                    selectedCase.decision_priority
                                )
                            }
                        >

                            {
                                (
                                    selectedCase.decision_priority ||
                                    "normal"
                                ).toUpperCase()
                            }

                        </span>

                    </div>


                    {/* =================================================
                        DECISION REASON
                    ================================================= */}

                    <div style={styles.reasonBox}>

                        <strong>
                            Decision Reason
                        </strong>

                        <p>

                            {
                                selectedCase.decision_reason ||
                                "No decision reason available."
                            }

                        </p>

                    </div>
                     {/* =================================================
    RECOVERY ACTIVITY
================================================= */}

<RecoveryActivity
    caseId={selectedCase.case_id}
/>


                    {/* =================================================
                        RECOVERY PAYMENT
                        Only for retry_payment
                    ================================================= */}

                    {selectedCase.recommended_action ===
                        "retry_payment" &&
                        selectedCase.status !== "recovered" && (

                        <div style={styles.checkoutBox}>

                            <RecoveryCheckout

                                caseId={
                                    selectedCase.case_id
                                }

                                paymentId={
                                    selectedCase.source_id
                                }

                                amountAtRisk={
                                    selectedCase.amount_at_risk
                                }

                                reason={
                                    selectedCase.decision_reason ||
                                    "Payment recovery required"
                                }

                                onRecoverySuccess={
                                    async () => {

                                        // Reload MongoDB data
                                        await loadRecoveryCases();

                                        // Close case details
                                        setSelectedCase(null);

                                    }
                                }

                            />

                        </div>

                    )}


                    {/* =================================================
                        NON-RETRY ACTIONS
                        Reminder / Escalation
                    ================================================= */}

                    {selectedCase.recommended_action !==
                        "retry_payment" &&
                        selectedCase.status !== "recovered" && (

                        <div style={styles.infoBox}>

                            <strong>
                                Recommended Action
                            </strong>


                            <p>

                                RecoverAI recommends:

                                {" "}

                                <span
                                    style={
                                        getActionStyle(
                                            selectedCase
                                                .recommended_action
                                        )
                                    }
                                >

                                    {
                                        getActionLabel(
                                            selectedCase
                                                .recommended_action
                                        )
                                    }

                                </span>

                            </p>


                            {/* =================================================
                                DYNAMIC ACTION
                            ================================================= */}

                            <RecoveryAction

                                caseId={
                                    selectedCase.case_id
                                }

                                recommendedAction={
                                    selectedCase.recommended_action
                                }

                                onActionComplete={
                                    async () => {

                                        // Reload MongoDB data
                                        await loadRecoveryCases();

                                        // Close case details
                                        setSelectedCase(null);

                                    }
                                }

                            />

                        </div>

                    )}


                    {/* =================================================
                        RECOVERED CASE
                    ================================================= */}

                    {selectedCase.status === "recovered" && (

                        <div style={styles.successBox}>

                            <strong>
                                Payment Recovered
                            </strong>

                            <p>
                                This recovery case has already
                                been successfully recovered.
                            </p>

                            <p>

                                Recovered Amount: ₹
                                {Number(
                                    selectedCase.recovered_amount || 0
                                ).toLocaleString("en-IN")}

                            </p>

                        </div>

                    )}

                </div>

            </div>

        );

    }


    // =========================================================
    // MAIN DASHBOARD
    // =========================================================

    return (

        <div style={styles.page}>

            {/* =================================================
                HEADER
            ================================================= */}

            <div style={styles.header}>

                <div>

                    <h1 style={styles.title}>
                        RecoverAI
                    </h1>

                    <p style={styles.subtitle}>
                        AI-Powered Revenue Recovery Platform
                    </p>

                </div>


                <button
                    onClick={loadRecoveryCases}
                    style={styles.refreshButton}
                >

                    ↻ Refresh

                </button>

            </div>


            {/* =================================================
                MAIN METRICS
            ================================================= */}

            <div style={styles.statsContainer}>

                <div style={styles.statCard}>

                    <p style={styles.statLabel}>
                        Total Amount at Risk
                    </p>

                    <h2 style={styles.statValue}>

                        ₹
                        {totalAtRisk.toLocaleString(
                            "en-IN"
                        )}

                    </h2>

                </div>


                <div style={styles.statCard}>

                    <p style={styles.statLabel}>
                        Total Recovered
                    </p>

                    <h2 style={styles.statValue}>

                        ₹
                        {totalRecovered.toLocaleString(
                            "en-IN"
                        )}

                    </h2>

                </div>


                <div style={styles.statCard}>

                    <p style={styles.statLabel}>
                        Recovery Rate
                    </p>

                    <h2 style={styles.statValue}>
                        {recoveryRate}%
                    </h2>

                </div>


                <div style={styles.statCard}>

                    <p style={styles.statLabel}>
                        Total Cases
                    </p>

                    <h2 style={styles.statValue}>
                        {totalCases}
                    </h2>

                </div>

            </div>


            {/* =================================================
                DECISION SUMMARY
            ================================================= */}

            <div style={styles.summaryContainer}>

                <div style={styles.summaryCard}>

                    <span style={styles.summaryIcon}>
                        ●
                    </span>

                    <div>

                        <p style={styles.summaryLabel}>
                            Recovered Cases
                        </p>

                        <h3>
                            {recoveredCases}
                        </h3>

                    </div>

                </div>


                <div style={styles.summaryCard}>

                    <span style={styles.summaryIcon}>
                        ●
                    </span>

                    <div>

                        <p style={styles.summaryLabel}>
                            Pending Cases
                        </p>

                        <h3>
                            {pendingCases}
                        </h3>

                    </div>

                </div>


                <div style={styles.summaryCard}>

                    <span style={styles.summaryIcon}>
                        ↻
                    </span>

                    <div>

                        <p style={styles.summaryLabel}>
                            Retry Payment
                        </p>

                        <h3>
                            {retryCases}
                        </h3>

                    </div>

                </div>


                <div style={styles.summaryCard}>

                    <span style={styles.summaryIcon}>
                        !
                    </span>

                    <div>

                        <p style={styles.summaryLabel}>
                            Send Reminder
                        </p>

                        <h3>
                            {reminderCases}
                        </h3>

                    </div>

                </div>


                <div style={styles.summaryCard}>

                    <span style={styles.summaryIcon}>
                        !
                    </span>

                    <div>

                        <p style={styles.summaryLabel}>
                            Escalated
                        </p>

                        <h3>
                            {escalationCases}
                        </h3>

                    </div>

                </div>

            </div>


            {/* =================================================
                ERROR
            ================================================= */}

            {error && (

                <div style={styles.errorBox}>
                    {error}
                </div>

            )}


            {/* =================================================
                RECOVERY CASES
            ================================================= */}

            <div style={styles.section}>

                <div style={styles.sectionHeader}>

                    <div>

                        <h2 style={styles.sectionTitle}>
                            Recovery Cases
                        </h2>

                        <p style={styles.sectionSubtitle}>
                            AI-driven payment recovery decisions
                        </p>

                    </div>


                    <span style={styles.caseCount}>
                        {totalCases} cases
                    </span>

                </div>


                {cases.length === 0 ? (

                    <div style={styles.emptyBox}>

                        No recovery cases found.

                    </div>

                ) : (

                    <div style={styles.caseList}>

                        {cases.map(
                            (recoveryCase) => (

                                <div
                                    key={
                                        recoveryCase.case_id
                                    }
                                    style={
                                        styles.caseCard
                                    }
                                >

                                    {/* =================================================
                                        CASE INFORMATION
                                    ================================================= */}

                                    <div
                                        style={
                                            styles.caseMain
                                        }
                                    >

                                        <div
                                            style={
                                                styles.caseTitleRow
                                            }
                                        >

                                            <h3
                                                style={
                                                    styles.caseTitle
                                                }
                                            >

                                                {
                                                    recoveryCase
                                                        .case_id
                                                }

                                            </h3>


                                            <span
                                                style={
                                                    getStatusStyle(
                                                        recoveryCase
                                                            .status
                                                    )
                                                }
                                            >

                                                ●{" "}

                                                {
                                                    getStatusLabel(
                                                        recoveryCase
                                                            .status
                                                    )
                                                }

                                            </span>

                                        </div>


                                        <p
                                            style={
                                                styles.paymentText
                                            }
                                        >

                                            Payment:

                                            {" "}

                                            <strong>
                                                {
                                                    recoveryCase
                                                        .source_id
                                                }
                                            </strong>

                                        </p>


                                        <p
                                            style={
                                                styles.amountText
                                            }
                                        >

                                            ₹
                                            {Number(
                                                recoveryCase
                                                    .amount_at_risk ||
                                                0
                                            ).toLocaleString(
                                                "en-IN"
                                            )}

                                        </p>

                                    </div>


                                    {/* =================================================
                                        DECISION INFORMATION
                                    ================================================= */}

                                    <div
                                        style={
                                            styles.decisionArea
                                        }
                                    >

                                        <div
                                            style={
                                                styles.decisionItem
                                            }
                                        >

                                            <span
                                                style={
                                                    styles.decisionLabel
                                                }
                                            >
                                                ACTION
                                            </span>


                                            <span
                                                style={
                                                    getActionStyle(
                                                        recoveryCase
                                                            .recommended_action
                                                    )
                                                }
                                            >

                                                {
                                                    getActionLabel(
                                                        recoveryCase
                                                            .recommended_action
                                                    )
                                                }

                                            </span>

                                        </div>


                                        <div
                                            style={
                                                styles.decisionItem
                                            }
                                        >

                                            <span
                                                style={
                                                    styles.decisionLabel
                                                }
                                            >
                                                PRIORITY
                                            </span>


                                            <span
                                                style={
                                                    getPriorityStyle(
                                                        recoveryCase
                                                            .decision_priority
                                                    )
                                                }
                                            >

                                                {
                                                    (
                                                        recoveryCase
                                                            .decision_priority ||
                                                        "normal"
                                                    ).toUpperCase()
                                                }

                                            </span>

                                        </div>


                                        <button
                                            onClick={() =>
                                                openCase(
                                                    recoveryCase
                                                )
                                            }
                                            style={
                                                styles.viewButton
                                            }
                                        >

                                            View Case →

                                        </button>

                                    </div>

                                </div>

                            )
                        )}

                    </div>

                )}

            </div>

        </div>

    );

}


// =============================================================
// STYLES
// =============================================================

const styles = {

    page: {

        minHeight: "100vh",

        backgroundColor: "#f4f7fb",

        padding: "30px",

        fontFamily:
            "Arial, sans-serif",

        boxSizing: "border-box"

    },


    header: {

        display: "flex",

        justifyContent:
            "space-between",

        alignItems: "center",

        marginBottom: "30px"

    },


    title: {

        margin: 0,

        fontSize: "32px",

        color: "#1f2937"

    },


    subtitle: {

        marginTop: "8px",

        color: "#6b7280",

        fontSize: "14px"

    },


    refreshButton: {

        padding:
            "10px 18px",

        border: "none",

        borderRadius: "8px",

        backgroundColor: "#3399cc",

        color: "white",

        cursor: "pointer",

        fontSize: "14px"

    },


    // =========================================================
    // METRICS
    // =========================================================

    statsContainer: {

        display: "grid",

        gridTemplateColumns:
            "repeat(4, 1fr)",

        gap: "18px",

        marginBottom: "18px"

    },


    statCard: {

        backgroundColor: "white",

        borderRadius: "12px",

        padding: "22px",

        boxShadow:
            "0 2px 8px rgba(0,0,0,0.06)",

        border:
            "1px solid #e5e7eb"

    },


    statLabel: {

        margin: 0,

        color: "#6b7280",

        fontSize: "13px"

    },


    statValue: {

        marginTop: "8px",

        marginBottom: 0,

        fontSize: "27px",

        color: "#111827"

    },


    // =========================================================
    // SUMMARY
    // =========================================================

    summaryContainer: {

        display: "grid",

        gridTemplateColumns:
            "repeat(5, 1fr)",

        gap: "15px",

        marginBottom: "30px"

    },


    summaryCard: {

        display: "flex",

        alignItems: "center",

        gap: "12px",

        backgroundColor: "white",

        borderRadius: "10px",

        padding: "17px",

        boxShadow:
            "0 2px 6px rgba(0,0,0,0.05)",

        border:
            "1px solid #e5e7eb"

    },


    summaryIcon: {

        fontSize: "20px",

        color: "#3399cc",

        fontWeight: "bold"

    },


    summaryLabel: {

        margin: 0,

        color: "#6b7280",

        fontSize: "12px"

    },


    // =========================================================
    // SECTION
    // =========================================================

    section: {

        backgroundColor: "white",

        borderRadius: "12px",

        padding: "25px",

        boxShadow:
            "0 2px 8px rgba(0,0,0,0.06)",

        border:
            "1px solid #e5e7eb"

    },


    sectionHeader: {

        display: "flex",

        justifyContent:
            "space-between",

        alignItems: "center",

        marginBottom: "22px"

    },


    sectionTitle: {

        margin: 0,

        fontSize: "21px",

        color: "#111827"

    },


    sectionSubtitle: {

        margin:
            "5px 0 0",

        color: "#6b7280",

        fontSize: "13px"

    },


    caseCount: {

        padding:
            "6px 12px",

        borderRadius: "20px",

        backgroundColor: "#f3f4f6",

        color: "#4b5563",

        fontSize: "12px"

    },


    // =========================================================
    // CASE CARD
    // =========================================================

    caseList: {

        display: "flex",

        flexDirection: "column",

        gap: "12px"

    },


    caseCard: {

        display: "flex",

        justifyContent:
            "space-between",

        alignItems: "center",

        padding: "20px",

        border:
            "1px solid #e5e7eb",

        borderRadius: "10px",

        backgroundColor: "#ffffff",

        transition:
            "box-shadow 0.2s ease"

    },


    caseMain: {

        flex: 1

    },


    caseTitleRow: {

        display: "flex",

        alignItems: "center",

        gap: "12px",

        marginBottom: "10px"

    },


    caseTitle: {

        margin: 0,

        fontSize: "17px",

        color: "#111827"

    },


    paymentText: {

        margin:
            "5px 0",

        color: "#6b7280",

        fontSize: "13px"

    },


    amountText: {

        margin:
            "8px 0 0",

        fontSize: "16px",

        fontWeight: "bold",

        color: "#111827"

    },


    // =========================================================
    // DECISION AREA
    // =========================================================

    decisionArea: {

        display: "flex",

        alignItems: "center",

        gap: "22px"

    },


    decisionItem: {

        display: "flex",

        flexDirection: "column",

        alignItems: "flex-end",

        gap: "6px"

    },


    decisionLabel: {

        fontSize: "10px",

        color: "#9ca3af",

        fontWeight: "bold",

        letterSpacing: "0.5px"

    },


    // =========================================================
    // ACTION BADGES
    // =========================================================

    actionBadge: {

        display: "inline-block",

        padding:
            "5px 9px",

        borderRadius: "5px",

        fontSize: "10px",

        fontWeight: "bold",

        letterSpacing: "0.3px"

    },


    retryBadge: {

        backgroundColor: "#e0f2fe",

        color: "#0369a1"

    },


    reminderBadge: {

        backgroundColor: "#fef3c7",

        color: "#92400e"

    },


    escalateBadge: {

        backgroundColor: "#fee2e2",

        color: "#991b1b"

    },


    // =========================================================
    // STATUS BADGES
    // =========================================================

    statusBadge: {

        display: "inline-block",

        padding:
            "5px 9px",

        borderRadius: "5px",

        fontSize: "10px",

        fontWeight: "bold"

    },


    recoveredBadge: {

        backgroundColor: "#dcfce7",

        color: "#166534"

    },


    pendingBadge: {

        backgroundColor: "#fef3c7",

        color: "#92400e"

    },


    // =========================================================
    // PRIORITY
    // =========================================================

    priorityBadge: {

        display: "inline-block",

        padding:
            "5px 9px",

        borderRadius: "5px",

        fontSize: "10px",

        fontWeight: "bold"

    },


    normalPriority: {

        backgroundColor: "#f3f4f6",

        color: "#4b5563"

    },


    highPriority: {

        backgroundColor: "#fee2e2",

        color: "#b91c1c"

    },


    // =========================================================
    // BUTTON
    // =========================================================

    viewButton: {

        padding:
            "9px 14px",

        border: "none",

        borderRadius: "7px",

        backgroundColor: "#3399cc",

        color: "white",

        cursor: "pointer",

        fontSize: "12px",

        fontWeight: "bold"

    },


    // =========================================================
    // CASE DETAILS
    // =========================================================

    backButton: {

        marginBottom: "20px",

        padding:
            "9px 15px",

        border:
            "1px solid #d1d5db",

        borderRadius: "7px",

        backgroundColor: "white",

        cursor: "pointer"

    },


    caseDetails: {

        maxWidth: "800px",

        margin: "0 auto",

        backgroundColor: "white",

        padding: "30px",

        borderRadius: "12px",

        boxShadow:
            "0 2px 8px rgba(0,0,0,0.08)"

    },


    caseHeader: {

        display: "flex",

        justifyContent:
            "space-between",

        alignItems: "flex-start",

        marginBottom: "20px"

    },


    caseId: {

        color: "#6b7280",

        marginBottom: "0"

    },


    detailRow: {

        display: "flex",

        justifyContent:
            "space-between",

        alignItems: "center",

        padding:
            "15px 0",

        borderBottom:
            "1px solid #e5e7eb"

    },


    reasonBox: {

        marginTop: "25px",

        padding: "18px",

        backgroundColor: "#f3f6fa",

        borderRadius: "8px"

    },


    checkoutBox: {

        marginTop: "25px",

        padding: "20px",

        border:
            "1px solid #dbeafe",

        borderRadius: "10px",

        backgroundColor: "#f8fbff"

    },


    infoBox: {

        marginTop: "25px",

        padding: "20px",

        backgroundColor: "#fff7ed",

        borderRadius: "10px"

    },


    successBox: {

        marginTop: "25px",

        padding: "20px",

        backgroundColor: "#ecfdf5",

        border:
            "1px solid #bbf7d0",

        borderRadius: "10px",

        color: "#166534"

    },


    errorBox: {

        marginBottom: "20px",

        padding: "15px",

        backgroundColor: "#fee2e2",

        color: "#991b1b",

        borderRadius: "8px"

    },


    emptyBox: {

        padding: "30px",

        textAlign: "center",

        color: "#6b7280"

    }

};


export default Dashboard;