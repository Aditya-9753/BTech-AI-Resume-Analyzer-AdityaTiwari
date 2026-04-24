import React from 'react';

const StatsCards = ({ stats }) => {
  if (!stats) return <p className="text-gray-600">No stats available</p>;

  const cards = [
    { label: 'Total Users', value: stats.total_users || 0, icon: '👥', color: 'from-blue-400 to-blue-600' },
    { label: 'Total Resumes', value: stats.total_resumes || 0, icon: '📄', color: 'from-green-400 to-green-600' },
    { label: 'Total Analyses', value: stats.total_analyses || 0, icon: '✅', color: 'from-purple-400 to-purple-600' },
    { label: 'Average Score', value: `${Math.round(stats.average_score || 0)}%`, icon: '📈', color: 'from-orange-400 to-orange-600' }
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, idx) => (
        <div key={idx} className={`bg-gradient-to-r ${card.color} p-6 rounded-lg text-white shadow-lg hover:shadow-xl transition-shadow`}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90 mb-1">{card.label}</p>
              <p className="text-4xl font-bold">{card.value}</p>
            </div>
            <span className="text-5xl opacity-75">{card.icon}</span>
          </div>
        </div>
      ))}
    </div>
  );
};

export default StatsCards;
