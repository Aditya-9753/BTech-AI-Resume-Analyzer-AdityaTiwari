import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { getResumeHistory } from '../../api/adminApi';
import PremiumAdminSidebar from '../../components/admin/PremiumAdminSidebar';
import Loader from '../../components/common/Loader';
import ResumeLogsTable from '../../components/admin/ResumeLogsTable';

const ResumeLogsPage = () => {
  const { token } = useAuth();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchLogs = async () => {
      try {
        if (token) {
          const data = await getResumeHistory();
          setHistory(Array.isArray(data) ? data : []);
        }
      } catch (err) {
        setError('Failed to load resume logs');
      } finally {
        setLoading(false);
      }
    };

    fetchLogs();
  }, [token]);

  const filteredLogs = history.filter(log =>
    (log.filename || '').toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) return <Loader fullScreen />;

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden font-sans text-slate-800">
      <PremiumAdminSidebar />

      <main className="flex-1 overflow-y-auto w-full relative">
        <div className="max-w-6xl">
          <h1 className="text-3xl font-bold text-gray-800 mb-8">📄 Resume Logs</h1>

          {error && (
            <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-6 flex items-center gap-2">
              <span>❌</span> {error}
            </div>
          )}

          <div className="mb-6">
            <input
              type="text"
              placeholder="🔍 Search resume logs..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-4 py-2 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
            />
          </div>

          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 mt-6">
            <h3 className="text-lg font-bold text-slate-800 mb-4">
              📋 All Resume Analyses ({filteredLogs.length})
            </h3>
            <ResumeLogsTable data={filteredLogs} />
          </div>
        </div>
      </main>
    </div>
  );
};

export default ResumeLogsPage;
