import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const MatchScoreDistribution = ({ data = [] }) => {
  const chartData = [
    { range: '90-100%', count: data.filter(d => d.match_score >= 90).length },
    { range: '70-89%', count: data.filter(d => d.match_score >= 70 && d.match_score < 90).length },
    { range: '50-69%', count: data.filter(d => d.match_score >= 50 && d.match_score < 70).length },
    { range: '<50%', count: data.filter(d => d.match_score < 50).length }
  ];

  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-bold text-gray-800 mb-4">📊 Match Score Distribution</h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="range" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="count" fill="#10b981" radius={[8, 8, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default MatchScoreDistribution;
