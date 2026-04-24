import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export const resumeApi = {
  // Get all resumes for the logged-in user
  async getUserResumes(token) {
    try {
      const response = await axios.get(`${API_URL}/resumes/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching user resumes:', error);
      throw error;
    }
  },

  // Get a single resume by ID
  async getResumeById(resumeId, token) {
    try {
      const response = await axios.get(`${API_URL}/resumes/${resumeId}/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      console.error(`Error fetching resume ${resumeId}:`, error);
      throw error;
    }
  },

  // Delete a resume
  async deleteResume(resumeId, token) {
    try {
      const response = await axios.delete(`${API_URL}/resumes/${resumeId}/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      console.error(`Error deleting resume ${resumeId}:`, error);
      throw error;
    }
  },

  // Get all resumes for admin (paginated)
  async getAllResumes(token, page = 1, limit = 10) {
    try {
      const response = await axios.get(`${API_URL}/resumes/all/`, {
        headers: { Authorization: `Bearer ${token}` },
        params: { page, limit }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching all resumes:', error);
      throw error;
    }
  },

  // Get resume analysis by ID
  async getResumeAnalysis(resumeId, token) {
    try {
      const response = await axios.get(`${API_URL}/resumes/${resumeId}/analysis/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      console.error(`Error fetching analysis for resume ${resumeId}:`, error);
      throw error;
    }
  },

  // Get resume analysis history for user
  async getAnalysisHistory(token) {
    try {
      const response = await axios.get(`${API_URL}/resumes/analysis/history/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching analysis history:', error);
      throw error;
    }
  },

  // Get analysis history for admin
  async getAllAnalysisHistory(token, page = 1, limit = 10) {
    try {
      const response = await axios.get(`${API_URL}/resumes/analysis/history/all/`, {
        headers: { Authorization: `Bearer ${token}` },
        params: { page, limit }
      });
      return response.data;
    } catch (error) {
      console.error('Error fetching all analysis history:', error);
      throw error;
    }
  }
};