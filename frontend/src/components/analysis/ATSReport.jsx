import React from 'react';

const ATSReport = ({ data }) => {
  if (!data) return <p className="text-gray-600">No ATS data available</p>;

  return (
    <div className="bg-gradient-to-r from-purple-50 to-pink-50 p-6 rounded-lg border-2 border-purple-200">
      <h3 className="text-xl font-bold text-purple-600 mb-4">🛡️ ATS Compatibility</h3>
      
      <div className="space-y-4">
        <div className="flex items-center justify-between bg-white p-4 rounded-lg">
          <span className="text-gray-700 font-medium">ATS Score</span>
          <div className="flex items-center gap-2">
            <div className="w-32 bg-gray-200 rounded-full h-2">
              <div
                className="bg-green-500 h-2 rounded-full transition-all"
                style={{ width: `${data.ats_score || 0}%` }}
              ></div>
            </div>
            <span className="font-bold text-lg text-green-600">{data.ats_score || 0}%</span>
          </div>
        </div>

        {data.missing_keywords && (
          <div className="bg-white p-4 rounded-lg">
            <p className="text-gray-700 font-medium mb-2">Missing Keywords:</p>
            <div className="flex flex-wrap gap-2">
              {data.missing_keywords.slice(0, 10).map((keyword, idx) => (
                <span key={idx} className="bg-red-100 text-red-700 px-3 py-1 rounded-full text-sm">
                  {keyword}
                </span>
              ))}
            </div>
          </div>
        )}

        {data.found_keywords && (
          <div className="bg-white p-4 rounded-lg">
            <p className="text-gray-700 font-medium mb-2">Found Keywords:</p>
            <div className="flex flex-wrap gap-2">
              {data.found_keywords.slice(0, 10).map((keyword, idx) => (
                <span key={idx} className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm">
                  {keyword}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ATSReport;
