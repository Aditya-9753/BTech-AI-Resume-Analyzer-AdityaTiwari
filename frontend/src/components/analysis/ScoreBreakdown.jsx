import React from 'react';

const ScoreBreakdown = ({ breakdown = {} }) => {
  const categories = [
    { key: 'skills', label: 'Skills', icon: '🎯', color: 'bg-blue-100 text-blue-700' },
    { key: 'experience', label: 'Experience', icon: '💼', color: 'bg-green-100 text-green-700' },
    { key: 'education', label: 'Education', icon: '🎓', color: 'bg-purple-100 text-purple-700' },
    { key: 'ats_score', label: 'ATS', icon: '🛡️', color: 'bg-orange-100 text-orange-700' },
    { key: 'semantic_score', label: 'Semantic', icon: '🧠', color: 'bg-pink-100 text-pink-700' }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      {categories.map(({ key, label, icon, color }) => {
        const value = breakdown[key] || 0;
        return (
          <div key={key} className={`${color} p-4 rounded-lg`}>
            <div className="flex items-center justify-between mb-2">
              <span className="font-semibold flex items-center gap-2">
                {icon} {label}
              </span>
              <span className="text-2xl font-bold">{Math.round(value)}%</span>
            </div>
            <div className="w-full bg-white bg-opacity-50 rounded-full h-2">
              <div
                className="h-2 rounded-full transition-all"
                style={{
                  width: `${value}%`,
                  backgroundColor: color.includes('blue') ? '#3b82f6' : 
                                   color.includes('green') ? '#10b981' :
                                   color.includes('purple') ? '#8b5cf6' :
                                   color.includes('orange') ? '#f59e0b' : '#ec4899'
                }}
              ></div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default ScoreBreakdown;
