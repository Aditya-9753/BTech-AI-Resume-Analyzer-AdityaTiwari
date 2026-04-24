import React, { useState, useEffect } from 'react';
import { useAuth } from '../../context/AuthContext';
import { getAdminUsers } from '../../api/adminApi';
import PremiumAdminSidebar from '../../components/admin/PremiumAdminSidebar';
import Loader from '../../components/common/Loader';
import UsersTable from '../../components/admin/UsersTable';

const UsersPage = () => {
  const { token } = useAuth();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchUsers = async () => {
      try {
        if (token) {
          const data = await getAdminUsers();
          setHistory(data);
        }
      } catch (err) {
        setError('Failed to load users');
      } finally {
        setLoading(false);
      }
    };

    fetchUsers();
  }, [token]);

  if (loading) return <Loader fullScreen />;

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden font-sans text-slate-800">
      <PremiumAdminSidebar />

      <main className="flex-1 overflow-y-auto w-full relative">
        <div className="max-w-6xl">
          <h1 className="text-3xl font-bold text-gray-800 mb-8">👥 Users Management</h1>

          {error && (
            <div className="bg-red-100 text-red-700 p-4 rounded-lg mb-6 flex items-center gap-2">
              <span>❌</span> {error}
            </div>
          )}

          <div className="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 mt-6">
            <h3 className="text-lg font-bold text-slate-800 mb-4">Platform Users</h3>
            <UsersTable data={history} />
          </div>
        </div>
      </main>
    </div>
  );
};

export default UsersPage;
