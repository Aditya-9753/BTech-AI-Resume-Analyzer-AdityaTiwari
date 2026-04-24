import React from 'react';
import { formatDate } from '../../utils/formatDate';

const ResumeLogsTable = ({ data = [] }) => {
  if (!data || data.length === 0) {
    return <p className="text-gray-600 text-center py-8">📭 No resume logs found</p>;
  }

  const getScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-blue-600 bg-blue-100';
    if (score >= 40) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  return (
    <div className="overflow-x-auto bg-white rounded-lg shadow">
      <table className="w-full">
        <thead className="bg-gradient-to-r from-purple-600 to-pink-600 text-white">
          <tr>
            <th className="px-6 py-3 text-left font-semibold">Resume</th>
            <th className="px-6 py-3 text-left font-semibold">Mode</th>
            <th className="px-6 py-3 text-left font-semibold">Match Score</th>
            <th className="px-6 py-3 text-left font-semibold">ATS Score</th>
            <th className="px-6 py-3 text-left font-semibold">PDF Downloads</th>
            <th className="px-6 py-3 text-left font-semibold">AI Feedbacks</th>
            <th className="px-6 py-3 text-left font-semibold">Date & Time</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {data.map((log, idx) => (
            <tr key={idx} className="hover:bg-gray-50 transition-colors">
              <td className="px-6 py-3 text-gray-700 font-medium">{log.filename || 'Resume'}</td>
              <td className="px-6 py-3 text-gray-600">
                <span className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-sm">
                  {log.mode === 'job-level' ? '🎯 Job-Level' : '📋 Normal'}
                </span>
              </td>
              <td className={`px-6 py-3 font-bold rounded ${getScoreColor(log.match_score || 0)}`}>
                {Math.round(log.match_score || 0)}%
              </td>
              <td className={`px-6 py-3 font-bold rounded ${getScoreColor(log.ats_score || 0)}`}>
                {Math.round(log.ats_score || 0)}%
              </td>
              <td className="px-6 py-3">
                {log.last_pdf_downloaded_by ? (
                   <div className="text-sm">
                     <span className="font-semibold text-gray-800">{log.last_pdf_downloaded_by}</span>
                     <div className="text-xs text-gray-500">{formatDate(log.last_pdf_download_time)}</div>
                   </div>
                ) : (
                   <span className="text-gray-400 text-xs italic">No Downloads</span>
                )}
              </td>
              <td className="px-6 py-3">
                {log.ai_feedbacks_count > 0 ? (
                   <div className="text-sm">
                     <span className="font-semibold text-purple-700">{log.ai_feedbacks_count} Requests</span>
                     <div className="text-xs text-gray-500">{formatDate(log.last_ai_feedback_time)}</div>
                   </div>
                ) : (
                   <span className="text-gray-400 text-xs italic">None</span>
                )}
              </td>
              <td className="px-6 py-3 text-gray-600 whitespace-nowrap">{formatDate(log.created_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default ResumeLogsTable;
