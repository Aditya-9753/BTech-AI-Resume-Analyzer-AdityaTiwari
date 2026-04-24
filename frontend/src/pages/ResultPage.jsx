import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { requestAIFeedback } from '../api/aiApi';
import { downloadPDFReport, sendEmailReport } from '../api/analysisApi';
import AIFeedbackPanel from '../components/analysis/AIFeedbackPanel';
import ResumeRewriter from '../components/analysis/ResumeRewriter';
import JobInsightsPanel from '../components/analysis/JobInsightsPanel';
import ScoreComparison from '../components/analysis/ScoreComparison';
import Navbar from '../components/layout/Navbar';
import {
  BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, RadarChart,
  PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar
} from 'recharts';
import {
  Download, Copy, Check, Sparkles, FileText, ChevronRight,
  TrendingUp, Shield, Brain, AlertTriangle, Loader2, BarChart3, Target, Zap, PenTool, Mail, Send
} from 'lucide-react';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444'];

const ResultPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, token } = useAuth();

  let storedData = null;
  try {
    const raw = localStorage.getItem('lastAnalysis');
    storedData = raw && raw !== "undefined" ? JSON.parse(raw) : null;
  } catch (err) {
    storedData = null;
  }

  let result = location.state?.result || storedData;
  if (result && result.data && !result.match_score) {
    result = result.data;
  }

  const [activeTab, setActiveTab] = useState('overview');
  const [copied, setCopied] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const [loadingFeedback, setLoadingFeedback] = useState(false);
  const [feedbackError, setFeedbackError] = useState(null);
  const [downloadingPDF, setDownloadingPDF] = useState(false);
  const [emailingPDF, setEmailingPDF] = useState(false);
  const [email, setEmail] = useState('');
  const [emailSuccess, setEmailSuccess] = useState('');
  const [emailError, setEmailError] = useState('');
  const [showEmailInput, setShowEmailInput] = useState(false);

  React.useEffect(() => {
    if (user?.email) setEmail(user.email);
  }, [user]);

  const handleRequestFeedback = async () => {
    setFeedbackError(null);
    setFeedback(null);
    setLoadingFeedback(true);
    try {
      const analysisId = result?.analysis_id || result?.id || null;
      const payload = await requestAIFeedback({ analysisId, analysis: result, token });
      setFeedback(payload.data);
    } catch (err) {
      setFeedbackError(err.response?.data?.detail || err.message || 'Unable to fetch AI feedback.');
    } finally {
      setLoadingFeedback(false);
    }
  };

  const handleDownloadPDF = async () => {
    const analysisId = result?.analysis_id || result?.id || result?._id;
    if (!analysisId) {
      alert("Analysis ID not found. Please re-analyze your resume.");
      return;
    }
    setDownloadingPDF(true);
    try {
      const blob = await downloadPDFReport(analysisId, token);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `AI_Resume_Report_${analysisId}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.parentNode.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      console.error("PDF download error:", err);
      alert("Failed to download PDF report. Please try again.");
    } finally {
      setDownloadingPDF(false);
    }
  };

  const handleSendEmail = async () => {
    if (!email) {
      setEmailError("Please enter an email address.");
      return;
    }
    const analysisId = result?.analysis_id || result?.id || result?._id;
    if (!analysisId) {
      setEmailError("Analysis ID not found.");
      return;
    }
    
    setEmailingPDF(true);
    setEmailError('');
    setEmailSuccess('');
    
    try {
      await sendEmailReport(analysisId, email, token);
      setEmailSuccess("Email sent successfully!");
    } catch (err) {
      setEmailError(err.response?.data?.detail || "Failed to send email");
    } finally {
      setEmailingPDF(false);
    }
  };

  if (!result || result.match_score === undefined || result.match_score === null) {
    return (
      <div className="min-h-screen bg-slate-50">
        <Navbar />
        <div className="flex flex-col items-center justify-center mt-32">
          <div className="w-24 h-24 bg-blue-50 rounded-full flex items-center justify-center mb-6">
            <FileText size={40} className="text-blue-400" />
          </div>
          <h2 className="text-2xl font-bold text-slate-800 mb-2">No Analysis Found</h2>
          <p className="text-slate-500 mb-6">Upload a resume to get started with your AI analysis.</p>
          <button
            onClick={() => navigate('/upload')}
            className="px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold shadow-lg transition-all"
          >
            Upload Resume
          </button>
        </div>
      </div>
    );
  }

  const getScoreGrade = (score) => {
    if (score >= 90) return { grade: 'A+', color: 'from-emerald-400 to-emerald-600', bg: 'bg-emerald-50', text: 'text-emerald-700' };
    if (score >= 80) return { grade: 'A', color: 'from-emerald-400 to-emerald-600', bg: 'bg-emerald-50', text: 'text-emerald-700' };
    if (score >= 70) return { grade: 'B+', color: 'from-blue-400 to-blue-600', bg: 'bg-blue-50', text: 'text-blue-700' };
    if (score >= 60) return { grade: 'B', color: 'from-blue-400 to-blue-600', bg: 'bg-blue-50', text: 'text-blue-700' };
    if (score >= 50) return { grade: 'C+', color: 'from-amber-400 to-amber-600', bg: 'bg-amber-50', text: 'text-amber-700' };
    if (score >= 40) return { grade: 'C', color: 'from-amber-400 to-amber-600', bg: 'bg-amber-50', text: 'text-amber-700' };
    return { grade: 'D', color: 'from-red-400 to-red-600', bg: 'bg-red-50', text: 'text-red-700' };
  };

  const scoreGrade = getScoreGrade(result.match_score);

  const radarData = [
    { category: 'Skills', value: result.score_breakdown?.skills || 0 },
    { category: 'Experience', value: result.score_breakdown?.experience || 0 },
    { category: 'Education', value: result.score_breakdown?.education || 0 },
    { category: 'ATS', value: result.ats_score || 0 },
    { category: 'Semantic', value: result.semantic_score || 0 },
  ];

  const sectionScoreData = result.graph_data?.section_scores || result.graph_data?.score_chart || [];

  const skillPieData = [
    { name: 'Found', value: result.extracted_skills?.length || 0 },
    { name: 'Missing', value: result.missing_skills?.length || 0 },
  ];

  const copyToClipboard = () => {
    const text = `AI Resume Analysis\nMatch Score: ${result.match_score}%\nATS Score: ${result.ats_score}%\nMissing Skills: ${result.missing_skills?.join(', ')}\nSuggestions:\n${result.suggestions?.join('\n')}`;
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const tabs = [
    { key: 'overview', label: 'Overview', icon: BarChart3 },
    { key: 'breakdown', label: 'Score Breakdown', icon: Target },
    { key: 'skills', label: 'Skills Analysis', icon: Zap },
    { key: 'suggestions', label: 'AI Suggestions', icon: Sparkles },
    { key: 'rewriter', label: 'Rewriter', icon: PenTool },
    { key: 'insights', label: 'Market Insights', icon: TrendingUp },
  ];

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-800">
      <Navbar />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 mt-4">

        {/* SCORE COMPARISON */}
        <ScoreComparison analysisId={result?.analysis_id || result?.id || result?._id} token={token} />

        {/* HEADER */}
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-black text-slate-900 tracking-tight">Analysis Results</h1>
            <p className="text-slate-500 mt-1">
              Mode: <span className="font-semibold capitalize">{result.mode}</span>
              {result.job_level && <> • Level: <span className="font-semibold capitalize">{result.job_level}</span></>}
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <button
              onClick={copyToClipboard}
              className="flex items-center gap-2 px-5 py-2.5 bg-white border-2 border-slate-200 rounded-xl font-bold text-slate-700 hover:bg-slate-50 transition-all text-sm"
            >
              {copied ? <Check size={16} className="text-emerald-500" /> : <Copy size={16} />}
              {copied ? 'Copied!' : 'Copy Summary'}
            </button>
            <button
              onClick={handleRequestFeedback}
              disabled={loadingFeedback}
              className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-purple-500 to-purple-600 rounded-xl font-bold text-white shadow-lg shadow-purple-500/20 hover:shadow-purple-500/40 transition-all text-sm disabled:opacity-60"
            >
              {loadingFeedback ? <Loader2 size={16} className="animate-spin" /> : <Brain size={16} />}
              {loadingFeedback ? 'Generating...' : 'Get AI Feedback'}
            </button>
          </div>
        </div>

        {/* SCORE HERO CARD */}
        <div className="bg-white rounded-3xl shadow-sm border border-slate-100 p-8 mb-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
            {/* Score Circle */}
            <div className="flex justify-center">
              <div className={`relative w-52 h-52 rounded-full bg-gradient-to-br ${scoreGrade.color} flex items-center justify-center shadow-2xl`}>
                <div className="bg-white rounded-full w-[11.5rem] h-[11.5rem] flex flex-col items-center justify-center">
                  <div className="text-5xl font-black text-slate-800">{Math.round(result.match_score)}%</div>
                  <div className={`text-2xl font-black bg-gradient-to-r ${scoreGrade.color} text-transparent bg-clip-text`}>
                    {scoreGrade.grade}
                  </div>
                  <p className="text-xs text-slate-400 font-medium mt-1">Match Score</p>
                </div>
              </div>
            </div>

            {/* Score Metric Cards */}
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-2xl p-5 text-white shadow-lg shadow-blue-500/20">
                <div className="flex items-center gap-2 mb-2 opacity-80"><TrendingUp size={16} /> Overall Match</div>
                <p className="text-3xl font-black">{Math.round(result.match_score)}%</p>
              </div>
              <div className="bg-gradient-to-br from-emerald-500 to-emerald-600 rounded-2xl p-5 text-white shadow-lg shadow-emerald-500/20">
                <div className="flex items-center gap-2 mb-2 opacity-80"><Target size={16} /> Selection Prob.</div>
                <p className="text-3xl font-black">{Math.round(result.selection_probability || 0)}%</p>
              </div>
              <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-2xl p-5 text-white shadow-lg shadow-purple-500/20">
                <div className="flex items-center gap-2 mb-2 opacity-80"><Shield size={16} /> ATS Score</div>
                <p className="text-3xl font-black">{Math.round(result.ats_score || 0)}%</p>
              </div>
              <div className="bg-gradient-to-br from-amber-500 to-amber-600 rounded-2xl p-5 text-white shadow-lg shadow-amber-500/20">
                <div className="flex items-center gap-2 mb-2 opacity-80"><Brain size={16} /> Semantic</div>
                <p className="text-3xl font-black">{Math.round(result.semantic_score || 0)}%</p>
              </div>
            </div>
          </div>
        </div>

        {/* TABS */}
        <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
          {tabs.map((tab) => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`flex items-center gap-2 px-5 py-2.5 rounded-xl font-semibold text-sm whitespace-nowrap transition-all ${
                activeTab === tab.key
                  ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/20'
                  : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-50'
              }`}
            >
              <tab.icon size={16} /> {tab.label}
            </button>
          ))}
        </div>

        {/* TAB CONTENT */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 mb-8">

          {/* OVERVIEW - Radar */}
          {activeTab === 'overview' && (
            <div>
              <h3 className="text-lg font-bold text-slate-800 mb-6">Performance Radar</h3>
              <ResponsiveContainer width="100%" height={350}>
                <RadarChart data={radarData}>
                  <PolarGrid stroke="#e2e8f0" />
                  <PolarAngleAxis dataKey="category" tick={{ fontSize: 13, fill: '#64748b' }} />
                  <PolarRadiusAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Radar dataKey="value" stroke="#3b82f6" fill="#3b82f6" fillOpacity={0.15} strokeWidth={2} dot={{ r: 4, fill: '#3b82f6' }} />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* BREAKDOWN - Section Bar Chart */}
          {activeTab === 'breakdown' && (
            <div>
              <h3 className="text-lg font-bold text-slate-800 mb-6">Section-Wise Score Breakdown</h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={sectionScoreData}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                  <XAxis dataKey="label" stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                  <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={12} tickLine={false} axisLine={false} />
                  <Tooltip contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)' }} />
                  <Bar dataKey="value" radius={[8, 8, 0, 0]} barSize={50}>
                    {sectionScoreData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>

              {/* Section Score Progress Bars */}
              <div className="mt-8 space-y-4">
                {sectionScoreData.map((item, idx) => (
                  <div key={idx}>
                    <div className="flex justify-between mb-1">
                      <span className="text-sm font-semibold text-slate-700">{item.label}</span>
                      <span className="text-sm font-bold text-slate-900">{Math.round(item.value)}/100</span>
                    </div>
                    <div className="w-full bg-slate-100 rounded-full h-3">
                      <div
                        className="h-3 rounded-full transition-all duration-700"
                        style={{ width: `${item.value}%`, backgroundColor: COLORS[idx % COLORS.length] }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* SKILLS */}
          {activeTab === 'skills' && (
            <div>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Pie Chart */}
                <div>
                  <h3 className="text-lg font-bold text-slate-800 mb-4">Skills Distribution</h3>
                  <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                      <Pie data={skillPieData} dataKey="value" innerRadius={60} outerRadius={100} paddingAngle={5}>
                        <Cell fill="#10b981" />
                        <Cell fill="#ef4444" />
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                  <div className="flex justify-center gap-6 mt-2">
                    <span className="flex items-center gap-2 text-sm"><span className="w-3 h-3 bg-emerald-500 rounded-full" /> Found ({result.extracted_skills?.length || 0})</span>
                    <span className="flex items-center gap-2 text-sm"><span className="w-3 h-3 bg-red-500 rounded-full" /> Missing ({result.missing_skills?.length || 0})</span>
                  </div>
                </div>

                {/* Skill Tags */}
                <div>
                  <h3 className="text-lg font-bold text-slate-800 mb-4">Detected Skills</h3>
                  <div className="flex flex-wrap gap-2 mb-6">
                    {result.extracted_skills?.map((s, i) => (
                      <span key={i} className="px-3 py-1.5 bg-emerald-50 text-emerald-700 rounded-full text-xs font-bold border border-emerald-200">
                        {s}
                      </span>
                    ))}
                  </div>

                  {result.missing_skills?.length > 0 && (
                    <>
                      <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2">
                        <AlertTriangle size={18} className="text-red-500" /> Missing Skills
                      </h3>
                      <div className="flex flex-wrap gap-2">
                        {result.missing_skills.map((s, i) => (
                          <span key={i} className="px-3 py-1.5 bg-red-50 text-red-700 rounded-full text-xs font-bold border border-red-200">
                            {s}
                          </span>
                        ))}
                      </div>
                    </>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* SUGGESTIONS */}
          {activeTab === 'suggestions' && (
            <div>
              <h3 className="text-lg font-bold text-slate-800 mb-6 flex items-center gap-2">
                <Sparkles size={20} className="text-purple-500" /> AI-Powered Recommendations
              </h3>
              <div className="space-y-3">
                {result.suggestions?.map((s, i) => (
                  <div key={i} className="flex items-start gap-4 p-4 bg-slate-50 rounded-xl border border-slate-100 hover:border-blue-200 transition-colors">
                    <div className="flex-shrink-0 w-8 h-8 bg-blue-50 text-blue-600 rounded-full flex items-center justify-center font-bold text-sm">
                      {i + 1}
                    </div>
                    <p className="text-sm text-slate-700 leading-relaxed mt-1">{s}</p>
                  </div>
                ))}
              </div>

              {/* Section-specific suggestions */}
              {result.section_suggestions && Object.keys(result.section_suggestions).length > 0 && (
                <div className="mt-8">
                  <h4 className="text-md font-bold text-slate-700 mb-4">Section Improvement Tips</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {Object.entries(result.section_suggestions).map(([section, tips]) => (
                      <div key={section} className="p-4 bg-white rounded-xl border border-slate-200">
                        <h5 className="font-bold text-slate-800 capitalize mb-2">{section}</h5>
                        {tips.map((tip, idx) => (
                          <p key={idx} className="text-sm text-slate-600 mb-1">{tip}</p>
                        ))}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* REWRITER */}
          {activeTab === 'rewriter' && (
            <ResumeRewriter analysisId={result?.analysis_id || result?.id || result?._id} token={token} />
          )}

          {/* INSIGHTS */}
          {activeTab === 'insights' && (
            <JobInsightsPanel analysisId={result?.analysis_id || result?.id || result?._id} token={token} />
          )}
        </div>

        {/* REPORT CARD */}
        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 mb-8">
          <h3 className="text-lg font-bold text-slate-800 mb-4 flex items-center gap-2"><FileText size={20} className="text-blue-500" /> 📄 Get Your Report</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-blue-200 rounded-xl p-6 flex flex-col items-center justify-center text-center hover:bg-blue-50 transition-colors">
              <Download size={32} className="text-blue-500 mb-2" />
              <h4 className="font-bold text-slate-800">Download PDF</h4>
              <p className="text-xs text-slate-500 mb-4">Get a detailed PDF report of your analysis.</p>
              <button 
                onClick={handleDownloadPDF} 
                disabled={downloadingPDF} 
                className="px-6 py-2.5 w-full bg-blue-600 text-white font-bold rounded-xl hover:bg-blue-700 transition flex items-center justify-center gap-2 disabled:opacity-50"
              >
                {downloadingPDF ? <Loader2 size={16} className="animate-spin" /> : null}
                {downloadingPDF ? 'Generating...' : 'Download Report'}
              </button>
            </div>
            
            <div className={`border ${showEmailInput ? 'border-amber-300' : 'border-emerald-200'} rounded-xl p-6 flex flex-col items-center justify-center text-center transition-colors`}>
              <Mail size={32} className={`${showEmailInput ? 'text-amber-500' : 'text-emerald-500'} mb-2`} />
              <h4 className="font-bold text-slate-800">Email Report</h4>
              <p className="text-xs text-slate-500 mb-4">Send the report directly to your inbox.</p>
              
              {!showEmailInput ? (
                <button 
                  onClick={() => setShowEmailInput(true)} 
                  className="px-6 py-2.5 w-full bg-emerald-600 text-white font-bold rounded-xl hover:bg-emerald-700 transition"
                >
                  Send to Email
                </button>
              ) : (
                <div className="w-full flex gap-2">
                  <input 
                    type="email" 
                    value={email} 
                    onChange={(e)=>setEmail(e.target.value)} 
                    className="flex-1 p-2 border border-slate-200 rounded-xl text-sm" 
                    placeholder="Your email address" 
                  />
                  <button 
                    onClick={handleSendEmail} 
                    disabled={emailingPDF} 
                    className="px-4 py-2 bg-emerald-600 text-white font-bold rounded-xl hover:bg-emerald-700 disabled:opacity-50 flex items-center justify-center"
                  >
                    {emailingPDF ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                  </button>
                </div>
              )}
              {emailSuccess && <p className="text-emerald-600 text-xs mt-3 font-bold">{emailSuccess}</p>}
              {emailError && <p className="text-red-600 text-xs mt-3 font-bold">{emailError}</p>}
            </div>
          </div>
        </div>

        {/* BOTTOM ACTION BAR */}
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div className="flex gap-3 flex-wrap">
            <button
              onClick={() => navigate('/upload')}
              className="flex items-center gap-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold shadow-lg shadow-blue-600/20 transition-all text-sm"
            >
              <FileText size={16} /> Upload New Resume
            </button>
            <button
              onClick={() => navigate('/history')}
              className="flex items-center gap-2 px-6 py-2.5 bg-white border-2 border-slate-200 text-slate-700 rounded-xl font-bold hover:bg-slate-50 transition-all text-sm"
            >
              View History <ChevronRight size={16} />
            </button>
            <button
              onClick={() => navigate('/user-dashboard')}
              className="flex items-center gap-2 px-6 py-2.5 bg-white border-2 border-slate-200 text-slate-700 rounded-xl font-bold hover:bg-slate-50 transition-all text-sm"
            >
              Dashboard <ChevronRight size={16} />
            </button>
          </div>
          {feedbackError && (
            <div className="rounded-xl bg-red-50 border border-red-200 p-3 text-sm text-red-700">
              {feedbackError}
            </div>
          )}
        </div>

        {feedback && <div className="mt-6"><AIFeedbackPanel feedback={feedback} /></div>}
      </main>
    </div>
  );
};

export default ResultPage;