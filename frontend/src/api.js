const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const API_BASE = '/api';

export const getApiUrl = (endpoint) => {
  return `${API_URL}${API_BASE}${endpoint}`;
};

// Authentication helper
export const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    Authorization: `Bearer ${token}`,
    'Content-Type': 'application/json',
  };
};

// API call example
export const createTrafficRecord = async (data) => {
  const response = await fetch(getApiUrl('/traffic/records'), {
    method: 'POST',
    headers: getAuthHeaders(),
    body: JSON.stringify(data),
  });

  if (!response.ok) {
    throw new Error('Failed to create traffic record');
  }

  return response.json();
};
