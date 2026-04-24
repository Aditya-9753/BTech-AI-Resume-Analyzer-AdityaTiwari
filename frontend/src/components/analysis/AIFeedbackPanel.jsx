import React from 'react';
import { Sparkles, Trophy, Target, FileSearch, ArrowRight, Lightbulb, Map, ShieldCheck, Activity } from 'lucide-react';

const PanelSection = ({ title, items, icon: Icon, colorClass }) => (
  <div className={`p-6 rounded-2xl bg-white border border-slate-100 shadow-sm hover:shadow-md transition-shadow`}>
    <div className={`inline-flex items-center justify-center w-10 h-10 rounded-xl mb-4 ${colorClass}`}>
      {Icon && <Icon size={20} />}
    </div>
    <h3 className="text-lg font-bold text-slate-800 mb-3">{title}</h3>
    {items?.length ? (
      <ul className="space-y-3">
        {items.map((item, index) => (
          <li key={index} className="flex items-start gap-3">
            <ArrowRight size={16} className="text-slate-400 mt-1 flex-shrink-0" />
            <span className="text-sm text-slate-600 leading-relaxed">{item}</span>
          </li>
        ))}
      </ul>
    ) : (
      <p className="text-sm text-slate-400 italic">No recommendations available.</p>
    )}
  </div>
);

const AIFeedbackPanel = ({ feedback }) => {
  if (!feedback) return null;

  return (
    <div className="mt-10 animate-fade-in-up">
      <div className="bg-gradient-to-br from-indigo-900 via-purple-900 to-slate-900 rounded-3xl p-1 shadow-2xl relative overflow-hidden">
        {/* Decorative background glows */}
        <div className="absolute top-0 right-0 w-64 h-64 bg-purple-500/20 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none"></div>
        <div className="absolute bottom-0 left-0 w-64 h-64 bg-blue-500/20 rounded-full blur-3xl translate-y-1/2 -translate-x-1/2 pointer-events-none"></div>

        <div className="bg-slate-900/40 backdrop-blur-xl rounded-[23px] relative z-10 p-8 md:p-10">
          
          <div className="flex items-center gap-3 mb-6">
            <div className="flex items-center justify-center w-12 h-12 bg-gradient-to-br from-purple-500 to-indigo-500 rounded-2xl shadow-lg shadow-purple-500/30">
              <Sparkles className="text-white" size={24} />
            </div>
            <div>
              <h2 className="text-2xl font-black text-white tracking-tight">Gemini Strategy Guide</h2>
              <p className="text-indigo-200 text-sm font-medium">Hyper-personalized career insights based on AI deep-dive.</p>
            </div>
          </div>

          {feedback.ai_summary && (
            <div className="bg-white/5 border border-white/10 rounded-2xl p-6 mb-8 backdrop-blur-sm">
              <h3 className="font-bold text-white mb-2 flex items-center gap-2">
                <FileSearch size={18} className="text-indigo-400" /> Executive Summary
              </h3>
              <p className="text-slate-300 text-sm leading-relaxed">{feedback.ai_summary}</p>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
            <PanelSection 
              title="Strengths & Advantages" 
              items={feedback.strength_analysis} 
              icon={Trophy}
              colorClass="bg-emerald-50 text-emerald-600 border border-emerald-100"
            />
            <PanelSection 
              title="Improvement Strategy" 
              items={feedback.improvement_plan} 
              icon={Target}
              colorClass="bg-blue-50 text-blue-600 border border-blue-100"
            />
            <PanelSection 
              title="Content Refinement" 
              items={feedback.rewrite_suggestions} 
              icon={Lightbulb}
              colorClass="bg-amber-50 text-amber-600 border border-amber-100"
            />
            <PanelSection 
              title="Interview Playbook" 
              items={feedback.interview_tips} 
              icon={Activity}
              colorClass="bg-rose-50 text-rose-600 border border-rose-100"
            />
            <PanelSection 
              title="Skill Progression Map" 
              items={feedback.skill_roadmap} 
              icon={Map}
              colorClass="bg-purple-50 text-purple-600 border border-purple-100"
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
             <div className="bg-gradient-to-r from-emerald-500/10 to-emerald-500/5 border border-emerald-500/20 rounded-2xl p-6">
                <h4 className="flex items-center gap-2 font-bold text-emerald-400 mb-3">
                  <ShieldCheck size={20} /> Overall Verdict
                </h4>
                <p className="text-emerald-50 text-sm leading-relaxed">{feedback.overall_verdict || 'No verdict available.'}</p>
             </div>
             <div className="bg-gradient-to-r from-blue-500/10 to-blue-500/5 border border-blue-500/20 rounded-2xl p-6">
                <h4 className="flex items-center gap-2 font-bold text-blue-400 mb-3">
                  <Target size={20} /> Hiring Probability Estimate
                </h4>
                <p className="text-blue-50 text-sm leading-relaxed">{feedback.hiring_probability || 'No estimate available.'}</p>
             </div>
          </div>

        </div>
      </div>
    </div>
  );
};

export default AIFeedbackPanel;
