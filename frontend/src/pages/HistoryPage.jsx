import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getAnalysisHistory, getAnalysisDetail } from '../api/analysisApi';
import { useAuth } from '../context/AuthContext';
import Navbar from '../components/layout/Navbar';
import { Search, Filter, FileText, Eye, Loader2, AlertCircle, ChevronLeft, ChevronRight } from 'lucide-react';

const HistoryPage = () => {
  const navigate = useNavigate();
  const { token } = useAuth();
  const [history, setHistory] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [filterMode, setFilterMode] = useState('all');
  const [viewingId, setViewingId] = useState(null);
  const itemsPerPage = 10;

  useEffect(() => {
    const fetchHistory = async () => {
      setLoading(true);
      try {
        if (!token) {
          setError('Please login first');
          setLoading(false);
          return;
        }
        const data = await getAnalysisHistory(token);
        setHistory(Array.isArray(data) ? data : []);
      } catch (err) {
        if (err.response?.status === 401) {
          navigate('/login');
        } else {
          setError('Unable to load history');
        }
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, [token, navigate]);

  const handleViewResult = async (recordId) => {
    try {
      setViewingId(recordId);
      const detail = await getAnalysisDetail(recordId, token);
      if (detail && detail.analysis) {
        const analysisData = { ...detail.analysis, analysis_id: detail.id };
        localStorage.setItem('lastAnalysis', JSON.stringify(analysisData));
        navigate('/result', { state: { result: analysisData } });
      } else {
        setError('Failed to load analysis details');
      }
    } catch (err) {
      setError('Failed to fetch analysis detail');
    } finally {
      setViewingId(null);
    }
  };

  const filteredHistory = history.filter((record) => {
    const matchesSearch = (record.filename || '').toLowerCase().includes(searchTerm.toLowerCase());
    const matchesMode = filterMode === 'all' || record.mode === filterMode;
    return matchesSearch && matchesMode;
  });

  const totalPages = Math.ceil(filteredHistory.length / itemsPerPage);
  const paginatedHistory = filteredHistory.slice(
    (currentPage - 1) * itemsPerPage,
    currentPage * itemsPerPage
  );

  const getScoreBadge = (score) => {
    if (score >= 80) return 'bg-emerald-50 text-emerald-700 border-emerald-200';
    if (score >= 50) return 'bg-amber-50 text-amber-700 border-amber-200';
    return 'bg-red-50 text-red-700 border-red-200';
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-800">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 mt-4">
        {/* Header */}
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-black text-slate-900 tracking-tight">Analysis History</h1>
            <p className="text-slate-500 mt-1">{filteredHistory.length} total analyses found</p>
          </div>
          <button
            onClick={() => navigate('/upload')}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-6 py-2.5 rounded-xl font-bold shadow-lg shadow-blue-600/20 transition-all text-sm"
          >
            <FileText size={16} /> New Analysis
          </button>
        </div>

        {/* Search + Filter Bar */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-4 mb-6 flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search size={18} className="absolute left-3 top-3 text-slate-400" />
            <input
              type="text"
              placeholder="Search by filename..."
              value={searchTerm}
              onChange={(e) => { setSearchTerm(e.target.value); setCurrentPage(1); }}
              className="w-full pl-10 pr-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
            />
          </div>
          <div className="relative">
            <Filter size={16} className="absolute left-3 top-3.5 text-slate-400" />
            <select
              value={filterMode}
              onChange={(e) => { setFilterMode(e.target.value); setCurrentPage(1); }}
              className="pl-9 pr-8 py-2.5 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 appearance-none cursor-pointer"
            >
              <option value="all">All Modes</option>
              <option value="normal">Normal</option>
              <option value="job-level">Job-Level</option>
            </select>
          </div>
        </div>

        {/* Loading */}
        {loading && (
          <div className="flex items-center justify-center py-20">
            <Loader2 size={36} className="animate-spin text-blue-500" />
          </div>
        )}

        {/* Error */}
        {error && (
          <div className="flex items-center gap-3 bg-red-50 border border-red-200 text-red-700 rounded-xl p-4 mb-6">
            <AlertCircle size={20} />
            <p className="text-sm font-medium">{error}</p>
          </div>
        )}

        {/* Empty State */}
        {!loading && filteredHistory.length === 0 && !error && (
          <div className="bg-white rounded-2xl p-12 text-center border border-slate-100">
            <div className="w-20 h-20 bg-blue-50 rounded-full mx-auto flex items-center justify-center mb-6">
              <FileText size={36} className="text-blue-400" />
            </div>
            <h2 className="text-xl font-bold text-slate-800 mb-2">No Analyses Found</h2>
            <p className="text-slate-500">Upload your first resume to see your analysis history here.</p>
          </div>
        )}

        {/* Table */}
        {!loading && paginatedHistory.length > 0 && (
          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-slate-100">
                    <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider px-6 py-4">Document</th>
                    <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider px-6 py-4">Mode</th>
                    <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider px-6 py-4">Score</th>
                    <th className="text-left text-xs font-semibold text-slate-500 uppercase tracking-wider px-6 py-4">Date</th>
                    <th className="text-center text-xs font-semibold text-slate-500 uppercase tracking-wider px-6 py-4">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-50">
                  {paginatedHistory.map((record, idx) => (
                    <tr key={idx} className="hover:bg-slate-50/50 transition-colors">
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-9 h-9 bg-blue-50 rounded-lg flex items-center justify-center flex-shrink-0">
                            <FileText size={16} className="text-blue-500" />
                          </div>
                          <span className="text-sm font-medium text-slate-900 truncate max-w-[200px]">{record.filename}</span>
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <span className={`px-3 py-1 rounded-full text-xs font-bold border ${
                          record.mode === 'job-level' ? 'bg-purple-50 text-purple-700 border-purple-200' : 'bg-blue-50 text-blue-700 border-blue-200'
                        }`}>
                          {record.mode === 'job-level' ? 'Job Level' : 'Normal'}
                        </span>
                      </td>
                      <td className="px-6 py-4">
                        <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getScoreBadge(record.match_score || 0)}`}>
                          {record.match_score || 0}%
                        </span>
                      </td>
                      <td className="px-6 py-4 text-sm text-slate-500">
                        {record.created_at
                          ? new Date(record.created_at).toLocaleString('en-IN', {
                              year: 'numeric', month: 'short', day: 'numeric',
                              hour: '2-digit', minute: '2-digit',
                            })
                          : 'N/A'}
                      </td>
                      <td className="px-6 py-4 text-center">
                        <button
                          onClick={() => handleViewResult(record.id)}
                          disabled={viewingId === record.id}
                          className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-bold transition-all ${
                            viewingId === record.id
                              ? 'bg-slate-100 text-slate-400'
                              : 'bg-blue-50 text-blue-600 hover:bg-blue-100'
                          }`}
                        >
                          {viewingId === record.id ? (
                            <><Loader2 size={14} className="animate-spin" /> Loading...</>
                          ) : (
                            <><Eye size={14} /> View Details</>
                          )}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between px-6 py-4 border-t border-slate-100">
                <p className="text-sm text-slate-500">
                  Showing {(currentPage - 1) * itemsPerPage + 1}–{Math.min(currentPage * itemsPerPage, filteredHistory.length)} of {filteredHistory.length}
                </p>
                <div className="flex gap-2">
                  <button
                    onClick={() => setCurrentPage(p => Math.max(1, p - 1))}
                    disabled={currentPage === 1}
                    className="p-2 rounded-lg bg-slate-50 border border-slate-200 hover:bg-slate-100 disabled:opacity-40 transition-all"
                  >
                    <ChevronLeft size={16} />
                  </button>
                  <span className="px-4 py-2 text-sm font-bold text-slate-600">{currentPage} / {totalPages}</span>
                  <button
                    onClick={() => setCurrentPage(p => Math.min(totalPages, p + 1))}
                    disabled={currentPage === totalPages}
                    className="p-2 rounded-lg bg-slate-50 border border-slate-200 hover:bg-slate-100 disabled:opacity-40 transition-all"
                  >
                    <ChevronRight size={16} />
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
};

export default HistoryPage;