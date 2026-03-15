import { useState, useMemo } from 'react';
import { Link } from 'react-router-dom';
import './App.css';

const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function App() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [touched, setTouched] = useState({ email: false, password: false });

  const emailValid = useMemo(() => emailRegex.test(email), [email]);
  const passwordValid = useMemo(() => password.length >= 1, [password]);

  const canSubmit = emailValid && passwordValid && !loading;

  const handleLogin = async (e) => {
    e.preventDefault();
    setTouched({ email: true, password: true });
    if (!canSubmit) {
      setError('Please enter a valid email and password.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('username', email);
      formData.append('password', password);

      const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const apiBase = import.meta.env.VITE_API_BASE || '/api';

      try {
        const ping = await fetch(`${apiUrl}${apiBase}/health`, { method: 'GET' });
        if (!ping.ok) {
          throw new Error(`API health check failed: ${ping.status}`);
        }
      } catch (pingErr) {
        console.error('Health check failed', pingErr);
        throw new Error(`Cannot reach API at ${apiUrl}${apiBase}. Check backend is running and CORS settings.`);
      }

      const response = await fetch(`${apiUrl}${apiBase}/users/login`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Invalid credentials');
      }

      const data = await response.json();

      if (rememberMe) {
        localStorage.setItem('token', data.access_token);
      } else {
        localStorage.setItem('token', data.access_token);
      }

      const meRes = await fetch(`${apiUrl}${apiBase}/users/me`, {
        headers: { Authorization: `Bearer ${data.access_token}` },
      });
      if (meRes.ok) {
        const me = await meRes.json();
        localStorage.setItem('role', me.role);
      } else {
        localStorage.setItem('role', 'public');
      }

      window.location.href = '/dashboard';
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <h1>Traffic Analyzer</h1>
          <p>Nairobi Transport Intelligence</p>
        </div>

        <form onSubmit={handleLogin} className="auth-form">
          <div className={`form-group with-icon ${touched.email && !emailValid ? 'has-error' : ''}`}>
            <label htmlFor="email">Email</label>
            <div className="input-wrapper">
              <span className="input-icon">@</span>
              <input
                id="email"
                type="email"
                placeholder="admin@example.com"
                value={email}
                onChange={(e) => {
                  setEmail(e.target.value);
                  if (!touched.email) setTouched((t) => ({ ...t, email: true }));
                }}
                required
              />
            </div>
            {touched.email && !emailValid && (
              <span className="field-error">Enter a valid email address.</span>
            )}
          </div>

          <div className={`form-group with-icon ${touched.password && !passwordValid ? 'has-error' : ''}`}>
            <label htmlFor="password">Password</label>
            <div className="input-wrapper">
              <span className="input-icon">*</span>
              <input
                id="password"
                type="password"
                placeholder="Enter password"
                value={password}
                onChange={(e) => {
                  setPassword(e.target.value);
                  if (!touched.password) setTouched((t) => ({ ...t, password: true }));
                }}
                required
              />
            </div>
            {touched.password && !passwordValid && (
              <span className="field-error">Password is required.</span>
            )}
          </div>

          <div className="auth-row">
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={rememberMe}
                onChange={(e) => setRememberMe(e.target.checked)}
              />
              <span>Remember me</span>
            </label>
            <button
              type="button"
              className="link-button"
              onClick={() => window.alert('Forgot password flow is not implemented yet.')}
            >
              Forgot password?
            </button>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button type="submit" className="btn-primary" disabled={!canSubmit}>
            {loading ? '🔄 Logging in...' : '🔐 Login'}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            New here? <Link to="/register">Create an account</Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export default App;