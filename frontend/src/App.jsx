import React, { useState, useEffect } from 'react';
import AppRouter from './router/routes';
import { AuthContext } from './context/AuthContext';
import axios from 'axios';

// Global HTTP Interceptor to automatically logout on 401 Unauthorized
axios.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      if (window.location.pathname !== '/login') {
        console.warn('401 Unauthorized detected! Automatically resetting session.');
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    try {
      const savedToken = localStorage.getItem('token');
      const savedUser = localStorage.getItem('user');

      // ✅ TOKEN CHECK
      if (savedToken && savedToken !== "undefined") {
        setToken(savedToken);
      }

      // ✅ USER SAFE PARSE
      if (savedUser && savedUser !== "undefined") {
        try {
          const parsedUser = JSON.parse(savedUser);
          setUser(parsedUser);
        } catch (err) {
          console.error("Invalid user JSON:", err);
          localStorage.removeItem('user'); // cleanup
        }
      }

    } catch (err) {
      console.error("LocalStorage error:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleLogin = (userData, accessToken) => {
    try {
      // 🔥 userData now includes role from backend
      setUser(userData);
      setToken(accessToken);

      // ✅ SAFE SAVE - userData should include role
      if (accessToken) {
        localStorage.setItem('token', accessToken);
      }

      if (userData) {
        localStorage.setItem('user', JSON.stringify(userData));
      }

    } catch (err) {
      console.error("Login save error:", err);
    }
  };

  const handleLogout = () => {
    setUser(null);
    setToken(null);

    localStorage.removeItem('token');
    localStorage.removeItem('user');
  };

  if (loading) {
    return (
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '100vh'
      }}>
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={{ user, token, handleLogin, handleLogout }}>
      <AppRouter />
    </AuthContext.Provider>
  );
}

export default App;