import React from 'react';

const MissingKeywords = ({ keywords = [] }) => {
  if (!keywords || keywords.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <p>✅ No missing keywords found!</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h3 className="font-bold text-lg text-red-600">❌ Missing Keywords ({keywords.length})</h3>
      <div className="flex flex-wrap gap-2">
        {keywords.map((keyword, idx) => (
          <div
            key={idx}
            className="bg-red-100 text-red-700 px-4 py-2 rounded-full text-sm font-medium hover:bg-red-200 transition-colors"
          >
            {keyword}
          </div>
        ))}
      </div>
      <p className="text-sm text-gray-600 mt-4">💡 Add these keywords to your resume for better matching.</p>
    </div>
  );
};

export default MissingKeywords;
