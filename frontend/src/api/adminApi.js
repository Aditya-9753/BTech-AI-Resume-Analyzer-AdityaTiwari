import axios from "axios";

const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

const getAuthHeader = () => {
  const token = localStorage.getItem("token");

  if (!token) {
    throw new Error("No token found. Please login again.");
  }

  return {
    Authorization: `Bearer ${token}`,
  };
};

// 🔥 COMPREHENSIVE DASHBOARD DATA
export const getAdminDashboard = async () => {
  const { data } = await axios.get(`${API_BASE}/admin/dashboard`, {
    headers: getAuthHeader(),
  });
  return data;
};

// 🔥 ADMIN STATS
export const getAdminStats = async () => {
  const { data } = await axios.get(`${API_BASE}/admin/stats`, {
    headers: getAuthHeader(),
  });
  return data;
};

// 🔥 RECENT ANALYSES
export const getAdminRecentAnalyses = async (limit = 100) => {
  const { data } = await axios.get(`${API_BASE}/admin/recent-analyses?limit=${limit}`, {
    headers: getAuthHeader(),
  });
  return data;
};

// 🔥 SKILL GAPS
export const getAdminSkillGaps = async (top_n = 10) => {
  const { data } = await axios.get(`${API_BASE}/admin/skill-gaps?top_n=${top_n}`, { 
    headers: getAuthHeader() 
  });
  return data;
};

// 🔥 SCORE DISTRIBUTION
export const getAdminScoreDistribution = async () => {
  const { data } = await axios.get(`${API_BASE}/admin/score-distribution`, { 
    headers: getAuthHeader() 
  });
  return data;
};

// 🔥 UPLOADS CHART
export const getAdminUploadsChart = async (days = 30) => {
  const { data } = await axios.get(`${API_BASE}/admin/uploads-chart?days=${days}`, { 
    headers: getAuthHeader() 
  });
  return data;
};

// 🔥 MATCH SCORE DISTRIBUTION
export const getAdminMatchScoreDistribution = async () => {
  const { data } = await axios.get(`${API_BASE}/admin/match-score-distribution`, { 
    headers: getAuthHeader() 
  });
  return data;
};

// 🔥 AI FEEDBACK USAGE
export const getAdminAIFeedbackUsage = async () => {
  const { data } = await axios.get(`${API_BASE}/admin/ai-feedback-usage`, {
    headers: getAuthHeader()
  });
  return data;
};

// 🔥 RESUME HISTORY (Used by ResumeLogsPage)
export const getResumeHistory = async (limit = 100) => {
  const { data } = await axios.get(`${API_BASE}/admin/recent-analyses?limit=${limit}`, {
    headers: getAuthHeader(),
  });
  // The backend returns { data: [...] }, so we return data.data
  return data.data || [];
};

// 🔥 USERS LIST (Used by UsersPage)
export const getAdminUsers = async (skip = 0, limit = 50) => {
  const { data } = await axios.get(`${API_BASE}/admin/users?skip=${skip}&limit=${limit}`, {
    headers: getAuthHeader(),
  });
  return data.data || [];
};

export const getFeaturesOverview = async (token) => {
  const { data } = await axios.get(`${API_BASE}/admin/features-overview`, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return data;
};