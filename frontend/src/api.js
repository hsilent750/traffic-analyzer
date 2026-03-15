// Central API configuration
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const API_BASE = import.meta.env.VITE_API_BASE || '/api'

export const getApiUrl = (endpoint) => {
  return `${API_URL}${API_BASE}${endpoint}`
}

export default API_URL
