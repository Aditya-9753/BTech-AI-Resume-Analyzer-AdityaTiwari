import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { 
  LayoutDashboard, Users, FileText, Settings, LogOut, Activity, Sparkles 
} from 'lucide-react';

const PremiumAdminSidebar = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { handleLogout, user } = useAuth();

  const onLogout = () => {
    handleLogout();
    navigate('/login');
  };

  const navItems = [
    { name: 'Overview', path: '/dashboard', icon: <LayoutDashboard size={20} /> },
    { name: 'Users', path: '/dashboard/users', icon: <Users size={20} /> },
    { name: 'Resumes', path: '/dashboard/resumes', icon: <FileText size={20} /> },
    { name: 'Analytics', path: '/dashboard/analytics', icon: <Activity size={20} /> },
    { name: 'Features Overview', path: '/dashboard/features', icon: <Sparkles size={20} /> },
    { name: 'Settings', path: '/dashboard/settings', icon: <Settings size={20} /> },
  ];

  return (
    <aside className="w-72 bg-slate-900 text-white flex flex-col justify-between shadow-2xl z-20 hidden md:flex shrink-0 h-screen">
      <div>
        <div className="p-6 pb-8 border-b border-slate-800">
          <h1 className="text-2xl font-black bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent flex items-center gap-3">
            <Activity size={28} className="text-blue-500" />
            Pulse Admin
          </h1>
          <p className="text-slate-400 text-sm mt-1">AI Resume Analyzer</p>
        </div>

        <nav className="p-4 space-y-2">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path || (item.path !== '/dashboard' && location.pathname.startsWith(item.path));
            return (
              <button
                key={item.name}
                onClick={() => navigate(item.path)}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl font-medium transition-all ${
                  isActive 
                  ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/20' 
                  : 'text-slate-300 hover:text-white hover:bg-slate-800 cursor-pointer'
                }`}
              >
                {item.icon} {item.name}
              </button>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-800">
        <div className="flex items-center gap-3 mb-4 px-2">
          <div className="w-10 h-10 bg-gradient-to-tr from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-white font-bold">
            {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'A'}
          </div>
          <div className="overflow-hidden">
            <p className="font-semibold text-sm truncate">{user?.full_name || 'Admin User'}</p>
            <p className="text-xs text-slate-400 truncate">{user?.email}</p>
          </div>
        </div>
        <button 
          onClick={onLogout}
          className="w-full flex items-center justify-center gap-2 text-red-400 hover:text-red-300 hover:bg-slate-800 px-4 py-2.5 rounded-lg font-medium transition-all border border-slate-800 hover:border-red-900/50"
        >
          <LogOut size={18} /> Logout securely
        </button>
      </div>
    </aside>
  );
};

export default PremiumAdminSidebar;
