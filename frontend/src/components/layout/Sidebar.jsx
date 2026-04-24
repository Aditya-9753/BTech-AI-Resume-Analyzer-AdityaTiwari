import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const Sidebar = () => {
  const location = useLocation();
  const { handleLogout } = useAuth();

  const menuItems = [
    { icon: '📤', label: 'Upload Resume', href: '/upload' },
    { icon: '📚', label: 'History', href: '/history' },
    { icon: '🏠', label: 'Home', href: '/' }
  ];

  const isActive = (href) => location.pathname === href;

  return (
    <div className="hidden md:flex flex-col w-64 bg-gradient-to-b from-blue-600 to-purple-600 text-white h-screen shadow-lg">
      <div className="p-6 border-b border-white border-opacity-20">
        <h2 className="text-xl font-bold">🤖 Menu</h2>
      </div>

      <nav className="flex-1 p-4 space-y-2">
        {menuItems.map((item) => (
          <Link
            key={item.href}
            to={item.href}
            className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-all ${
              isActive(item.href)
                ? 'bg-white text-blue-600 font-bold'
                : 'text-white hover:bg-white hover:bg-opacity-20'
            }`}
          >
            <span className="text-xl">{item.icon}</span>
            <span>{item.label}</span>
          </Link>
        ))}
      </nav>

      <div className="p-4 border-t border-white border-opacity-20">
        <button
          onClick={handleLogout}
          className="w-full px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-lg font-medium transition-colors flex items-center justify-center gap-2"
        >
          <span>🚪</span> Logout
        </button>
      </div>
    </div>
  );
};

export default Sidebar;
