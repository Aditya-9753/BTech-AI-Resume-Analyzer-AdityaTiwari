import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { 
  getAdminDashboard, 
  getAdminMatchScoreDistribution,
  getAdminSkillGaps,
  getAdminUploadsChart,
  getAdminAIFeedbackUsage
} from '../../api/adminApi';
import PremiumAdminSidebar from '../../components/admin/PremiumAdminSidebar';
import Loader from '../../components/common/Loader';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  AreaChart, Area, PieChart, Pie, Cell, LineChart, Line 
} from 'recharts';
import { Brain, Users, FileText, TrendingUp, Sparkles, Activity, ShieldCheck, Cpu } from 'lucide-react';

const COLORS = ['#8b5cf6', '#3b82f6', '#10b981', '#f59e0b', '#ef4444'];

const MetricCard = ({ title, value, subtitle, icon: Icon, gradient, shadow }) => (
  <div className={`relative overflow-hidden bg-white rounded-[24px] p-6 border border-slate-100 shadow-sm hover:${shadow} transition-all duration-300 group`}>
    <div className={`absolute -right-6 -top-6 w-24 h-24 bg-gradient-to-br ${gradient} rounded-full opacity-10 group-hover:scale-150 transition-transform duration-500`}></div>
    <div className="flex justify-between items-start relative z-10">
      <div>
        <h3 className="text-sm font-bold text-slate-500 uppercase tracking-wider mb-2">{title}</h3>
        <div className="text-4xl font-black text-slate-800 mb-1">{value}</div>
        {subtitle && <p className="text-xs font-semibold text-slate-400">{subtitle}</p>}
      </div>
      <div className={`w-14 h-14 rounded-2xl bg-gradient-to-br ${gradient} flex items-center justify-center shadow-lg shadow-black/5 text-white`}>
        <Icon size={24} />
      </div>
    </div>
  </div>
);

const AnalyticsPage = () => {
  const { token } = useAuth();
  const [data, setData] = useState({
    summary: {},
    scoreDist: [],
    skillGaps: [],
    uploads: [],
    aiUsage: []
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchStats = async () => {
      try {
        if (token) {
          const [dashData, distData, gapData, uploadData, aiUsageData] = await Promise.all([
            getAdminDashboard(),
            getAdminMatchScoreDistribution(),
            getAdminSkillGaps(5),
            getAdminUploadsChart(30),
            getAdminAIFeedbackUsage()
          ]);

          setData({
            summary: dashData.data?.summary || {},
            scoreDist: distData.data || [],
            skillGaps: gapData.data || [],
            uploads: uploadData.data || [],
            aiUsage: aiUsageData.data || []
          });
        }
      } catch (err) {
        setError('Failed to load advanced analytics panel.');
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, [token]);

  if (loading) return <Loader fullScreen />;

  return (
    <div className="flex h-screen bg-slate-50/50 overflow-hidden font-sans text-slate-800">
      <PremiumAdminSidebar />

      <main className="flex-1 overflow-y-auto w-full relative">
        <div className="absolute top-0 inset-x-0 h-64 bg-gradient-to-b from-blue-900 via-indigo-900 to-transparent -z-10 pointer-events-none"></div>
        
        <div className="max-w-7xl mx-auto p-8">
          <div className="mb-8 pt-4">
            <h1 className="text-4xl font-black text-white tracking-tight drop-shadow-md">System Intelligence</h1>
            <p className="text-indigo-200 mt-2 font-medium">Deep analytics into candidate performance and AI engagement.</p>
          </div>

          {error && (
            <div className="bg-red-500/10 border border-red-500/20 backdrop-blur-sm text-red-200 p-4 rounded-xl mb-6 flex items-center gap-2">
              <Activity size={20} /> {error}
            </div>
          )}

          {/* Top Metrics Row */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8 mt-12">
            <MetricCard 
              title="Total Resumes" 
              value={data.summary.total_resumes || 0} 
              subtitle="Processed across network"
              icon={FileText}
              gradient="from-blue-500 to-indigo-600"
              shadow="shadow-blue-500/10"
            />
            <MetricCard 
              title="Avg Match Score" 
              value={`${Math.round(data.summary.average_score || 0)}%`} 
              subtitle="Global performance benchmark"
              icon={TrendingUp}
              gradient="from-emerald-400 to-teal-500"
              shadow="shadow-emerald-500/10"
            />
            <MetricCard 
              title="AI Feedbacks" 
              value={data.summary.total_ai_feedbacks || 0} 
              subtitle="Total AI strategy invocations"
              icon={Cpu}
              gradient="from-purple-500 to-pink-600"
              shadow="shadow-purple-500/10"
            />
            <MetricCard 
              title="Active Users" 
              value={data.summary.total_users || 0} 
              subtitle="Registered candidates"
              icon={Users}
              gradient="from-amber-400 to-orange-500"
              shadow="shadow-amber-500/10"
            />
          </div>

          {/* Charts Row 1 */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
            <div className="lg:col-span-2 bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-indigo-50 rounded-xl text-indigo-600"><Activity size={20} /></div>
                <h3 className="text-lg font-bold text-slate-800">Upload Velocity (30 Days)</h3>
              </div>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={data.uploads}>
                    <defs>
                      <linearGradient id="colorUploads" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="date" stroke="#94a3b8" tickLine={false} axisLine={false} tick={{fontSize: 12}} />
                    <YAxis stroke="#94a3b8" tickLine={false} axisLine={false} tick={{fontSize: 12}} />
                    <Tooltip contentStyle={{ borderRadius: '16px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }} />
                    <Area type="monotone" dataKey="uploads" stroke="#8b5cf6" strokeWidth={3} fillOpacity={1} fill="url(#colorUploads)" />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-emerald-50 rounded-xl text-emerald-600"><ShieldCheck size={20} /></div>
                <h3 className="text-lg font-bold text-slate-800">Match Score Tiers</h3>
              </div>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data.scoreDist}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={90}
                      paddingAngle={5}
                      dataKey="count"
                      nameKey="range"
                    >
                      {data.scoreDist.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <div className="flex flex-wrap justify-center gap-2 mt-2">
                {data.scoreDist.map((entry, index) => (
                   <div key={index} className="flex items-center gap-1.5 text-xs font-semibold text-slate-600">
                     <span className="w-2.5 h-2.5 rounded-full" style={{backgroundColor: COLORS[index % COLORS.length]}}></span>
                     {entry.range}
                   </div>
                ))}
              </div>
            </div>
          </div>

          {/* Charts Row 2 */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-amber-50 rounded-xl text-amber-600"><Sparkles size={20} /></div>
                <h3 className="text-lg font-bold text-slate-800">Critical Skill Gaps</h3>
              </div>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.skillGaps} layout="vertical" margin={{ left: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={true} vertical={false} stroke="#f1f5f9" />
                    <XAxis type="number" stroke="#94a3b8" tickLine={false} axisLine={false} />
                    <YAxis dataKey="skill" type="category" stroke="#64748b" tickLine={false} axisLine={false} tick={{fontSize: 12, fontWeight: 600}} width={100} />
                    <Tooltip cursor={{fill: '#f8fafc'}} contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }} />
                    <Bar dataKey="gap_count" fill="#10b981" radius={[0, 6, 6, 0]} barSize={24} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="bg-gradient-to-br from-indigo-900 to-purple-900 rounded-3xl p-8 relative overflow-hidden text-white flex flex-col justify-center">
               <div className="absolute top-0 right-0 w-64 h-64 bg-white/5 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>
               <Brain size={48} className="text-indigo-300 mb-6" />
               <h3 className="text-3xl font-black mb-3">AI Intelligence Active</h3>
               <p className="text-indigo-200 text-sm leading-relaxed mb-8 max-w-sm">
                 The platform has successfully augmented user resumes through dynamic feedback rendering. The AI is continuously learning and mapping keyword semantics.
               </p>
               <div className="inline-flex items-center gap-3 bg-white/10 px-5 py-3 rounded-2xl w-fit backdrop-blur-sm border border-white/10">
                 <div className="w-3 h-3 bg-emerald-400 rounded-full animate-pulse"></div>
                 <span className="font-bold tracking-wider text-sm text-indigo-50">GEMINI ENGINE ONLINE</span>
               </div>
            </div>
          </div>

          {/* Charts Row 3: AI Feedback Usage */}
          <div className="grid grid-cols-1 mb-8">
            <div className="bg-white rounded-3xl p-6 shadow-sm border border-slate-100">
              <div className="flex items-center gap-3 mb-6">
                <div className="p-2 bg-purple-50 rounded-xl text-purple-600"><Cpu size={20} /></div>
                <h3 className="text-lg font-bold text-slate-800">AI Feedback Engagement by User</h3>
              </div>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.aiUsage} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                    <XAxis dataKey="user" stroke="#94a3b8" tickLine={false} axisLine={false} tick={{fontSize: 12}} />
                    <YAxis stroke="#94a3b8" tickLine={false} axisLine={false} tick={{fontSize: 12}} />
                    <Tooltip cursor={{fill: '#f8fafc'}} contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }} />
                    <Bar dataKey="feedbacks" fill="url(#colorFeedbacks)" radius={[6, 6, 0, 0]} barSize={50} name="AI Insights Requested" >
                      {data.aiUsage.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={`url(#colorFeedbacks)`} />
                      ))}
                    </Bar>
                    <defs>
                      <linearGradient id="colorFeedbacks" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.9}/>
                        <stop offset="95%" stopColor="#c084fc" stopOpacity={0.9}/>
                      </linearGradient>
                    </defs>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

        </div>
      </main>
    </div>
  );
};

export default AnalyticsPage;
