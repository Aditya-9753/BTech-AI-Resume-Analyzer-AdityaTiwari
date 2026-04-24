import React from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { motion } from "framer-motion";
import { 
  Cpu, BarChart3, Target, Lightbulb, 
  Zap, ShieldCheck, ArrowRight, CheckCircle2,
  Layers, MousePointer2
} from "lucide-react";

const HomePage = () => {
  const navigate = useNavigate();
  const { token, handleLogout } = useAuth();

  const features = [
    { icon: <Cpu className="w-8 h-8 text-blue-400" />, title: "AI Analysis", description: "Deep NLP models analyze your resume structure and content." },
    { icon: <BarChart3 className="w-8 h-8 text-purple-400" />, title: "Live Reports", description: "Real-time breakdown of your strengths and weaknesses." },
    { icon: <Target className="w-8 h-8 text-pink-400" />, title: "Job Matching", description: "Instantly compare your profile with any job description." },
    { icon: <Lightbulb className="w-8 h-8 text-yellow-400" />, title: "Smart Fixes", description: "Get word-by-word suggestions to improve your impact." },
    { icon: <Zap className="w-8 h-8 text-orange-400" />, title: "Fast Sync", description: "Upload and get results in under 10 seconds." },
    { icon: <ShieldCheck className="w-8 h-8 text-emerald-400" />, title: "ATS Proof", description: "Optimization techniques that bypass automated filters." },
  ];

  const isAdmin = useAuth().user?.role === 'admin';
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-[#020617] text-slate-200 selection:bg-blue-500/30 overflow-x-hidden">
      
      {/* --- Navbar (Glassmorphic Dark) --- */}
      <nav className="bg-[#020617]/80 backdrop-blur-xl sticky top-0 z-50 border-b border-slate-800/50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex items-center gap-2">
            <div className="bg-gradient-to-br from-blue-600 to-purple-600 p-2 rounded-xl shadow-lg shadow-blue-500/20">
              <Layers className="text-white w-6 h-6" />
            </div>
            <h1 className="text-xl font-bold text-white tracking-tight">AI Resume <span className="text-blue-500">Pro</span></h1>
          </motion.div>

          <div className="flex items-center gap-4">
            {token ? (
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-2 bg-slate-800/50 px-3 py-1.5 rounded-full border border-slate-700/50">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm">
                    {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
                  </div>
                  <div className="flex flex-col pr-2">
                    <span className="text-sm font-semibold text-white leading-tight">{user?.full_name || 'User'}</span>
                    <span className={`text-[10px] uppercase tracking-wider font-bold ${isAdmin ? 'text-purple-400' : 'text-blue-400'} leading-none`}>
                      {isAdmin ? 'Admin' : 'Normal User'}
                    </span>
                  </div>
                </div>
                {isAdmin ? (
                  <button onClick={() => navigate("/dashboard")} className="px-5 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-xl transition-all border border-slate-700 font-medium">Admin Dashboard</button>
                ) : (
                  <button onClick={() => navigate("/upload")} className="px-5 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl transition-all shadow-lg hover:shadow-blue-500/25 font-medium">Upload Resume</button>
                )}
                <button 
                  onClick={() => {
                    handleLogout();
                    navigate("/login");
                  }} 
                  className="px-4 py-2 border border-red-500/30 text-red-500 hover:bg-red-500/10 rounded-xl transition-all font-medium"
                >
                  Logout
                </button>
              </div>
            ) : (
              <>
                <button onClick={() => navigate("/login")} className="text-slate-400 hover:text-white font-medium transition">Login</button>
                <button onClick={() => navigate("/register")} className="px-6 py-2.5 bg-blue-600 text-white rounded-xl font-bold hover:bg-blue-700 hover:shadow-[0_0_20px_rgba(37,99,235,0.4)] transition-all">Get Started</button>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* --- Hero Section --- */}
      <section className="relative pt-20 pb-32 px-6">
        {/* Background Radial Glow */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[1000px] h-[600px] bg-blue-600/10 rounded-full blur-[120px] -z-10" />

        <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-16 items-center">
          <motion.div initial={{ opacity: 0, x: -30 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.8 }}>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-bold uppercase tracking-widest mb-6">
            
            </div>
            <h1 className="text-5xl md:text-7xl font-black leading-[1.1] text-white">
              Optimize your <br />
              <span className="bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">Career Path.</span>
            </h1>
            <p className="mt-8 text-lg text-slate-400 leading-relaxed max-w-lg">
              Analyze your resume against industry standards and job descriptions using our advanced neural engine.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-4 mt-10">
              <button 
                onClick={() => navigate(token ? "/upload" : "/register")}
                className="px-8 py-4 bg-white text-black rounded-2xl font-bold hover:bg-blue-50 transition-all flex items-center justify-center gap-2 group"
              >
                Try Analyzer Free <ArrowRight className="group-hover:translate-x-1 transition-transform" size={20} />
              </button>
              <button className="px-8 py-4 bg-slate-900 text-white border border-slate-800 rounded-2xl font-bold hover:bg-slate-800 transition-all">
                View Sample
              </button>
            </div>
          </motion.div>

          {/* Floating Card UI */}
          <motion.div 
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            className="relative"
          >
            <div className="bg-slate-900/50 backdrop-blur-3xl p-8 rounded-[2.5rem] border border-white/10 shadow-2xl relative z-10">
              <div className="flex items-center justify-between mb-8">
                <div className="flex gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-red-500/50" />
                  <div className="w-3 h-3 rounded-full bg-yellow-500/50" />
                  <div className="w-3 h-3 rounded-full bg-green-500/50" />
                </div>
                <div className="text-xs font-mono text-slate-500 tracking-widest uppercase">Report_v2.0</div>
              </div>
              
              <div className="space-y-8">
                <div>
                  <div className="flex justify-between items-end mb-3">
                    <span className="text-slate-300 font-medium">ATS Match Score</span>
                    <span className="text-3xl font-bold text-blue-400">70%</span>
                  </div>
                  <div className="h-2.5 w-full bg-slate-800 rounded-full overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: "70%" }} transition={{ delay: 0.5, duration: 1 }} className="h-full bg-gradient-to-r from-blue-600 to-purple-500" />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div className="p-4 bg-slate-800/40 rounded-2xl border border-white/5">
                    <div className="text-slate-500 text-xs mb-1">Keywords Found</div>
                    <div className="text-xl font-bold text-white">48 / 60</div>
                  </div>
                  <div className="p-4 bg-slate-800/40 rounded-2xl border border-white/5">
                    <div className="text-slate-500 text-xs mb-1">Readability</div>
                    <div className="text-xl font-bold text-white">High</div>
                  </div>
                </div>
              </div>
            </div>
            {/* Background Glow */}
            <div className="absolute -top-10 -right-10 w-40 h-40 bg-purple-600/20 blur-3xl -z-10" />
          </motion.div>
        </div>
      </section>

      {/* --- Features Section --- */}
      <section className="py-24 bg-[#020617] relative">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-20">
            <h2 className="text-3xl md:text-5xl font-bold text-white mb-4">Engineered for Success</h2>
            <p className="text-slate-500">Sophisticated tools to give you an unfair advantage.</p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((f, i) => (
              <motion.div
                key={i}
                whileHover={{ y: -8, backgroundColor: "rgba(30, 41, 59, 0.5)" }}
                className="p-8 rounded-[2rem] bg-slate-900/30 border border-slate-800/50 transition-all duration-300"
              >
                <div className="mb-6 p-3 w-fit bg-slate-800 rounded-2xl border border-slate-700">
                  {f.icon}
                </div>
                <h3 className="text-xl font-bold text-white mb-3">{f.title}</h3>
                <p className="text-slate-500 leading-relaxed text-sm">{f.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* --- CTA Section --- */}
      <section className="py-24 px-6">
        <div className="max-w-6xl mx-auto rounded-[3rem] bg-gradient-to-br from-blue-700 to-purple-800 p-12 text-center relative overflow-hidden shadow-2xl shadow-blue-900/20">
          <div className="relative z-10">
            <h2 className="text-4xl font-black text-white mb-6 tracking-tight">Ready to upgrade your career?</h2>
            <p className="text-blue-100 text-lg mb-10 max-w-xl mx-auto opacity-80">Join thousands of developers and designers who landed jobs at top tech companies.</p>
            <button 
              onClick={() => navigate(token ? "/upload" : "/register")}
              className="px-10 py-4 bg-white text-blue-900 rounded-2xl font-black hover:scale-105 transition-transform shadow-xl"
            >
              Get Started for Free
            </button>
          </div>
          {/* Decorative shapes */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-white/10 blur-[80px] rounded-full -translate-y-1/2 translate-x-1/2" />
        </div>
      </section>

      {/* --- Footer --- */}
      <footer className="py-12 border-t border-slate-900">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row justify-between items-center gap-6">
          <div className="text-slate-500 text-sm italic">© 2026 AI Resume Pro. Intelligence in every byte.</div>
          <div className="flex gap-8 text-sm font-medium text-slate-400">
            <button onClick={() => navigate("/login")} className="hover:text-blue-400 transition" title="Login as Administrator">Admin Login</button>
            <a href="#" className="hover:text-white transition">Privacy</a>
            <a href="#" className="hover:text-white transition">Terms</a>
            <a href="#" className="hover:text-white transition">Contact</a>
          </div>
        </div>
      </footer>
    </div>
  );
};

// Simple Sparkle icon for UI
const Sparkles = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
);

export default HomePage;