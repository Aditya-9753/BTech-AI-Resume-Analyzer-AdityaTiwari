import React from 'react';
import { formatDate } from '../../utils/formatDate';

const UsersTable = ({ data = [] }) => {
  if (!data || data.length === 0) {
    return <p className="text-gray-600 text-center py-8">📭 No users found</p>;
  }

  return (
    <div className="overflow-x-auto bg-white rounded-lg shadow">
      <table className="w-full">
        <thead className="bg-gradient-to-r from-blue-600 to-purple-600 text-white">
          <tr>
            <th className="px-6 py-3 text-left font-semibold">User ID</th>
            <th className="px-6 py-3 text-left font-semibold">Email</th>
            <th className="px-6 py-3 text-left font-semibold">Joined</th>
            <th className="px-6 py-3 text-left font-semibold">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {data.map((user, idx) => (
            <tr key={idx} className="hover:bg-gray-50 transition-colors">
              <td className="px-6 py-3 font-mono text-sm text-gray-700">{user.id || `User${idx + 1}`}</td>
              <td className="px-6 py-3 text-gray-700">{user.email}</td>
              <td className="px-6 py-3 text-gray-600">{formatDate(user.created_at)}</td>
              <td className="px-6 py-3">
                <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-sm font-medium">
                  ✅ Active
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

export default UsersTable;
