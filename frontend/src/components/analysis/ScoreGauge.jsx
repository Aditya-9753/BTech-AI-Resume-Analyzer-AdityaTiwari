import React from 'react';

const ScoreGauge = ({ score, size = 'md' }) => {
  const sizes = {
    sm: { container: 'w-24 h-24', text: 'text-2xl', subtext: 'text-xs' },
    md: { container: 'w-40 h-40', text: 'text-5xl', subtext: 'text-sm' },
    lg: { container: 'w-56 h-56', text: 'text-6xl', subtext: 'text-base' }
  };

  const getColor = () => {
    if (score >= 80) return '#10b981';
    if (score >= 60) return '#3b82f6';
    if (score >= 40) return '#f59e0b';
    return '#ef4444';
  };

  const percentage = Math.min(100, Math.max(0, score));
  const circumference = 2 * Math.PI * 45;
  const strokeDashoffset = circumference - (percentage / 100) * circumference;

  return (
    <div className={`flex items-center justify-center ${sizes[size].container}`}>
      <svg className="transform -rotate-90" width="100%" height="100%" viewBox="0 0 120 120">
        {/* Background circle */}
        <circle cx="60" cy="60" r="45" fill="none" stroke="#e5e7eb" strokeWidth="8" />
        
        {/* Progress circle */}
        <circle
          cx="60"
          cy="60"
          r="45"
          fill="none"
          stroke={getColor()}
          strokeWidth="8"
          strokeDasharray={circumference}
          strokeDashoffset={strokeDashoffset}
          strokeLinecap="round"
          className="transition-all duration-500"
        />
      </svg>
      
      <div className="absolute text-center">
        <div className={`font-bold ${sizes[size].text}`}>{Math.round(score)}%</div>
        <div className={`text-gray-600 ${sizes[size].subtext}`}>Score</div>
      </div>
    </div>
  );
};

export default ScoreGauge;
