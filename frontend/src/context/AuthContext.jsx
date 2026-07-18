import React, { createContext, useState, useEffect, useContext } from 'react';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [token, setToken] = useState(localStorage.getItem('token') || null);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const API_URL = 'http://localhost:3000/api';

  useEffect(() => {
    if (token) {
      const claims = parseJwt(token);
      setUser({ email: claims?.name || 'User' });
    } else {
      setUser(null);
    }
    setLoading(false);
  }, [token]);

  const parseJwt = (token) => {
    try {
      return JSON.parse(atob(token.split('.')[1]));
    } catch (e) {
      return null;
    }
  };

  const login = async (email, password) => {
    const response = await fetch(`${API_URL}/users/_login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: email, password }),
    });

    const resBody = await response.json();
    if (!response.ok) {
      throw new Error(resBody.errors || 'Login failed');
    }

    const userData = resBody.data;
    localStorage.setItem('token', userData.token);
    setToken(userData.token);
    return userData;
  };

  const register = async (email, password) => {
    const response = await fetch(`${API_URL}/users`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        id: email,
        password: password,
        name: email.split('@')[0],
        email: email,
        company_name: 'GREENET'
      }),
    });

    const resBody = await response.json();
    if (!response.ok) {
      throw new Error(resBody.errors || 'Registration failed');
    }
    return resBody.data;
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  // Wrapper for authenticated fetch requests
  const authFetch = async (url, options = {}) => {
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_URL}${url}`, {
      ...options,
      headers,
    });

    if (response.status === 401) {
      logout();
      throw new Error('Session expired. Please log in again.');
    }

    return response;
  };

  return (
    <AuthContext.Provider value={{ token, user, loading, login, register, logout, authFetch }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
