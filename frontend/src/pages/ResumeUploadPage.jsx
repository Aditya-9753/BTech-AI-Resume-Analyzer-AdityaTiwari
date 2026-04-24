import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { analyzeResume } from '../api/analysisApi';
import Navbar from '../components/layout/Navbar';
import {
  Upload, FileText, Zap, Target, Brain, Sparkles,
  Loader2, CheckCircle2, AlertCircle, ChevronRight, ArrowLeft
} from 'lucide-react';

const ROLES = [
  { id: 'internship', name: 'Internship', icon: '🎓', desc: 'Student / trainee' },
  { id: 'fresher',    name: 'Fresher',    icon: '🌱', desc: '0–1 yr experience' },
  { id: 'junior',     name: 'Junior',     icon: '💼', desc: '1–3 yrs experience' },
  { id: 'mid_level',  name: 'Mid-Level',  icon: '⭐', desc: '3–5 yrs experience' },
  { id: 'senior',     name: 'Senior',     icon: '🚀', desc: '5–8 yrs experience' },
  { id: 'team_lead',  name: 'Team Lead',  icon: '🏆', desc: 'Leading a team' },
  { id: 'manager',    name: 'Manager',    icon: '👔', desc: 'Management role' },
];

const DOMAINS = [
  'Software Development', 'Data Science / AI', 'UI/UX Design',
  'DevOps / Cloud', 'Product Management', 'Marketing',
  'Finance / Accounting', 'HR / Operations', 'Sales',
  'Content Writing', 'Cybersecurity', 'Business Analyst',
];

const SUB_OPTIONS = {
  internship: ['Summer Internship', '6-month Internship', 'Remote Internship', 'PPO wali Internship', 'Research Intern', 'Part-time'],
  fresher:    ['Full-time', 'Remote / WFH', 'Hybrid', 'Startup', 'MNC', 'Government / PSU'],
  junior:     ['Individual Contributor', 'Startup', 'Product Company', 'Service Company', 'Remote', 'Contract'],
  mid_level:  ['Tech Lead Track', 'Senior IC Track', 'Product Company', 'Startup', 'Remote'],
  senior:     ['Senior Dev', 'Tech Lead', 'Staff Engineer', 'Principal Engineer', 'Architect'],
  team_lead:  ['Engineering Lead', 'Scrum Master', 'Tech Lead', 'Delivery Lead'],
  manager:    ['Engineering Manager', 'Product Manager', 'Project Manager', 'Operations Manager'],
};

const GOALS = [
  { id: 'ats',        label: 'ATS Score',           icon: '🛡️' },
  { id: 'skills',     label: 'Skills Match',         icon: '🎯' },
  { id: 'projects',   label: 'Projects Highlight',   icon: '🔨' },
  { id: 'formatting', label: 'Formatting',           icon: '📐' },
  { id: 'summary',    label: 'Summary / Objective',  icon: '📝' },
  { id: 'keywords',   label: 'Keywords',             icon: '🔑' },
];

const StepBar = ({ current }) => (
  <div className="flex items-center gap-2 mb-8">
    {['Role', 'Domain', 'Details', 'Upload'].map((label, i) => {
      const s = i + 1;
      return (
        <React.Fragment key={s}>
          <div className="flex flex-col items-center gap-1">
            <div className={`w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold transition-all
              ${current === s ? 'bg-blue-600 text-white shadow-lg shadow-blue-200'
                : current > s ? 'bg-emerald-500 text-white'
                : 'bg-slate-100 text-slate-400'}`}>
              {current > s ? '✓' : s}
            </div>
            <span className={`text-[10px] font-semibold hidden sm:block
              ${current === s ? 'text-blue-600' : current > s ? 'text-emerald-500' : 'text-slate-400'}`}>
              {label}
            </span>
          </div>
          {s < 4 && <div className={`flex-1 h-1 rounded-full mb-4 ${current > s ? 'bg-emerald-400' : 'bg-slate-100'}`} />}
        </React.Fragment>
      );
    })}
  </div>
);

const Chip = ({ label, selected, onClick, icon }) => (
  <button
    type="button"
    onClick={onClick}
    className={`px-3 py-1.5 rounded-full text-xs font-semibold border transition-all
      ${selected
        ? 'bg-blue-600 text-white border-blue-600 shadow-sm'
        : 'bg-white text-slate-600 border-slate-200 hover:border-blue-300 hover:text-blue-600'}`}
  >
    {icon && <span className="mr-1">{icon}</span>}{label}
  </button>
);

const ResumeUploadPage = () => {
  const navigate = useNavigate();
  const { token } = useAuth();

  const [step, setStep] = useState(1);
  const [selectedRole, setSelectedRole] = useState(null);
  const [selectedDomains, setSelectedDomains] = useState([]);
  const [selectedSubs, setSelectedSubs] = useState([]);
  const [selectedGoals, setSelectedGoals] = useState([]);
  const [useJobDesc, setUseJobDesc] = useState(false);
  const [jobDescription, setJobDescription] = useState('');
  const [file, setFile] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  const toggle = (list, setList, item) =>
    setList(list.includes(item) ? list.filter(x => x !== item) : [...list, item]);

  const handleDrag = (e) => {
    e.preventDefault(); e.stopPropagation();
    setDragActive(e.type === 'dragenter' || e.type === 'dragover');
  };
  const handleDrop = (e) => {
    e.preventDefault(); e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files?.[0]) { setFile(e.dataTransfer.files[0]); setError(null); }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) { setError('Please select a resume file.'); return; }
    setLoading(true); setError(null);
    try {
      setSuccess('Analyzing your resume with AI...');
      const contextLabel = [
        selectedRole,
        selectedDomains.join('+'),
        selectedSubs.join('+'),
        selectedGoals.join('+'),
      ].filter(Boolean).join('|');

      const payload = await analyzeResume({
        file,
        mode: selectedRole ? 'job-level' : 'normal',
        job_level: selectedRole || null,
        extra: {
          domains: selectedDomains,
          sub_types: selectedSubs,
          goals: selectedGoals,
          context_label: contextLabel,
          job_description: useJobDesc ? jobDescription : null,
        },
        token,
      });
      setSuccess('Analysis complete! Redirecting...');
      setTimeout(() => {
        localStorage.setItem('lastAnalysis', JSON.stringify(payload.data));
        navigate('/result', { state: { result: payload.data } });
      }, 800);
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Analysis failed. Please try again.');
      setSuccess(null);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-800">
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 mt-4">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-black text-slate-900 mb-2">Upload & Analyze Your Resume</h1>
          <p className="text-slate-500">Get role-specific AI feedback in 4 easy steps</p>
        </div>

        <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 sm:p-8">
          <StepBar current={step} />

          {/* ── STEP 1: Role ── */}
          {step === 1 && (
            <div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
                <button
                  type="button"
                  onClick={() => { setSelectedRole(null); setStep(4); }}
                  className="p-6 rounded-2xl border-2 border-slate-100 bg-slate-50 hover:border-emerald-400 hover:bg-emerald-50 transition-all text-left group"
                >
                  <div className="w-12 h-12 rounded-xl bg-emerald-100 flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
                    <Zap className="text-emerald-600" size={24} />
                  </div>
                  <h3 className="text-lg font-bold text-slate-800">Quick Normal Analysis</h3>
                  <p className="text-sm text-slate-500 mt-1">Direct upload, standard scoring, and general AI feedback.</p>
                </button>

                <div className="p-6 rounded-2xl border-2 border-blue-100 bg-blue-50/50 flex flex-col justify-center">
                  <div className="w-12 h-12 rounded-xl bg-blue-100 flex items-center justify-center mb-4">
                    <Brain className="text-blue-600" size={24} />
                  </div>
                  <h3 className="text-lg font-bold text-slate-800">Advanced AI Analysis</h3>
                  <p className="text-sm text-slate-500 mt-1">Role-specific tailoring, domain context, and goal-driven insights.</p>
                </div>
              </div>

              <div className="pt-6 border-t border-slate-100">
                <p className="text-sm font-semibold text-slate-500 mb-4">Or select a role level for advanced analysis:</p>
                <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3 mb-6">
                  {ROLES.map(role => (
                    <button key={role.id} type="button"
                      onClick={() => { setSelectedRole(role.id); setSelectedSubs([]); setStep(2); }}
                      className={`p-4 rounded-xl border-2 text-center transition-all hover:shadow-md
                        ${selectedRole === role.id ? 'border-blue-500 bg-blue-50' : 'border-slate-100 bg-slate-50 hover:border-blue-200'}`}>
                      <div className="text-2xl mb-1">{role.icon}</div>
                      <p className="font-bold text-sm text-slate-800">{role.name}</p>
                      <p className="text-[10px] text-slate-400 mt-0.5">{role.desc}</p>
                    </button>
                  ))}
                </div>
                <div className="flex justify-end">
                  <button type="button" disabled={!selectedRole} onClick={() => setStep(2)}
                    className="px-6 py-2.5 bg-blue-600 text-white rounded-xl font-bold text-sm disabled:bg-slate-200 disabled:text-slate-400 hover:bg-blue-700 transition-colors">
                    Next →
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* ── STEP 2: Domain ── */}
          {step === 2 && (
            <div>
              <p className="text-sm font-semibold text-slate-500 mb-4">Kis domain mein job chahiye? (multiple select kar sakte ho)</p>
              <div className="flex flex-wrap gap-2 mb-6">
                {DOMAINS.map(d => (
                  <Chip key={d} label={d}
                    selected={selectedDomains.includes(d)}
                    onClick={() => toggle(selectedDomains, setSelectedDomains, d)} />
                ))}
              </div>
              <div className="flex justify-between">
                <button type="button" onClick={() => setStep(1)}
                  className="flex items-center gap-1 px-4 py-2 text-slate-500 hover:text-slate-700 text-sm font-semibold">
                  <ArrowLeft size={14} /> Back
                </button>
                <button type="button" onClick={() => setStep(3)}
                  className="px-6 py-2.5 bg-blue-600 text-white rounded-xl font-bold text-sm hover:bg-blue-700 transition-colors">
                  Next →
                </button>
              </div>
            </div>
          )}

          {/* ── STEP 3: Sub-type + Goals ── */}
          {step === 3 && (
            <div className="space-y-6">
              {SUB_OPTIONS[selectedRole] && (
                <div>
                  <p className="text-sm font-semibold text-slate-500 mb-3">Work preference / type chunein</p>
                  <div className="flex flex-wrap gap-2">
                    {SUB_OPTIONS[selectedRole].map(s => (
                      <Chip key={s} label={s}
                        selected={selectedSubs.includes(s)}
                        onClick={() => toggle(selectedSubs, setSelectedSubs, s)} />
                    ))}
                  </div>
                </div>
              )}
              <div>
                <p className="text-sm font-semibold text-slate-500 mb-3">Resume  (optional)</p>
                <div className="flex flex-wrap gap-2">
                  {GOALS.map(g => (
                    <Chip key={g.id} label={g.label} icon={g.icon}
                      selected={selectedGoals.includes(g.id)}
                      onClick={() => toggle(selectedGoals, setSelectedGoals, g.id)} />
                  ))}
                </div>
              </div>
              <div className="flex justify-between">
                <button type="button" onClick={() => setStep(2)}
                  className="flex items-center gap-1 px-4 py-2 text-slate-500 hover:text-slate-700 text-sm font-semibold">
                  <ArrowLeft size={14} /> Back
                </button>
                <button type="button" onClick={() => setStep(4)}
                  className="px-6 py-2.5 bg-blue-600 text-white rounded-xl font-bold text-sm hover:bg-blue-700 transition-colors">
                  Next →
                </button>
              </div>
            </div>
          )}

          {/* ── STEP 4: Upload ── */}
          {step === 4 && (
            <form onSubmit={handleSubmit} className="space-y-5">
              {/* Context badges */}
              <div className="flex flex-wrap items-center gap-2">
                {selectedRole ? (
                  <div className="flex flex-wrap gap-2 p-3 bg-blue-50 rounded-xl border border-blue-100 flex-1">
                    <span className="text-xs font-bold text-blue-700 bg-blue-100 px-2 py-1 rounded-full">
                      {ROLES.find(r => r.id === selectedRole)?.name}
                    </span>
                    {selectedDomains.map(d => (
                      <span key={d} className="text-xs text-indigo-700 bg-indigo-50 border border-indigo-100 px-2 py-1 rounded-full">{d}</span>
                    ))}
                    {selectedSubs.map(s => (
                      <span key={s} className="text-xs text-purple-700 bg-purple-50 border border-purple-100 px-2 py-1 rounded-full">{s}</span>
                    ))}
                    {selectedGoals.map(g => (
                      <span key={g} className="text-xs text-emerald-700 bg-emerald-50 border border-emerald-100 px-2 py-1 rounded-full">
                        {GOALS.find(x => x.id === g)?.label}
                      </span>
                    ))}
                  </div>
                ) : (
                  <div className="flex-1 p-3 bg-emerald-50 rounded-xl border border-emerald-100">
                    <span className="text-xs font-bold text-emerald-700 bg-emerald-100 px-3 py-1 rounded-full">
                      Standard Normal Analysis Mode
                    </span>
                  </div>
                )}
                <button
                  type="button"
                  onClick={() => setUseJobDesc(!useJobDesc)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold border transition-all ${
                    useJobDesc ? 'bg-amber-100 border-amber-300 text-amber-700 shadow-sm' : 'bg-slate-50 border-slate-200 text-slate-500'
                  }`}
                >
                  {useJobDesc ? '✓ Job Desc Added' : '+ Add Job Description'}
                </button>
              </div>

              {useJobDesc && (
                <div className="space-y-2 animate-in fade-in slide-in-from-top-2 duration-300">
                  <p className="text-xs font-semibold text-slate-500">Paste Job Description here for matching (Optional):</p>
                  <textarea
                    value={jobDescription}
                    onChange={(e) => setJobDescription(e.target.value)}
                    placeholder="Paste the job post here..."
                    className="w-full h-24 p-3 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:ring-2 focus:ring-amber-400 focus:border-transparent outline-none transition-all placeholder:text-slate-300"
                  />
                </div>
              )}

              {/* Drop zone */}
              <div
                onDragEnter={handleDrag} onDragLeave={handleDrag}
                onDragOver={handleDrag} onDrop={handleDrop}
                onClick={() => document.getElementById('fileInputMain').click()}
                className={`border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all
                  ${dragActive ? 'border-blue-500 bg-blue-50'
                    : file ? 'border-emerald-400 bg-emerald-50'
                    : 'border-slate-200 hover:border-blue-300 hover:bg-slate-50'}`}>
                <div className={`w-20 h-20 rounded-full mx-auto flex items-center justify-center mb-4
                  ${file ? 'bg-emerald-100' : 'bg-blue-50'}`}>
                  {file ? <CheckCircle2 size={36} className="text-emerald-500" />
                        : <Upload size={36} className="text-blue-500" />}
                </div>
                <p className={`font-bold ${file ? 'text-emerald-700' : 'text-slate-700'}`}>
                  {file ? file.name : 'Resume  drop and click here to upload'}
                </p>
                <p className="text-xs text-slate-400 mt-2">PDF, DOC, DOCX • Max 25MB</p>
                <input id="fileInputMain" type="file" accept=".pdf,.docx,.doc" className="hidden"
                  onChange={e => { if (e.target.files?.[0]) { setFile(e.target.files[0]); setError(null); } }} />
              </div>

              {error && (
                <div className="flex items-center gap-3 bg-red-50 text-red-700 border border-red-200 rounded-xl p-4">
                  <AlertCircle size={18} className="flex-shrink-0" />
                  <p className="text-sm font-medium">{error}</p>
                </div>
              )}
              {success && (
                <div className="flex items-center gap-3 bg-emerald-50 text-emerald-700 border border-emerald-200 rounded-xl p-4">
                  <CheckCircle2 size={18} className="flex-shrink-0" />
                  <p className="text-sm font-medium">{success}</p>
                </div>
              )}

              <div className="flex justify-between items-center">
                <button type="button"
                  onClick={() => selectedRole ? setStep(3) : setStep(1)}
                  className="flex items-center gap-1 px-4 py-2 text-slate-500 hover:text-slate-700 text-sm font-semibold">
                  <ArrowLeft size={14} /> Back
                </button>
                <button type="submit" disabled={loading || !file}
                  className="px-8 py-3.5 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 text-white font-bold text-base
                    shadow-xl shadow-blue-600/20 hover:shadow-blue-600/40 transition-all
                    disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2">
                  {loading
                    ? <><Loader2 size={20} className="animate-spin" /> Analyzing...</>
                    : <><Sparkles size={20} /> Start AI Analysis</>}
                </button>
              </div>
            </form>
          )}
        </div>

        {/* Info cards */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6">
          {[
            { icon: Zap,      color: 'text-blue-500 bg-blue-50',    title: 'Instant Score',     desc: 'Match + ATS + Semantic' },
            { icon: Target,   color: 'text-purple-500 bg-purple-50', title: 'Role-Specific',    desc: 'Tailored to your level' },
            { icon: Brain,    color: 'text-emerald-500 bg-emerald-50', title: 'AI Feedback',    desc: 'Gemini-powered insights' },
            { icon: FileText, color: 'text-amber-500 bg-amber-50',   title: 'PDF Report',       desc: 'Download & share' },
          ].map((item, idx) => (
            <div key={idx} className="bg-white rounded-xl border border-slate-100 p-4 flex items-start gap-3">
              <div className={`p-2 rounded-lg flex-shrink-0 ${item.color}`}>
                <item.icon size={16} />
              </div>
              <div>
                <p className="font-bold text-slate-800 text-xs">{item.title}</p>
                <p className="text-[10px] text-slate-400 mt-0.5">{item.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
};

export default ResumeUploadPage;
