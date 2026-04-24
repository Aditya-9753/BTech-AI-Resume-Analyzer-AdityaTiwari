import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { getUserDashboardData } from '../../api/analysisApi';
import Navbar from '../../components/layout/Navbar';
import Loader from '../../components/common/Loader';
import InsightCard from '../../components/common/InsightCard';
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, Cell
} from 'recharts';
import { 
  FileText, TrendingUp, AlertCircle, Sparkles, Activity, FileCheck, CheckCircle2 
} from 'lucide-react';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6'];

const UserDashboard = () => {
  const navigate = useNavigate();
  const { token, user } = useAuth();
  
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        if (!token) return;
        setLoading(true);
        const result = await getUserDashboardData(token);
        setData(result);
      } catch (err) {
        console.error("Dashboard error:", err);
        setError("Unable to load your dashboard data.");
      } finally {
        setLoading(false);
      }
    };
    fetchDashboard();
  }, [token]);

  if (loading) return <Loader fullScreen />;

  if (error) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="flex items-center justify-center p-8 mt-12">
          <div className="bg-red-50 text-red-600 p-8 rounded-2xl flex flex-col items-center">
            <AlertCircle size={48} className="mb-4" />
            <h2 className="text-2xl font-bold">Error</h2>
            <p>{error}</p>
          </div>
        </div>
      </div>
    );
  }

  // If no resumes found or new user
  const isNewUser = data?.stats?.total_resumes === 0;

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-800">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 mt-6">
        
        {/* HEADER SECTION */}
        <header className="mb-8 flex flex-col md:flex-row justify-between items-start md:items-end gap-4">
          <div>
            <h1 className="text-3xl font-black text-slate-900 tracking-tight flex items-center gap-3">
              👋 Welcome, {user?.full_name || 'User'}!
            </h1>
            <p className="text-slate-500 mt-2 font-medium">Here's your personal resume performance dashboard.</p>
          </div>
          <button 
            onClick={() => navigate('/upload')}
            className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white px-6 py-2.5 rounded-xl font-bold shadow-lg shadow-blue-600/20 transition-all active:scale-95"
          >
            <FileText size={18} /> Upload New Resume
          </button>
        </header>

        {isNewUser ? (
          <div className="bg-white rounded-3xl p-12 text-center shadow-lg border border-slate-100 flex flex-col items-center">
            <div className="w-24 h-24 bg-blue-50 rounded-full flex items-center justify-center mb-6">
              <Sparkles size={40} className="text-blue-500" />
            </div>
            <h2 className="text-2xl font-bold text-slate-800 mb-2">Your Dashboard is Empty</h2>
            <p className="text-slate-500 max-w-md mx-auto mb-8">
              Upload your first resume to get an instant AI analysis, uncover hidden skills, and receive a performance score breakdown!
            </p>
            <button 
              onClick={() => navigate('/upload')}
              className="bg-slate-900 hover:bg-slate-800 text-white px-8 py-3 rounded-xl font-bold shadow-lg transition-all"
            >
              Analyze Resume Now
            </button>
          </div>
        ) : (
          <div className="space-y-6">
            
            {/* TOP METRICS & INSIGHTS GRID */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              
              {/* STAT CARDS */}
              <div className="lg:col-span-1 flex flex-col gap-6">
                <div className="grid grid-cols-2 gap-6">
                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                    <div className="p-3 bg-blue-50 text-blue-600 w-fit rounded-xl mb-4">
                      <FileCheck size={24} />
                    </div>
                    <p className="text-sm font-medium text-slate-500 mb-1">Total Resumes</p>
                    <h3 className="text-3xl font-black text-slate-800">{data?.stats?.total_resumes}</h3>
                  </div>
                  <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                    <div className="p-3 bg-emerald-50 text-emerald-600 w-fit rounded-xl mb-4">
                      <Activity size={24} />
                    </div>
                    <p className="text-sm font-medium text-slate-500 mb-1">Avg Score</p>
                    <h3 className="text-3xl font-black text-slate-800">{data?.stats?.avg_score}%</h3>
                  </div>
                </div>

                {/* AI INSIGHTS */}
                <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 h-full">
                  <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2">
                    <Sparkles size={20} className="text-purple-500" /> 
                    Smart AI Insights
                  </h3>
                  <div className="space-y-4">
                    {data?.insights?.map((insight, idx) => (
                      <InsightCard key={idx} insight={insight} />
                    ))}
                    {(!data?.insights || data?.insights.length === 0) && (
                      <p className="text-slate-500 text-sm">Not enough data to generate insights yet.</p>
                    )}
                  </div>
                </div>
              </div>

              {/* MAIN LINE CHART: SCORE TREND */}
              <div className="lg:col-span-2 bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                <h3 className="text-lg font-bold text-slate-800 mb-6 flex items-center gap-2">
                  <TrendingUp size={20} className="text-blue-500" /> Score Evolution
                </h3>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data?.score_trend || []}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                      <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                      <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} domain={[0, 100]} />
                      <RechartsTooltip 
                        contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                      />
                      <Line 
                        type="monotone" 
                        dataKey="score" 
                        stroke="#3b82f6" 
                        strokeWidth={4} 
                        dot={{ r: 6, fill: '#3b82f6', stroke: '#fff', strokeWidth: 2 }} 
                        activeDot={{ r: 8 }} 
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

            </div>

            {/* BOTTOM SECTION */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              
              {/* SECTION SCORES BAR CHART */}
              <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
                <h3 className="text-lg font-bold text-slate-800 mb-6 flex items-center gap-2">
                  <CheckCircle2 size={20} className="text-emerald-500" /> Latest Section Breakdown
                </h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data?.latest_section_scores || []} layout="vertical" margin={{ top: 0, right: 0, left: 30, bottom: 0 }}>
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                      <XAxis type="number" domain={[0, 100]} stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                      <YAxis dataKey="name" type="category" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} />
                      <RechartsTooltip 
                        cursor={{fill: '#f1f5f9'}}
                        contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                      />
                      <Bar dataKey="value" radius={[0, 6, 6, 0]} barSize={24}>
                         {(data?.latest_section_scores || []).map((entry, index) => (
                           <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                         ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* RECENT RESUMES TABLE */}
              <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 overflow-hidden flex flex-col">
                <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2">
                  <FileText size={20} className="text-slate-400" /> Recent History
                </h3>
                <div className="overflow-x-auto flex-1">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-slate-200">
                        <th className="pb-3 text-xs font-semibold text-slate-500 uppercase">Document</th>
                        <th className="pb-3 text-xs font-semibold text-slate-500 uppercase">Score</th>
                        <th className="pb-3 text-xs font-semibold text-slate-500 uppercase text-right">Date</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {(data?.recent_history || []).map((item, idx) => (
                        <tr key={idx} className="hover:bg-slate-50 transition-colors">
                          <td className="py-3 text-sm font-medium text-slate-900 truncate max-w-[150px]">
                            {item.filename}
                          </td>
                          <td className="py-3">
                            <span className={`px-3 py-1 text-xs font-bold rounded-full ${
                              item.score >= 80 ? 'bg-emerald-50 text-emerald-600' :
                              item.score >= 50 ? 'bg-amber-50 text-amber-600' :
                              'bg-red-50 text-red-600'
                            }`}>
                              {item.score}%
                            </span>
                          </td>
                          <td className="py-3 text-sm text-slate-500 text-right">
                            {item.date}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <button 
                  onClick={() => navigate('/history')}
                  className="mt-4 w-full py-2.5 rounded-xl border-2 border-slate-100 text-slate-600 font-bold hover:bg-slate-50 transition-colors text-sm"
                >
                  View Full History
                </button>
              </div>

            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default UserDashboard;
