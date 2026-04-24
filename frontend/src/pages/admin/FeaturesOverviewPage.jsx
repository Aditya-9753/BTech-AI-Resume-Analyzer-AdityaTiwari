import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { getFeaturesOverview } from '../../api/adminApi';
import PremiumAdminSidebar from '../../components/admin/PremiumAdminSidebar';
import { useNavigate } from 'react-router-dom';
import { 
  Sparkles, Loader2, AlertCircle, RefreshCw, BarChart3, Mail, Download, PenTool, Database, Server, CheckCircle2, XCircle
} from 'lucide-react';

const FeaturesOverviewPage = () => {
  const { token } = useAuth();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchData();
  }, [token]);

  const fetchData = async () => {
    try {
      setLoading(true);
      const res = await getFeaturesOverview(token);
      setData(res.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load features overview");
    } finally {
      setLoading(false);
    }
  };

  if (loading && !data) {
    return (
      <div className="flex h-screen bg-slate-50 font-sans">
        <PremiumAdminSidebar />
        <main className="flex-1 p-8 overflow-y-auto flex items-center justify-center">
          <Loader2 className="animate-spin text-blue-500" size={48} />
        </main>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex h-screen bg-slate-50 font-sans">
        <PremiumAdminSidebar />
        <main className="flex-1 p-8 overflow-y-auto flex items-center justify-center">
          <div className="text-center">
            <AlertCircle className="mx-auto text-red-500 mb-4" size={48} />
            <h2 className="text-xl font-bold text-slate-800 mb-2">Error Loading Data</h2>
            <p className="text-slate-500 mb-6">{error}</p>
            <button onClick={fetchData} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">Retry</button>
          </div>
        </main>
      </div>
    );
  }

  const getSystemStatusIcon = (status) => {
    if (status === 'active' || status === 'configured' || status === 'connected') {
      return <CheckCircle2 className="text-emerald-500" size={16} />;
    }
    if (status === 'unconfigured' || status === 'inactive') {
      return <AlertCircle className="text-amber-500" size={16} />;
    }
    return <XCircle className="text-red-500" size={16} />;
  };

  const getActivityIcon = (type) => {
    switch (type) {
      case 'pdf_download': return <Download size={16} className="text-blue-500" />;
      case 'email_sent': return <Mail size={16} className="text-emerald-500" />;
      case 'rewrite': return <PenTool size={16} className="text-purple-500" />;
      case 'job_insights': return <BarChart3 size={16} className="text-amber-500" />;
      default: return <Sparkles size={16} className="text-slate-500" />;
    }
  };

  const getActivityColor = (type) => {
    switch (type) {
      case 'pdf_download': return 'bg-blue-100';
      case 'email_sent': return 'bg-emerald-100';
      case 'rewrite': return 'bg-purple-100';
      case 'job_insights': return 'bg-amber-100';
      default: return 'bg-slate-100';
    }
  };

  const timeAgo = (dateStr) => {
    if (!dateStr) return '';
    const diff = (new Date() - new Date(dateStr)) / 1000;
    if (diff < 60) return 'Just now';
    if (diff < 3600) return `${Math.floor(diff/60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff/3600)}h ago`;
    if (diff < 172800) return 'Yesterday';
    return `${Math.floor(diff/86400)}d ago`;
  };

  return (
    <div className="flex h-screen bg-slate-50 font-sans">
      <PremiumAdminSidebar />
      <main className="flex-1 overflow-y-auto">
        <div className="max-w-7xl mx-auto p-8 relative">
          
          <div className="flex justify-between items-center mb-8">
            <div>
              <h1 className="text-3xl font-black text-slate-800 flex items-center gap-3">
                <Sparkles className="text-blue-600" size={32} />
                 Features Overview
              </h1>
              <p className="text-slate-500 mt-1">Monitor all AI features and system activity</p>
            </div>
            <button onClick={fetchData} className="px-4 py-2 bg-white border border-slate-200 text-slate-600 rounded-lg hover:border-blue-300 hover:text-blue-600 flex items-center gap-2 font-medium transition-all shadow-sm">
              <RefreshCw size={16} className={loading ? "animate-spin" : ""} /> Refresh
            </button>
          </div>

          {/* Section 1: System Health */}
          <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-4 mb-8 flex flex-wrap gap-4 items-center justify-between">
            <h3 className="font-bold text-slate-800 text-sm hidden md:block w-32 border-r border-slate-200 pr-4">System Health</h3>
            
            <div className="flex items-center gap-2">
              {getSystemStatusIcon(data?.system_health?.gemini_api_status)}
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-slate-400 uppercase">Gemini API</span>
                <span className="text-sm font-semibold text-slate-700 capitalize">{data?.system_health?.gemini_api_status}</span>
              </div>
            </div>
            
            <div className="w-px h-8 bg-slate-200 hidden sm:block"></div>
            
            <div className="flex items-center gap-2">
              {getSystemStatusIcon(data?.system_health?.smtp_status)}
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-slate-400 uppercase">SMTP Email</span>
                <span className="text-sm font-semibold text-slate-700 capitalize">{data?.system_health?.smtp_status}</span>
              </div>
            </div>
            
            <div className="w-px h-8 bg-slate-200 hidden sm:block"></div>
            
            <div className="flex items-center gap-2">
              {getSystemStatusIcon(data?.system_health?.db_status)}
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-slate-400 uppercase">Database</span>
                <span className="text-sm font-semibold text-slate-700 capitalize">{data?.system_health?.db_status}</span>
              </div>
            </div>
            
            <div className="w-px h-8 bg-slate-200 hidden sm:block"></div>
            
            <div className="flex items-center gap-2">
              <div className="w-6 h-6 rounded-full bg-blue-100 flex items-center justify-center">
                <Database size={12} className="text-blue-600" />
              </div>
              <div className="flex flex-col">
                <span className="text-[10px] font-bold text-slate-400 uppercase">Documents</span>
                <span className="text-sm font-semibold text-slate-700">{data?.system_health?.total_storage_docs}</span>
              </div>
            </div>
          </div>

          {/* Section 2: Feature Stats Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
            <div className="bg-white border text-blue-900 border-blue-200 shadow-sm rounded-xl p-5 border-t-4 border-t-blue-500">
              <h3 className="font-bold text-sm mb-4 flex items-center gap-2"><PenTool size={16}/> ✍️ Resume Rewriter</h3>
              <p className="text-3xl font-black mb-4">{data?.feature_stats?.resume_rewrites?.total_requests}</p>
              <div className="space-y-1 text-xs font-semibold text-blue-700">
                <p>Today: {data?.feature_stats?.resume_rewrites?.today} requests</p>
                <p>Avg per user: {data?.feature_stats?.resume_rewrites?.avg_per_user}</p>
                <p>Most active: {data?.feature_stats?.resume_rewrites?.most_active_user}</p>
              </div>
            </div>
            
            <div className="bg-white border text-purple-900 border-purple-200 shadow-sm rounded-xl p-5 border-t-4 border-t-purple-500">
              <h3 className="font-bold text-sm mb-4 flex items-center gap-2"><BarChart3 size={16}/> 📊 Job Insights</h3>
              <p className="text-3xl font-black mb-4">{data?.feature_stats?.job_insights?.total_requests}</p>
              <div className="space-y-1 text-xs font-semibold text-purple-700">
                <p>Today: {data?.feature_stats?.job_insights?.today} requests</p>
              </div>
            </div>
            
            <div className="bg-white border text-emerald-900 border-emerald-200 shadow-sm rounded-xl p-5 border-t-4 border-t-emerald-500">
              <h3 className="font-bold text-sm mb-4 flex items-center gap-2"><Download size={16}/> 📄 PDF Downloads</h3>
              <p className="text-3xl font-black mb-4">{data?.feature_stats?.pdf_downloads?.total}</p>
              <div className="space-y-1 text-xs font-semibold text-emerald-700">
                <p>Today: {data?.feature_stats?.pdf_downloads?.today} downloads</p>
                <p>Most downloaded: {data?.feature_stats?.pdf_downloads?.most_downloaded_report?.slice(0,8) || 'N/A'}</p>
              </div>
            </div>
            
            <div className="bg-white border text-amber-900 border-amber-200 shadow-sm rounded-xl p-5 border-t-4 border-t-amber-500">
              <h3 className="font-bold text-sm mb-4 flex items-center gap-2"><Mail size={16}/> 📧 Email Reports</h3>
              <p className="text-3xl font-black mb-4">{data?.feature_stats?.email_reports?.total_sent}</p>
              <div className="space-y-1 text-xs font-semibold text-amber-700">
                <p>Today: {data?.feature_stats?.email_reports?.today} sent</p>
                <p>Success rate: {data?.feature_stats?.email_reports?.success_rate}%</p>
              </div>
            </div>
            
            <div className="bg-white border text-cyan-900 border-cyan-200 shadow-sm rounded-xl p-5 border-t-4 border-t-cyan-500">
              <h3 className="font-bold text-sm mb-4 flex items-center gap-2"><Sparkles size={16}/> 📈 Score Comparisons</h3>
              <p className="text-3xl font-black mb-4">{data?.feature_stats?.score_comparisons?.total_viewed}</p>
              <div className="space-y-1 text-xs font-semibold text-cyan-700">
                <p>Avg improvement: +{data?.feature_stats?.score_comparisons?.avg_improvement} pts</p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
            
            {/* Section 3: Top Users Table */}
            <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
              <div className="p-5 border-b border-slate-100">
                <h3 className="text-lg font-bold text-slate-800">👥 Most Engaged Users</h3>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="bg-slate-800 text-white">
                    <tr>
                      <th className="p-3 font-bold">Rank</th>
                      <th className="p-3 font-bold">User Name</th>
                      <th className="p-3 font-bold">Email</th>
                      <th className="p-3 font-bold text-center">AI Res</th>
                      <th className="p-3 font-bold text-center">PDFs</th>
                      <th className="p-3 font-bold text-center">Emails</th>
                      <th className="p-3 font-bold text-right">Score</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {data?.top_users_by_engagement?.map((user, idx) => (
                      <tr key={idx} className={`hover:bg-slate-50 ${idx === 0 ? 'border-l-4 border-l-yellow-400 bg-yellow-50/20' : ''}`}>
                        <td className="p-3 font-bold text-slate-500">#{idx + 1}</td>
                        <td className="p-3 font-semibold text-slate-800">{user.name}</td>
                        <td className="p-3 text-slate-500 text-xs">{user.email}</td>
                        <td className="p-3 text-center text-slate-600">{user.ai_feedbacks_used}</td>
                        <td className="p-3 text-center text-slate-600">{user.pdfs_downloaded}</td>
                        <td className="p-3 text-center text-slate-600">{user.emails_sent}</td>
                        <td className="p-3 text-right">
                          <span className="px-2 py-1 bg-slate-100 text-slate-700 font-bold rounded">
                            {user.ai_feedbacks_used + user.pdfs_downloaded + user.emails_sent}
                          </span>
                        </td>
                      </tr>
                    ))}
                    {!data?.top_users_by_engagement?.length && (
                      <tr><td colSpan="7" className="p-6 text-center text-slate-500">No users found</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Section 4: Recent Activity Feed */}
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden flex flex-col h-[400px]">
              <div className="p-5 border-b border-slate-100 flex justify-between items-center bg-slate-50">
                <h3 className="text-lg font-bold text-slate-800">⚡ Recent Feature Activity</h3>
              </div>
              <div className="p-0 overflow-y-auto flex-1">
                {data?.recent_feature_activity?.length > 0 ? (
                  <ul className="divide-y divide-slate-100">
                    {data.recent_feature_activity.map((act, idx) => (
                      <li key={idx} className="p-4 hover:bg-slate-50 flex items-start gap-3">
                        <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${getActivityColor(act.type)}`}>
                          {getActivityIcon(act.type)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm text-slate-800">
                            <span className="font-bold">{act.user_name}</span> {act.details}
                          </p>
                          <p className="text-xs text-slate-400 mt-1">{timeAgo(act.timestamp)}</p>
                        </div>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <div className="h-full flex flex-col items-center justify-center p-6 text-center text-slate-500">
                    <AlertCircle size={32} className="mb-2 opacity-50" />
                    <p>No feature activity yet</p>
                  </div>
                )}
              </div>
            </div>
            
          </div>

          {/* Section 5: Quick Actions */}
          <div className="flex flex-wrap gap-4 mt-8 pt-8 border-t border-slate-200">
            <button onClick={() => navigate('/dashboard/users')} className="flex items-center gap-2 px-6 py-3 border border-slate-300 rounded-xl font-bold text-slate-700 hover:border-slate-800 hover:text-slate-900 hover:bg-slate-50 transition-all">
               View All Users
            </button>
            <button onClick={() => navigate('/dashboard/resumes')} className="flex items-center gap-2 px-6 py-3 border border-slate-300 rounded-xl font-bold text-slate-700 hover:border-slate-800 hover:text-slate-900 hover:bg-slate-50 transition-all">
               View Resume Logs
            </button>
            <button onClick={() => navigate('/dashboard/analytics')} className="flex items-center gap-2 px-6 py-3 border border-slate-300 rounded-xl font-bold text-slate-700 hover:border-slate-800 hover:text-slate-900 hover:bg-slate-50 transition-all">
               View Analytics
            </button>
            <button onClick={() => navigate('/dashboard')} className="flex items-center gap-2 px-6 py-3 border border-slate-300 rounded-xl font-bold text-slate-700 hover:border-slate-800 hover:text-slate-900 hover:bg-slate-50 transition-all ml-auto">
               Go to Main Dashboard
            </button>
          </div>

        </div>
      </main>
    </div>
  );
};
export default FeaturesOverviewPage;
