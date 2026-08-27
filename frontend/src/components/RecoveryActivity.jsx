import { useEffect, useState } from "react";
import axios from "axios";

function RecoveryActivity({ caseId }) {

    const [activities, setActivities] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");


    // =========================================================
    // LOAD ACTIVITY
    // =========================================================

    const loadActivity = async () => {

        try {

            setLoading(true);
            setError("");


            const response = await axios.get(
                `http://127.0.0.1:8000/recovery-cases/${caseId}/activity`
            );


            console.log(
                "Recovery Activity:",
                response.data
            );


            if (response.data.success) {

                setActivities(
                    response.data.activities || []
                );

            } else {

                setError(
                    "Unable to load recovery activity."
                );

            }

        } catch (error) {

            console.error(
                "Recovery activity error:",
                error
            );


            setError(
                "Unable to load recovery activity."
            );

        } finally {

            setLoading(false);

        }

    };


    // =========================================================
    // LOAD WHEN CASE CHANGES
    // =========================================================

    useEffect(() => {

        if (caseId) {

            loadActivity();

        }

    }, [caseId]);


    // =========================================================
    // EVENT LABEL
    // =========================================================

    const getEventLabel = (eventType) => {

        switch (eventType) {

            case "RECOVERY_SUCCESS":

                return "Payment Recovered";


            case "RECOVERY_REMINDER_SENT":

                return "Reminder Sent";


            case "RECOVERY_ESCALATED":

                return "Case Escalated";


            default:

                return eventType
                    ?.replaceAll("_", " ")
                    ?.toLowerCase()
                    ?.replace(
                        /\b\w/g,
                        char => char.toUpperCase()
                    ) ||
                    "Recovery Activity";

        }

    };


    // =========================================================
    // EVENT ICON
    // =========================================================

    const getEventIcon = (eventType) => {

        switch (eventType) {

            case "RECOVERY_SUCCESS":

                return "✓";


            case "RECOVERY_REMINDER_SENT":

                return "↗";


            case "RECOVERY_ESCALATED":

                return "!";


            default:

                return "•";

        }

    };


    // =========================================================
    // LOADING
    // =========================================================

    if (loading) {

        return (

            <div style={styles.container}>

                <h3 style={styles.title}>
                    Recovery Activity
                </h3>

                <p>
                    Loading activity...
                </p>

            </div>

        );

    }


    // =========================================================
    // ERROR
    // =========================================================

    if (error) {

        return (

            <div style={styles.container}>

                <h3 style={styles.title}>
                    Recovery Activity
                </h3>

                <p style={styles.error}>
                    {error}
                </p>

            </div>

        );

    }


    // =========================================================
    // EMPTY
    // =========================================================

    if (activities.length === 0) {

        return (

            <div style={styles.container}>

                <h3 style={styles.title}>
                    Recovery Activity
                </h3>

                <p style={styles.empty}>
                    No activity recorded yet.
                </p>

            </div>

        );

    }


    // =========================================================
    // ACTIVITY UI
    // =========================================================

    return (

        <div style={styles.container}>

            <h3 style={styles.title}>
                Recovery Activity
            </h3>


            <div style={styles.timeline}>

                {activities.map(
                    (activity, index) => (

                        <div
                            key={
                                activity.action_id ||
                                `${activity.event_type}-${index}`
                            }
                            style={styles.activity}
                        >

                            {/* Timeline icon */}

                            <div
                                style={
                                    styles.icon
                                }
                            >

                                {
                                    getEventIcon(
                                        activity.event_type
                                    )
                                }

                            </div>


                            {/* Activity content */}

                            <div
                                style={
                                    styles.content
                                }
                            >

                                <strong
                                    style={
                                        styles.eventTitle
                                    }
                                >

                                    {
                                        getEventLabel(
                                            activity.event_type
                                        )
                                    }

                                </strong>


                                {activity.message && (

                                    <p
                                        style={
                                            styles.message
                                        }
                                    >

                                        {
                                            activity.message
                                        }

                                    </p>

                                )}


                                {activity.action_id && (

                                    <p
                                        style={
                                            styles.metadata
                                        }
                                    >

                                        Action ID:{" "}

                                        <strong>
                                            {
                                                activity.action_id
                                            }
                                        </strong>

                                    </p>

                                )}


                                {activity.amount !==
                                    undefined && (

                                    <p
                                        style={
                                            styles.metadata
                                        }
                                    >

                                        Amount: ₹
                                        {Number(
                                            activity.amount
                                        ).toLocaleString(
                                            "en-IN"
                                        )}

                                    </p>

                                )}


                                {activity.priority && (

                                    <p
                                        style={
                                            styles.metadata
                                        }
                                    >

                                        Priority:{" "}

                                        {
                                            activity.priority
                                                .toUpperCase()
                                        }

                                    </p>

                                )}


                                <p
                                    style={
                                        styles.result
                                    }
                                >

                                    Result:{" "}

                                    {
                                        (
                                            activity.result ||
                                            "completed"
                                        ).toUpperCase()
                                    }

                                </p>

                            </div>

                        </div>

                    )
                )}

            </div>

        </div>

    );

}


// =============================================================
// STYLES
// =============================================================

const styles = {

    container: {

        marginTop: "25px",

        padding: "22px",

        backgroundColor: "#ffffff",

        border:
            "1px solid #e5e7eb",

        borderRadius: "10px"

    },


    title: {

        marginTop: 0,

        marginBottom: "20px",

        fontSize: "18px",

        color: "#111827"

    },


    timeline: {

        display: "flex",

        flexDirection: "column",

        gap: "18px"

    },


    activity: {

        display: "flex",

        gap: "14px",

        alignItems: "flex-start"

    },


    icon: {

        minWidth: "30px",

        height: "30px",

        borderRadius: "50%",

        backgroundColor: "#e0f2fe",

        color: "#0369a1",

        display: "flex",

        alignItems: "center",

        justifyContent: "center",

        fontWeight: "bold"

    },


    content: {

        flex: 1

    },


    eventTitle: {

        display: "block",

        color: "#111827",

        fontSize: "14px"

    },


    message: {

        margin:
            "5px 0",

        color: "#4b5563",

        fontSize: "13px"

    },


    metadata: {

        margin:
            "4px 0",

        color: "#6b7280",

        fontSize: "12px"

    },


    result: {

        margin:
            "5px 0 0",

        color: "#166534",

        fontSize: "11px",

        fontWeight: "bold"

    },


    error: {

        color: "#b91c1c"

    },


    empty: {

        color: "#6b7280",

        fontSize: "13px"

    }

};


export default RecoveryActivity;