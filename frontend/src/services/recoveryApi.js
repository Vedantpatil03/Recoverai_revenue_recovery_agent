import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:8000";

export const prepareRecoveryPayment = async (caseId) => {
    const response = await axios.post(
        `${API_BASE_URL}/recovery-cases/${caseId}/execute`
    );

    return response.data;
};