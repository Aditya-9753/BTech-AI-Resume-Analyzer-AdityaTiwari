import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const requestAIFeedback = async ({ analysisId, resumeText, analysis, token }) => {
  const payload = {};
  if (analysisId) payload.analysis_id = analysisId;
  if (resumeText) payload.resume_text = resumeText;
  if (analysis) payload.analysis = analysis;

  const authToken = token || localStorage.getItem('token');
  if (!authToken) {
    throw new Error("Authentication token is missing. Please log in again.");
  }

  const { data } = await axios.post(`${API_BASE}/ai/feedback`, payload, {
    headers: {
      Authorization: `Bearer ${authToken}`,
      'Content-Type': 'application/json',
    },
  });

  return data;
};

export const bulkRankCandidates = async ({ jobDescription, files, token }) => {
  const formData = new FormData();
  formData.append('job_description', jobDescription);
  files.forEach((file) => formData.append('files', file));

  const { data } = await axios.post(`${API_BASE}/ai/bulk-rank`, formData, {
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'multipart/form-data',
    },
  });

  return data;
};
