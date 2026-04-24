import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const analyzeResume = async ({ file, mode, job_level, extra = {}, token }) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('mode', mode || 'normal');
  if (job_level) formData.append('job_level', job_level);
  if (extra.domains?.length)   formData.append('domains',       JSON.stringify(extra.domains));
  if (extra.sub_types?.length) formData.append('sub_types',     JSON.stringify(extra.sub_types));
  if (extra.goals?.length)     formData.append('goals',         JSON.stringify(extra.goals));
  if (extra.context_label)     formData.append('context_label', extra.context_label);
  if (extra.job_description)   formData.append('job_description', extra.job_description);

  const { data } = await axios.post(`${API_BASE}/analysis/run`, formData, {
    headers: { Authorization: `Bearer ${token}` },
    timeout: 120000,
  });
  return data;
};

export const getAnalysisHistory = async (token) => {
  const { data } = await axios.get(`${API_BASE}/analysis/history`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};

export const getAnalysisDetail = async (analysisId, token) => {
  const { data } = await axios.get(`${API_BASE}/analysis/detail/${analysisId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};

export const getUserDashboardData = async (token) => {
  const { data } = await axios.get(`${API_BASE}/analysis/user-dashboard`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};

export const downloadPDFReport = async (analysisId, token) => {
  const response = await axios.get(`${API_BASE}/report/download/${analysisId}`, {
    headers: { Authorization: `Bearer ${token}` },
    responseType: 'blob',
  });
  return response.data;
};

export const requestRewrite = async (analysisId, token) => {
  const { data } = await axios.post(`${API_BASE}/ai/rewrite`, { analysis_id: analysisId }, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};

export const requestJobInsights = async (analysisId, token) => {
  const { data } = await axios.post(`${API_BASE}/ai/job-insights`, { analysis_id: analysisId }, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};

export const getScoreComparison = async (analysisId, token) => {
  const { data } = await axios.get(`${API_BASE}/analysis/score-comparison/${analysisId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};

export const sendEmailReport = async (analysisId, email, token) => {
  const { data } = await axios.post(`${API_BASE}/report/send-email`, { analysis_id: analysisId, recipient_email: email }, {
    headers: { Authorization: `Bearer ${token}` },
  });
  return data;
};
