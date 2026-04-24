import React, { useState, useEffect } from 'react';
import { requestJobInsights } from '../../api/analysisApi';
import { Loader2, AlertCircle, TrendingUp, TrendingDown, Minus, Briefcase, Lightbulb } from 'lucide-react';

const JobInsightsPanel = ({ analysisId, token }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchInsights();
  }, [analysisId, token]);

  const fetchInsights = async () => {
    try {
      setLoading(true);
      const res = await requestJobInsights(analysisId, token);
      setData(res.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || "Failed to load job insights");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="p-6 bg-white rounded-xl shadow-sm border border-slate-100 flex flex-col items-center justify-center animate-pulse min-h-[300px]">
        <Loader2 className="animate-spin text-blue-500 mb-4" size={32} />
        <p className="text-slate-500 font-medium text-sm">Analyzing Indian job market for your profile...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-8 bg-red-50 border border-red-100 rounded-xl text-center">
        <AlertCircle className="mx-auto text-red-500 mb-4" size={32} />
        <p className="text-red-700 font-semibold mb-4">{error}</p>
        <button onClick={fetchInsights} className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors font-medium text-sm">
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="p-6 border-b border-slate-100 bg-slate-50">
        <h3 className="text-lg font-bold text-slate-800 flex items-center gap-2">
          📊 Job Market Insights
        </h3>
        <p className="text-sm text-slate-500 mt-1">Based on your resume profile for the Indian market</p>
      </div>

      <div className="p-6 space-y-8">
        
        {/* Section 3: Market Summary */}
        <div className="bg-blue-50 border border-blue-100 rounded-xl p-4 flex gap-3">
          <Briefcase className="text-blue-500 flex-shrink-0 mt-1" size={24} />
          <p className="text-blue-900 text-sm font-medium leading-relaxed">
            {data?.market_summary}
          </p>
        </div>

        {/* Section 1: Best Matching Roles */}
        <div>
          <h4 className="font-bold text-slate-800 mb-4 text-base">Best Matching Roles</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data?.top_matching_roles?.map((role, idx) => {
              const bg = role.match_percentage > 80 ? 'bg-emerald-500' : role.match_percentage > 60 ? 'bg-amber-500' : 'bg-red-500';
              const demandBg = role.demand === 'High' || role.demand === 'Very High' ? 'bg-emerald-100 text-emerald-700 border-emerald-200' 
                             : role.demand === 'Medium' ? 'bg-amber-100 text-amber-700 border-amber-200' : 'bg-red-100 text-red-700 border-red-200';
                             
              return (
                <div key={idx} className="border border-slate-200 p-4 rounded-xl hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-2">
                    <h5 className="font-bold text-slate-800">{role.title}</h5>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold border ${demandBg}`}>
                      {role.demand} Demand
                    </span>
                  </div>
                  
                  <div className="flex items-center gap-2 mb-2">
                    <div className="flex-1 bg-slate-100 h-2 rounded-full overflow-hidden">
                      <div className={`h-full ${bg}`} style={{ width: `${role.match_percentage}%` }}></div>
                    </div>
                    <span className="text-xs font-bold text-slate-600 w-8">{role.match_percentage}%</span>
                  </div>
                  
                  <div className="mb-2">
                    <span className="inline-block px-2 py-1 bg-slate-100 text-slate-700 font-semibold text-xs rounded">
                      💰 {role.avg_salary_india}
                    </span>
                  </div>
                  
                  <p className="text-xs text-slate-500">{role.reason}</p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Section 2: Your Skills Market Demand */}
        <div>
          <h4 className="font-bold text-slate-800 mb-4 text-base">Your Skills Market Demand</h4>
          <div className="overflow-x-auto border border-slate-200 rounded-xl">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200">
                  <th className="p-3 text-xs font-bold text-slate-500 uppercase">Skill</th>
                  <th className="p-3 text-xs font-bold text-slate-500 uppercase">Trend</th>
                  <th className="p-3 text-xs font-bold text-slate-500 uppercase">Insight</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data?.skill_demand_trends?.map((skill, idx) => {
                  const isRising = skill.trend.toLowerCase().includes('ris') || skill.trend.toLowerCase().includes('up');
                  const isDeclining = skill.trend.toLowerCase().includes('declin') || skill.trend.toLowerCase().includes('down');
                  
                  return (
                    <tr key={idx} className="hover:bg-slate-50 transition-colors">
                      <td className="p-3 text-sm font-semibold text-slate-800">{skill.skill}</td>
                      <td className="p-3 text-sm">
                        <div className="flex items-center gap-1.5">
                          {isRising ? <TrendingUp size={16} className="text-emerald-500" /> 
                           : isDeclining ? <TrendingDown size={16} className="text-red-500" />
                           : <Minus size={16} className="text-slate-400" />}
                          <span className={`font-medium ${isRising ? 'text-emerald-600' : isDeclining ? 'text-red-600' : 'text-slate-600'}`}>
                            {skill.trend}
                          </span>
                        </div>
                      </td>
                      <td className="p-3 text-xs text-slate-600">{skill.insight}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Section 4: Top Skill to Learn */}
          <div className="bg-blue-600 border border-blue-500 rounded-xl p-5 text-white">
            <h4 className="text-blue-200 font-bold text-xs uppercase mb-1">Top Skill to Learn Next</h4>
            <p className="font-bold text-lg">{data?.recommended_next_skill}</p>
          </div>

          {/* Section 5: Job Search Tip */}
          <div className="bg-amber-50 border border-amber-200 rounded-xl p-4 flex gap-3 items-start">
            <Lightbulb className="text-amber-500 flex-shrink-0" size={24} />
            <div>
              <h4 className="font-bold text-amber-900 text-xs uppercase mb-1">Job Search Tip</h4>
              <p className="text-sm text-amber-900">{data?.job_search_tip}</p>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};
export default JobInsightsPanel;
