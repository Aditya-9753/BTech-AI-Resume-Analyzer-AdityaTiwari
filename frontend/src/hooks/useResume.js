import { useState, useCallback } from 'react';
import { analyzeResume } from '../api/analysisApi';

export const useResume = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const analyze = useCallback(async (file, mode, jobLevel, token) => {
    setLoading(true);
    setError(null);
    try {
      const response = await analyzeResume({ file, mode, job_level: jobLevel, token });
      setResult(response);
      return response;
    } catch (err) {
      const errorMsg = err.response?.data?.detail || 'Analysis failed';
      setError(errorMsg);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return { loading, error, result, analyze };
};

export default useResume;
