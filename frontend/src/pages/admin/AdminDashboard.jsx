import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { formatDate } from '../../utils/formatDate';
import { 
  getAdminDashboard,
  getAdminSkillGaps, 
  getAdminUploadsChart, 
  getAdminMatchScoreDistribution 
} from '../../api/adminApi';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip,
  ResponsiveContainer, PieChart, Pie, Cell, AreaChart, Area
} from 'recharts';
import { 
  LayoutDashboard, Users, FileText, Settings, LogOut, Activity, BarChart3, TrendingUp, AlertCircle, PieChart as PieChartIcon
} from 'lucide-react';
import PremiumAdminSidebar from '../../components/admin/PremiumAdminSidebar';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6'];

const AdminDashboard = () => {
  const navigate = useNavigate();
  const { handleLogout, user } = useAuth();
  
  // 🔥 Dashboard data from comprehensive endpoint
  const [dashboardData, setDashboardData] = useState(null);
  const [skillGaps, setSkillGaps] = useState([]);
  const [matchDist, setMatchDist] = useState([]);
  const [uploadsChart, setUploadsChart] = useState([]);
  
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        // 🔥 Get comprehensive dashboard data with MongoDB aggregation
        const dashRes = await getAdminDashboard();
        setDashboardData(dashRes.data);
        
        // Also fetch supplementary charts
        const [skillsRes, uploadsRes, matchRes] = await Promise.all([
          getAdminSkillGaps(10),
          getAdminUploadsChart(30),
          getAdminMatchScoreDistribution()
        ]);

        setSkillGaps(Array.isArray(skillsRes.data) ? skillsRes.data : []);
        setUploadsChart(Array.isArray(uploadsRes.data) ? uploadsRes.data : []);
        setMatchDist(Array.isArray(matchRes.data) ? matchRes.data : []);

      } catch (err) {
        console.error("Dashboard Error:", err);
        
        // Check if it's a database connection error
        const isDbError = err.response?.data?.detail?.includes('Database not connected') ||
                         err.response?.data?.message?.includes('Database not connected');
        
        if (isDbError) {
          setError('⚠️ Database not connected. Please ensure MongoDB is running and try again.');
        } else {
          setError(err.response?.data?.detail || '❌ Unable to load dashboard data');
        }
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const onLogout = () => {
    handleLogout();
    navigate('/login');
  };

  // UI Components
  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="w-16 h-16 border-4 border-blue-600 border-t-transparent rounded-full animate-spin"></div>
          <p className="text-xl font-semibold text-slate-700">Loading Premium Dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-6">
        <div className="bg-red-50 text-red-600 p-8 rounded-2xl shadow-xl flex flex-col items-center max-w-md text-center">
          <AlertCircle size={48} className="mb-4" />
          <h2 className="text-2xl font-bold mb-2">Error Loading Dashboard</h2>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  const stats = dashboardData?.summary || {};
  const history = dashboardData?.recent_resumes || [];
  const statusDist = dashboardData?.status_distribution || [];
  const jobLevelDist = dashboardData?.job_level_distribution || [];

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden font-sans text-slate-800">
      
      {/* SIDEBAR */}
      <PremiumAdminSidebar />

      {/* MAIN CONTENT */}
      <main className="flex-1 overflow-y-auto w-full relative">
        <div className="max-w-7xl mx-auto p-8 space-y-8">
          
          {/* HEADER */}
          <header className="flex justify-between items-end">
            <div>
              <h2 className="text-3xl font-bold text-slate-900 tracking-tight">Dashboard Overview</h2>
              <p className="text-slate-500 mt-1">Welcome back. Here's what's happening with your system.</p>
            </div>
            
            <button 
               onClick={() => navigate('/')} 
               className="md:hidden px-4 py-2 border rounded font-medium shadow-sm hover:bg-gray-100 flex gap-2 items-center"
            >
               <LogOut size={16} /> Logout
            </button>
          </header>

          {/* KPI CARDS */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <MetricCard 
              title="Total Users" 
              value={stats.total_users || 0} 
              icon={<Users size={24} className="text-blue-500" />} 
              trend="+12% this week"
              color="blue"
            />
            <MetricCard 
              title="Total Resumes" 
              value={stats.total_resumes || 0} 
              icon={<FileText size={24} className="text-indigo-500" />} 
              trend="+8% this week"
              color="indigo"
            />
            <MetricCard 
              title="Avg Match Score" 
              value={`${stats.average_score || 0}%`} 
              icon={<TrendingUp size={24} className="text-emerald-500" />} 
              trend="+3% overall"
              color="emerald"
            />
            <MetricCard 
              title="Admin Role" 
              value={user?.role === 'admin' ? '✓ Verified' : 'N/A'} 
              icon={<Activity size={24} className="text-purple-500" />} 
              trend="Secure Access"
              color="purple"
            />
          </div>

          {/* CHARTS GRID */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            {/* Main Area Chart - Upload Trend */}
            <div className="lg:col-span-2 bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                <TrendingUp size={20} className="text-slate-400"/> Activity Trend (Last 30 Days)
              </h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={uploadsChart}>
                    <defs>
                      <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                    <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                    <YAxis stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                    <RechartsTooltip 
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                    />
                    <Area type="monotone" dataKey="uploads" stroke="#3b82f6" strokeWidth={3} fillOpacity={1} fill="url(#colorCount)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Pie Chart - Status Distribution */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                <PieChartIcon size={20} className="text-slate-400"/> Resume Status
              </h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={statusDist}
                      cx="50%" cy="50%"
                      innerRadius={60} outerRadius={80}
                      paddingAngle={5} dataKey="count"
                      nameKey="_id"
                    >
                      {statusDist.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <RechartsTooltip 
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="flex flex-wrap gap-2 justify-center mt-2">
                {statusDist.map((entry, idx) => (
                  <span key={idx} className="text-xs font-semibold px-2 py-1 rounded bg-slate-100 text-slate-600">
                    <span 
                      className="inline-block w-2 h-2 rounded-full mr-1" 
                      style={{ backgroundColor: COLORS[idx % COLORS.length] }}></span>
                    {entry._id}: {entry.count}
                  </span>
                ))}
              </div>
            </div>

            {/* Bar Chart - Skill Gaps */}
            <div className="lg:col-span-2 bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                <BarChart3 size={20} className="text-slate-400"/> Top Platform Skills
              </h3>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={skillGaps} layout="vertical" margin={{ left: 40, right: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                    <XAxis type="number" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                    <YAxis dataKey="skill" type="category" stroke="#64748b" fontSize={12} tickLine={false} axisLine={false} width={80} />
                    <RechartsTooltip 
                      cursor={{fill: '#f1f5f9'}}
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                    />
                    <Bar dataKey="gap_count" fill="#8b5cf6" radius={[0, 4, 4, 0]} barSize={20}>
                      {skillGaps.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Job Level Distribution */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                <Users size={20} className="text-slate-400"/> Job Levels
              </h3>
              <div className="space-y-3">
                {jobLevelDist.map((item, idx) => (
                  <div key={idx} className="flex items-center justify-between">
                    <span className="text-sm font-medium text-slate-700 capitalize">{item._id || 'General'}</span>
                    <div className="flex items-center gap-3">
                      <div className="w-20 h-2 bg-slate-100 rounded-full overflow-hidden">
                        <div 
                          className="h-full rounded-full" 
                          style={{ 
                            width: `${Math.min((item.count / Math.max(...jobLevelDist.map(x => x.count), 1)) * 100, 100)}%`,
                            backgroundColor: COLORS[idx % COLORS.length]
                          }}
                        ></div>
                      </div>
                      <span className="text-sm font-bold text-slate-600 w-8 text-right">{item.count}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            
          </div>

          {/* MATCH SCORE DISTRIBUTION + PLATFORM INSIGHTS */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            
            {/* Match Score Distribution */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                <BarChart3 size={20} className="text-slate-400"/> Score Distribution
              </h3>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={matchDist}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                    <XAxis dataKey="range" stroke="#94a3b8" fontSize={11} tickLine={false} axisLine={false} />
                    <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} axisLine={false} />
                    <RechartsTooltip 
                      contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }}
                    />
                    <Bar dataKey="count" radius={[6, 6, 0, 0]} barSize={30}>
                      {matchDist.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Platform Quick Insights */}
            <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
              <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
                <Activity size={20} className="text-slate-400"/> Platform Insights
              </h3>
              <div className="space-y-4">
                <div className="p-4 rounded-xl bg-blue-50 border border-blue-100">
                  <p className="text-sm font-bold text-blue-800">Total Registered Users</p>
                  <p className="text-2xl font-black text-blue-600 mt-1">{stats.total_users || 0}</p>
                </div>
                <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-100">
                  <p className="text-sm font-bold text-emerald-800">Total Analyses Performed</p>
                  <p className="text-2xl font-black text-emerald-600 mt-1">{stats.total_resumes || 0}</p>
                </div>
                <div className="p-4 rounded-xl bg-purple-50 border border-purple-100">
                  <p className="text-sm font-bold text-purple-800">Platform Avg Score</p>
                  <p className="text-2xl font-black text-purple-600 mt-1">{stats.average_score || 0}%</p>
                </div>
                <div className="p-4 rounded-xl bg-amber-50 border border-amber-100">
                  <p className="text-sm font-bold text-amber-800">PDF Reports Available</p>
                  <p className="text-xs text-amber-600 mt-1">Users can now download professional PDF analysis reports directly from results.</p>
                </div>
              </div>
            </div>
          </div>

          {/* TABLE */}
          <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 mt-6">
            <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
              <FileText size={20} className="text-slate-400"/> Recent Resumes
            </h3>
            
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-200">
                    <th className="pb-3 text-sm font-semibold text-slate-500 uppercase tracking-wider">File Name</th>
                    <th className="pb-3 text-sm font-semibold text-slate-500 uppercase tracking-wider">Job Level</th>
                    <th className="pb-3 text-sm font-semibold text-slate-500 uppercase tracking-wider">Match / ATS</th>
                    <th className="pb-3 text-sm font-semibold text-slate-500 uppercase tracking-wider">PDF Downloads</th>
                    <th className="pb-3 text-sm font-semibold text-slate-500 uppercase tracking-wider text-right">Date & Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {history.map((r, i) => (
                    <tr key={i} className="hover:bg-slate-50/50 transition-colors">
                      <td className="py-4 text-sm font-medium text-slate-900">{r.filename || 'Unknown'}</td>
                      <td className="py-4">
                        <span className="px-3 py-1 text-xs font-semibold rounded-full bg-blue-50 text-blue-600 capitalize">
                          {r.job_level || 'General'}
                        </span>
                      </td>
                      <td className="py-4">
                        <div className="flex flex-col gap-1.5">
                          <div className="flex items-center gap-2">
                             <span className="text-xs font-semibold w-10 text-slate-500">Match</span>
                            <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                              <div className="h-full bg-emerald-500 rounded-full" style={{ width: `${r.match_score || 0}%` }}></div>
                            </div>
                            <span className="text-xs font-bold text-slate-700">{r.match_score || 0}%</span>
                          </div>
                          <div className="flex items-center gap-2">
                            <span className="text-xs font-semibold w-10 text-slate-500">ATS</span>
                            <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                              <div className="h-full bg-blue-500 rounded-full" style={{ width: `${r.ats_score || 0}%` }}></div>
                            </div>
                            <span className="text-xs font-bold text-slate-700">{r.ats_score || 0}%</span>
                          </div>
                        </div>
                      </td>
                      <td className="py-4 text-sm">
                        {r.last_pdf_downloaded_by ? (
                           <div className="flex flex-col">
                             <span className="font-semibold text-slate-700">{r.last_pdf_downloaded_by}</span>
                             <span className="text-xs text-slate-500">{formatDate(r.last_pdf_download_time)}</span>
                           </div>
                        ) : (
                           <span className="text-xs text-slate-400 italic">No Downloads</span>
                        )}
                      </td>
                      <td className="py-4 text-sm text-slate-500 text-right whitespace-nowrap">
                        {formatDate(r.created_at || r.upload_timestamp)}
                      </td>
                    </tr>
                  ))}
                  {history.length === 0 && (
                    <tr>
                      <td colSpan="4" className="py-8 text-center text-slate-500">No recent resumes found.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

        </div>
      </main>
    </div>
  );
};

// Extracted Metric Card Component
const MetricCard = ({ title, value, icon, trend, color }) => {
  const bgColors = {
    blue: 'bg-blue-50',
    indigo: 'bg-indigo-50',
    purple: 'bg-purple-50',
    emerald: 'bg-emerald-50'
  };
  
  return (
    <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-4">
        <div className={`p-3 rounded-xl ${bgColors[color]}`}>
          {icon}
        </div>
        <span className="text-xs font-semibold text-emerald-600 bg-emerald-50 px-2 py-1 rounded-md">{trend}</span>
      </div>
      <div>
        <h4 className="text-slate-500 text-sm font-medium mb-1">{title}</h4>
        <h3 className="text-3xl font-bold text-slate-900">{value}</h3>
      </div>
    </div>
  );
};

export default AdminDashboard;
