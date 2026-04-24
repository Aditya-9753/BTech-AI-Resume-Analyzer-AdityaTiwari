import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

/**
 * ProtectedRoute: Protects user-level routes
 * Only allows access to authenticated users with 'user' role
 */
const ProtectedRoute = ({ children }) => {
  const { token, user } = useAuth();

  // No token = not authenticated
  if (!token) {
    return <Navigate to="/login" replace />;
  }

  // Not a regular user = redirect
  if (!user || user.role !== 'user') {
    return <Navigate to="/" replace />;
  }

  return children;
};

export default ProtectedRoute;
