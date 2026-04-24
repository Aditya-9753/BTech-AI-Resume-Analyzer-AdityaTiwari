import React from 'react';

const SuggestionsList = ({ suggestions = [] }) => {
  if (!suggestions || suggestions.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <p>✨ No suggestions needed - your resume is excellent!</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <h3 className="font-bold text-lg text-blue-600">💡 AI Suggestions</h3>
      {suggestions.map((suggestion, idx) => (
        <div
          key={idx}
          className="bg-gradient-to-r from-blue-50 to-indigo-50 border-l-4 border-blue-600 p-4 rounded-lg hover:shadow-md transition-shadow"
        >
          <p className="text-gray-700">{suggestion}</p>
        </div>
      ))}
    </div>
  );
};

export default SuggestionsList;
