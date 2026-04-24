import React, { useState } from 'react';
import { loginUser } from '../../api/authApi';
import { useAuth } from '../../context/AuthContext';
import Input from '../common/Input';
import Button from '../common/Button';
import Loader from '../common/Loader';

const LoginForm = ({ onSuccess }) => {
  const { handleLogin } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  const validateForm = () => {
    const newErrors = {};
    if (!email) newErrors.email = 'Email required';
    if (!password) newErrors.password = 'Password required';
    if (password && password.length < 6) newErrors.password = 'Min 6 characters';
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateForm()) return;

    setLoading(true);
    try {
      const result = await loginUser({ email, password });
      handleLogin(result.user || { email }, result.access_token);
      onSuccess?.();
    } catch (err) {
      setErrors({ submit: err.response?.data?.detail || 'Login failed' });
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <Loader />;

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {errors.submit && (
        <div className="p-4 bg-red-100 text-red-700 rounded-lg flex items-center gap-2">
          <span>❌</span> {errors.submit}
        </div>
      )}

      <Input
        label="Email"
        type="email"
        placeholder="your@email.com"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        error={errors.email}
      />

      <div className="relative">
        <Input
          label="Password"
          type={showPassword ? 'text' : 'password'}
          placeholder="••••••"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          error={errors.password}
        />
        <button
          type="button"
          onClick={() => setShowPassword(!showPassword)}
          className="absolute right-3 top-8 text-gray-600 hover:text-gray-800"
        >
          {showPassword ? '👁️' : '👁️‍🗨️'}
        </button>
      </div>

      <Button type="submit" variant="primary" className="w-full">
        🔐 Login
      </Button>
    </form>
  );
};

export default LoginForm;
