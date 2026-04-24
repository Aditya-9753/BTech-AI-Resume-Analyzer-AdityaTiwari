import React, { useState, useEffect } from 'react';
import { requestRewrite } from '../../api/analysisApi';
import { PenTool, CheckCircle2, Copy, Loader2, AlertCircle, Sparkles } from 'lucide-react';

const ResumeRewriter = ({ analysisId, token }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [copied, setCopied] = useState(null);

  useEffect(() => {
    fetchRewrites();
  }, [analysisId, token]);

  const fetchRewrites = async () => {
    try {
      setLoading(true);
      const res = await requestRewrite(analysisId, token);
      setData(res.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load rewrites");
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text, idx) => {
    navigator.clipboard.writeText(text);
    setCopied(idx);
    setTimeout(() => setCopied(null), 2000);
  };

  if (loading) {
    return (
      <div className="p-6 bg-white rounded-xl shadow-sm border border-slate-100 flex flex-col items-center justify-center animate-pulse min-h-[300px]">
        <Loader2 className="animate-spin text-blue-500 mb-4" size={32} />
        <p className="text-slate-500 font-medium text-sm">AI is rewriting your bullet points...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8 bg-red-50 border border-red-100 rounded-xl text-center">
        <AlertCircle className="mx-auto text-red-500 mb-4" size={32} />
        <p className="text-red-700 font-semibold mb-4">{error}</p>
        <button onClick={fetchRewrites} className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors font-medium text-sm">
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="p-6 border-b border-slate-100 flex items-center justify-between bg-slate-50">
        <div>
          <h3 className="text-lg font-bold text-slate-800 flex items-center gap-2">
            ✍️ Resume Rewriter
          </h3>
          <p className="text-sm text-slate-500 mt-1">AI-powered bullet point improvements</p>
        </div>
        <button onClick={fetchRewrites} className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-semibold text-sm flex items-center gap-2">
          ✨ Rewrite My Resume
        </button>
      </div>

      <div className="p-6 space-y-6">
        {data?.rewrites?.length > 0 ? (
          <div className="space-y-4">
            {data.rewrites.map((rewrite, idx) => (
              <div key={idx} className="border border-slate-200 rounded-xl overflow-hidden relative group">
                <div className="grid grid-cols-1 md:grid-cols-2">
                  <div className="p-4 bg-red-50/50 border-b md:border-b-0 md:border-r border-slate-200">
                    <span className="text-xs font-bold text-red-600 uppercase mb-2 block">Before:</span>
                    <p className="text-sm text-slate-600 line-through decoration-red-300">{rewrite.original}</p>
                    <span className="mt-3 inline-block px-2 py-1 bg-slate-200 text-slate-600 text-[10px] font-bold rounded uppercase">
                      {rewrite.section}
                    </span>
                  </div>
                  <div className="p-4 bg-emerald-50/50 relative">
                    <span className="text-xs font-bold text-emerald-700 uppercase mb-2 block">After:</span>
                    <p className="text-sm font-semibold text-slate-800 pr-8">{rewrite.improved}</p>
                    <span className="mt-3 inline-block px-2 py-1 bg-blue-100 text-blue-700 text-[10px] font-bold rounded">
                      {rewrite.impact}
                    </span>
                    <button 
                      onClick={() => copyToClipboard(rewrite.improved, idx)}
                      className="absolute top-4 right-4 p-2 bg-white border border-slate-200 rounded-lg text-slate-400 hover:text-emerald-600 hover:border-emerald-300 transition-colors shadow-sm"
                      title="Copy improved text"
                    >
                      {copied === idx ? <CheckCircle2 size={16} className="text-emerald-500" /> : <Copy size={16} />}
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8">
            <p className="text-slate-500">No weak bullet points found to rewrite. Great job!</p>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-6 border-t border-slate-100">
          <div>
            <h4 className="font-bold text-slate-800 mb-3 text-sm">Power Words Added</h4>
            <div className="flex flex-wrap gap-2">
              {data?.power_words_added?.map((word, i) => (
                <span key={i} className="px-2.5 py-1 bg-emerald-100 text-emerald-700 text-xs font-bold rounded-full border border-emerald-200">
                  {word}
                </span>
              ))}
            </div>
          </div>
          <div>
            <h4 className="font-bold text-slate-800 mb-3 text-sm">General Tips</h4>
            <ul className="space-y-2">
              {data?.general_tips?.map((tip, i) => (
                <li key={i} className="flex gap-2 text-sm text-slate-600">
                  <span className="text-blue-500 mt-0.5">{i+1}.</span> {tip}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};
export default ResumeRewriter;
