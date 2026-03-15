import { useState, useMemo } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import './App.css';

const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function getPasswordStrength(password) {
  const lengthOK = password.length >= 8;
  const hasUpper = /[A-Z]/.test(password);
  const hasLower = /[a-z]/.test(password);
  const hasDigit = /\d/.test(password);
  const hasSpecial = /[^A-Za-z0-9]/.test(password);

  const score = [lengthOK, hasUpper, hasLower, hasDigit, hasSpecial].filter(Boolean).length;

  if (!password) return { label: 'Password is required', level: 'weak', score, checks: { lengthOK, hasUpper, hasLower, hasDigit, hasSpecial } };
  if (score <= 2) return { label: 'Weak password', level: 'weak', score, checks: { lengthOK, hasUpper, hasLower, hasDigit, hasSpecial } };
  if (score === 3 || score === 4) return { label: 'Medium strength', level: 'medium', score, checks: { lengthOK, hasUpper, hasLower, hasDigit, hasSpecial } };
  return { label: 'Strong password', level: 'strong', score, checks: { lengthOK, hasUpper, hasLower, hasDigit, hasSpecial } };
}

export default function Register() {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [touched, setTouched] = useState({ email: false, password: false });

  const emailValid = useMemo(() => emailRegex.test(email), [email]);
  const passwordStrength = useMemo(() => getPasswordStrength(password), [password]);

  const canSubmit = emailValid && passwordStrength.level === 'strong' && !loading;

  const handleRegister = async (e) => {
    e.preventDefault();
    setTouched({ email: true, password: true });
    if (!canSubmit) {
      setError('Please fix the highlighted fields before continuing.');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const apiBase = import.meta.env.VITE_API_BASE || '/api';
      const res = await fetch(`${apiUrl}${apiBase}/users/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || 'Registration failed');
      }
      navigate('/', { replace: true });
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
          <h1>Create account</h1>
          <p>Register to access the traffic analytics dashboard.</p>
        </div>

        <form onSubmit={handleRegister} className="auth-form">
          <div className={`form-group ${touched.email && !emailValid ? 'has-error' : ''}`}>
            <label htmlFor="reg-email">Email</label>
            <input
              id="reg-email"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                if (!touched.email) setTouched((t) => ({ ...t, email: true }));
              }}
              type="email"
              placeholder="you@example.com"
              required
            />
            {touched.email && !emailValid && (
              <span className="field-error">Enter a valid email address.</span>
            )}
          </div>

          <div className={`form-group ${touched.password && passwordStrength.level === 'weak' ? 'has-error' : ''}`}>
            <label htmlFor="reg-password">Password</label>
            <input
              id="reg-password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                if (!touched.password) setTouched((t) => ({ ...t, password: true }));
              }}
              type="password"
              placeholder="At least 8 characters"
              required
            />
            <div className="password-strength">
              <div className={`strength-bar ${passwordStrength.level}`} />
              <span className={`strength-label ${passwordStrength.level}`}>{passwordStrength.label}</span>
            </div>
            <ul className="password-checklist">
              <li className={passwordStrength.checks.lengthOK ? 'ok' : ''}>At least 8 characters</li>
              <li className={passwordStrength.checks.hasUpper ? 'ok' : ''}>Uppercase letter</li>
              <li className={passwordStrength.checks.hasLower ? 'ok' : ''}>Lowercase letter</li>
              <li className={passwordStrength.checks.hasDigit ? 'ok' : ''}>Number</li>
              <li className={passwordStrength.checks.hasSpecial ? 'ok' : ''}>Special character</li>
            </ul>
          </div>

          {error && <div className="error-message">{error}</div>}

          <button className="btn-primary" disabled={!canSubmit}>
            {loading ? '🔄 Creating...' : 'Create account'}
          </button>
        </form>

        <div className="auth-footer">
          <p>
            Already have an account? <Link to="/">Back to Login</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
