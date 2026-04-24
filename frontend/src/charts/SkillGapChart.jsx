import React from 'react';
import { PieChart, Pie, Cell, Legend, Tooltip, ResponsiveContainer } from 'recharts';

const SkillGapChart = ({ foundSkills = [], missingSkills = [] }) => {
  const data = [
    { name: 'Found Skills', value: foundSkills.length, color: '#10b981' },
    { name: 'Missing Skills', value: missingSkills.length, color: '#ef4444' }
  ];

  const total = foundSkills.length + missingSkills.length;

  if (total === 0) {
    return (
      <div className="bg-white p-6 rounded-lg shadow text-center text-gray-600">
        📭 No skill data available
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-bold text-gray-800 mb-4">🎯 Skill Gap Overview</h3>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={({ name, value, percent }) => `${name}: ${value} (${(percent * 100).toFixed(0)}%)`}
            outerRadius={100}
            fill="#8884d8"
            dataKey="value"
          >
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};

export default SkillGapChart;
