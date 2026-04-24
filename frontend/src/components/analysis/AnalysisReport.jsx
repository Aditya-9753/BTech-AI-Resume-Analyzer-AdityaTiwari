import React from 'react';

const AnalysisReport = ({ data }) => {
  if (!data) return <p className="text-gray-600">No data available</p>;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gradient-to-r from-blue-100 to-blue-200 p-4 rounded-lg">
          <p className="text-gray-600 text-sm">Match Score</p>
          <p className="text-3xl font-bold text-blue-600">{data.match_score || 0}%</p>
        </div>
        <div className="bg-gradient-to-r from-green-100 to-green-200 p-4 rounded-lg">
          <p className="text-gray-600 text-sm">ATS Score</p>
          <p className="text-3xl font-bold text-green-600">{data.ats_score || 0}%</p>
        </div>
      </div>
      
      {data.score_breakdown && (
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-bold text-gray-800 mb-3">Score Breakdown</h3>
          <div className="space-y-2">
            {Object.entries(data.score_breakdown).map(([key, value]) => (
              <div key={key} className="flex justify-between items-center">
                <span className="text-gray-700 capitalize">{key}</span>
                <span className="font-bold text-blue-600">{value}%</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default AnalysisReport;
