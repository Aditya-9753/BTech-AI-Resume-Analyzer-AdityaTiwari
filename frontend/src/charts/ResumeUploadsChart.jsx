import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const ResumeUploadsChart = ({ data = [] }) => {
  // Format data for chart - assuming data has dates
  const chartData = data.slice(0, 10).map((item, idx) => ({
    name: `Resume ${idx + 1}`,
    score: item.match_score || 0,
    atsScore: item.ats_score || 0
  }));

  if (chartData.length === 0) {
    return (
      <div className="bg-white p-6 rounded-lg shadow text-center text-gray-600">
        📭 No data available
      </div>
    );
  }

  return (
    <div className="bg-white p-6 rounded-lg shadow">
      <h3 className="text-lg font-bold text-gray-800 mb-4">📈 Resume Upload Trends</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="name" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="score" stroke="#3b82f6" strokeWidth={2} name="Match Score" />
          <Line type="monotone" dataKey="atsScore" stroke="#10b981" strokeWidth={2} name="ATS Score" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

export default ResumeUploadsChart;
