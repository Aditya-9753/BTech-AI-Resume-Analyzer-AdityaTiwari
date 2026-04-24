import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

/**
 * AdminRoute: Protects admin-level routes
 * Only allows access to authenticated users with 'admin' role
 */
const AdminRoute = ({ children }) => {
  const { token, user } = useAuth();

  // 🔐 Check token
  if (!token) {
    return <Navigate to="/login" replace />;
  }

  // 🔐 Check admin role
  if (!user || user.role !== 'admin') {
    return <Navigate to="/" replace />;
  }

  // ✅ User is admin - allow access
  return children;
};

export default AdminRoute;