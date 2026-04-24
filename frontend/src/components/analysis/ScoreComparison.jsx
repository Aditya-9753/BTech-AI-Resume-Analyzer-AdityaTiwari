import React, { useState, useEffect } from 'react';
import { getScoreComparison } from '../../api/analysisApi';
import { TrendingUp, TrendingDown, Minus, Target, Clock, Award, Sparkles, Loader2, AlertCircle } from 'lucide-react';

const ScoreComparison = ({ analysisId, token }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchComparison();
  }, [analysisId, token]);

  const fetchComparison = async () => {
    try {
      setLoading(true);
      const res = await getScoreComparison(analysisId, token);
      setData(res);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load score comparison");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="p-4 bg-white rounded-xl shadow-sm border border-slate-100 flex items-center justify-center animate-pulse">
        <Loader2 className="animate-spin text-blue-500 mr-2" size={20} />
        <span className="text-slate-500 text-sm">Comparing with previous analysis...</span>
      </div>
    );
  }

  if (error) {
    return null; // Silent failure for comparison, don't break UI
  }

  if (data?.first_time || !data) {
    return (
      <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 flex items-center gap-3 mb-6">
        <Sparkles className="text-blue-500" size={24} />
        <p className="text-blue-800 text-sm font-medium">
          This is your first analysis! Upload an improved resume next time to track your progress.
        </p>
      </div>
    );
  }

  const { improvements, current, previous } = data;
  const isImproved = improvements.match_score_diff > 0;
  const isDeclined = improvements.match_score_diff < 0;
  const bannerColor = isImproved ? 'bg-emerald-50 border-emerald-200 text-emerald-800' 
                    : isDeclined ? 'bg-red-50 border-red-200 text-red-800' 
                    : 'bg-slate-50 border-slate-200 text-slate-800';

  const sections = [
    { key: 'skills', label: 'Skills' },
    { key: 'experience', label: 'Experience' },
    { key: 'projects', label: 'Projects' },
    { key: 'education', label: 'Education' }
  ];

  const formatDate = (dateStr) => {
    if (!dateStr) return 'N/A';
    return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  return (
    <div className="mb-6 bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className={`p-4 border-b flex items-center justify-center gap-2 font-bold ${bannerColor}`}>
        {isImproved ? <TrendingUp size={20} /> : isDeclined ? <TrendingDown size={20} /> : <Minus size={20} />}
        {improvements.overall_verdict}
      </div>

      <div className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          {/* Previous Score */}
          <div className="border border-slate-200 rounded-xl p-4 bg-slate-50/50">
            <h4 className="text-xs font-bold text-slate-500 uppercase mb-4 flex items-center gap-1">
              <Clock size={14} /> Previous Version ({formatDate(previous.created_at)})
            </h4>
            <div className="flex items-end gap-4">
              <div>
                <span className="text-3xl font-black text-slate-400">{previous.match_score}</span>
                <span className="text-sm font-bold text-slate-400 ml-1">/100</span>
                <p className="text-xs font-medium text-slate-500 mt-1">Match Score</p>
              </div>
              <div>
                <span className="text-2xl font-bold text-slate-400">{previous.ats_score}</span>
                <span className="text-sm font-bold text-slate-400 ml-1">/100</span>
                <p className="text-xs font-medium text-slate-500 mt-1">ATS Score</p>
              </div>
            </div>
          </div>

          {/* Current Score */}
          <div className="border border-slate-200 rounded-xl p-4 bg-white shadow-sm">
            <h4 className="text-xs font-bold text-blue-600 uppercase mb-4 flex items-center gap-1">
              <Target size={14} /> Current Version ({formatDate(current.created_at)})
            </h4>
            <div className="flex items-end gap-4">
              <div>
                <span className="text-3xl font-black text-blue-600">{current.match_score}</span>
                <span className="text-sm font-bold text-blue-600 ml-1">/100</span>
                <p className="text-xs font-medium text-slate-500 mt-1">Match Score</p>
              </div>
              <div>
                <span className="text-2xl font-bold text-emerald-600">{current.ats_score}</span>
                <span className="text-sm font-bold text-emerald-600 ml-1">/100</span>
                <p className="text-xs font-medium text-slate-500 mt-1">ATS Score</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="md:col-span-2">
            <div className="border border-slate-200 rounded-xl overflow-hidden">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="p-3 font-bold">Section</th>
                    <th className="p-3 font-bold text-center">Previous</th>
                    <th className="p-3 font-bold text-center">Current</th>
                    <th className="p-3 font-bold text-right">Change</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {sections.map(({key, label}) => {
                    const pScore = previous.section_scores?.[key] || 0;
                    const cScore = current.section_scores?.[key] || 0;
                    const diff = improvements.section_diffs?.[key] || 0;
                    
                    return (
                      <tr key={key}>
                        <td className="p-3 font-semibold text-slate-700">{label}</td>
                        <td className="p-3 text-center text-slate-400">{Math.round(pScore)}</td>
                        <td className="p-3 text-center font-bold text-slate-800">{Math.round(cScore)}</td>
                        <td className="p-3 text-right">
                          <span className={`inline-flex items-center gap-1 font-bold ${diff > 0 ? 'text-emerald-500' : diff < 0 ? 'text-red-500' : 'text-slate-400'}`}>
                            {diff > 0 ? '+' : ''}{Math.round(diff)}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
          
          <div className="space-y-4">
            <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 relative overflow-hidden">
              <Award className="absolute -right-4 -top-4 text-amber-200/50" size={80} />
              <p className="text-xs font-bold text-amber-800 uppercase mb-1">Most Improved</p>
              <p className="text-lg font-black text-amber-900 capitalize">
                {improvements.most_improved_section === 'none' ? 'N/A' : improvements.most_improved_section}
              </p>
              {improvements.most_improved_section !== 'none' && (
                <p className="text-xs font-medium text-amber-700 mt-1">
                  +{Math.round(improvements.section_diffs[improvements.most_improved_section] || 0)} points
                </p>
              )}
            </div>
            
            <div className="bg-slate-50 border border-slate-200 rounded-xl p-4">
              <p className="text-xs font-bold text-slate-500 uppercase mb-1">Needs Work</p>
              <p className="text-lg font-black text-slate-800 capitalize">
                {improvements.biggest_drop_section === 'none' ? 'N/A' : improvements.biggest_drop_section}
              </p>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
export default ScoreComparison;
