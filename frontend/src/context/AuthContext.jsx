import React, { createContext, useContext } from 'react';

export const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

/**
 * Helper function to check if user is admin
 */
export const isUserAdmin = (user) => {
  if (!user) return false;
  return user.role === 'admin';
};

/**
 * Helper function to check if user has specific role
 */
export const hasRole = (user, role) => {
  if (!user) return false;
  return user.role === role;
};
