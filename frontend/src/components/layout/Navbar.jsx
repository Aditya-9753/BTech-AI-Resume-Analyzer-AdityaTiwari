import React from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';

const Navbar = () => {
  const { token, user, handleLogout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const isHomePage = location.pathname === '/';
  const isAdmin = user?.role === 'admin';

  const navlinks = [
    token && !isAdmin && { label: '📊 Dashboard', href: '/user-dashboard' },
    token && { label: '📤 Upload', href: '/upload' },
    token && { label: '📚 History', href: '/history' },
    token && isAdmin && { label: '⚙️ Admin Dashboard', href: '/dashboard' }
  ].filter(Boolean);

  return (
    <nav className="bg-white shadow-md sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 py-4 flex justify-between items-center">
        <Link to="/" className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent hover:opacity-80 transition-opacity">
          🤖 AI Resume Analyzer
        </Link>

        <div className="flex items-center gap-4">
          {navlinks.map((link) => (
            <Link
              key={link.href}
              to={link.href}
              className="px-4 py-2 text-gray-700 hover:text-blue-600 font-medium transition-colors"
            >
              {link.label}
            </Link>
          ))}

          {token && (
            <div className="flex items-center gap-4">
              <div className="hidden sm:flex items-center gap-2 bg-slate-50 px-3 py-1.5 rounded-full border border-slate-200">
                <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-purple-500 flex items-center justify-center text-white font-bold text-sm shadow-sm">
                  {user?.full_name?.charAt(0) || user?.email?.charAt(0) || 'U'}
                </div>
                <div className="flex flex-col pr-2">
                  <span className="text-sm font-semibold text-slate-800 leading-tight">{user?.full_name || 'User'}</span>
                  <span className={`text-[10px] uppercase tracking-wider font-bold ${isAdmin ? 'text-purple-600' : 'text-blue-600'} leading-none`}>
                    {isAdmin ? 'Admin' : 'Normal User'}
                  </span>
                </div>
              </div>
              <button
                onClick={() => {
                  handleLogout();
                  navigate('/login');
                }}
                className="px-4 py-2 border-2 border-red-600 text-red-600 rounded-lg hover:bg-red-50 transition-colors font-medium ml-2"
              >
                Logout
              </button>
            </div>
          )}

          {!token && !isHomePage && (
            <div className="flex gap-2">
              <Link
                to="/login"
                className="px-4 py-2 border-2 border-blue-600 text-blue-600 rounded-lg hover:bg-blue-50 transition-colors font-medium"
              >
                Login
              </Link>
              <Link
                to="/register"
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
              >
                Register
              </Link>
            </div>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
