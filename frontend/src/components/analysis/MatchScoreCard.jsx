import React from 'react';

const MatchScoreCard = ({ score, title = 'Match Score' }) => {
  const getColor = () => {
    if (score >= 80) return 'from-green-400 to-green-600';
    if (score >= 60) return 'from-blue-400 to-blue-600';
    if (score >= 40) return 'from-yellow-400 to-yellow-600';
    return 'from-red-400 to-red-600';
  };

  const getGrade = () => {
    if (score >= 90) return 'A+';
    if (score >= 80) return 'A';
    if (score >= 70) return 'B+';
    if (score >= 60) return 'B';
    if (score >= 50) return 'C+';
    if (score >= 40) return 'C';
    return 'D';
  };

  return (
    <div className={`bg-gradient-to-r ${getColor()} p-8 rounded-lg text-white text-center`}>
      <p className="text-sm opacity-90 mb-2">{title}</p>
      <div className="flex items-center justify-center gap-4">
        <div className="text-5xl font-bold">{Math.round(score)}%</div>
        <div className="text-4xl font-bold opacity-75">{getGrade()}</div>
      </div>
    </div>
  );
};

export default MatchScoreCard;
