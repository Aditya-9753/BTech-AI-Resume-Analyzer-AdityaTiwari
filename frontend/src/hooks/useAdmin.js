import { useState, useCallback, useEffect } from 'react';
import { getAdminStats, getResumeHistory } from '../api/adminApi';

export const useAdmin = (token) => {
  const [stats, setStats] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchStats = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    setError(null);
    try {
      const statsData = await getAdminStats();
      setStats(statsData);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch stats');
    } finally {
      setLoading(false);
    }
  }, [token]);

  const fetchHistory = useCallback(async () => {
    if (!token) return;
    setLoading(true);
    setError(null);
    try {
      const historyData = await getResumeHistory();
      setHistory(Array.isArray(historyData) ? historyData : []);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to fetch history');
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    if (token) {
      fetchStats();
      fetchHistory();
    }
  }, [token, fetchStats, fetchHistory]);

  return { stats, history, loading, error, fetchStats, fetchHistory };
};

export default useAdmin;
