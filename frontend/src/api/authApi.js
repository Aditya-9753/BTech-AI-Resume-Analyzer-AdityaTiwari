import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const registerUser = async ({ email, full_name, password }) => {
  const { data } = await axios.post(`${API_BASE}/auth/register`, { 
    email, 
    full_name, 
    password 
  });
  return data;
};

export const loginUser = async ({ email, password }) => {
  const { data } = await axios.post(`${API_BASE}/auth/login`, { 
    email, 
    password 
  });
  // 🔥 Response includes user.role - use it!
  return data;
};

export const logoutUser = () => {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
};

/**
 * Get current user profile from backend
 * Verifies token is still valid
 */
export const getCurrentUser = async () => {
  const token = localStorage.getItem('token');
  if (!token) {
    throw new Error('No token found');
  }

  const { data } = await axios.get(`${API_BASE}/auth/me`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });
  return data;
};
