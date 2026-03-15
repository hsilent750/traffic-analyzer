import { useEffect, useState, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import './AdminUsers.css';
import { getApiUrl } from './api';

export default function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [newEmail, setNewEmail] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [newRole, setNewRole] = useState('public');
  const navigate = useNavigate();

  const token = localStorage.getItem('token');
  const role = localStorage.getItem('role');

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(getApiUrl('/users'), {
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) throw new Error('Failed to load users');
      const data = await res.json();
      setUsers(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    if (role !== 'admin') {
      navigate('/dashboard', { replace: true });
      return;
    }
    fetchUsers();
  }, [role, navigate, fetchUsers]);

  async function changeRole(userId, newRole) {
    setError('');
    try {
      const res = await fetch(getApiUrl(`/users/${userId}/role`), {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ role: newRole }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || 'Failed to update role');
      }
      await fetchUsers();
    } catch (err) {
      setError(err.message);
    }
  }

  async function addUser(e) {
    e.preventDefault();
    setError('');
    try {
      const res = await fetch(getApiUrl('/users'), {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          email: newEmail,
          password: newPassword,
          role: newRole,
        }),
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || 'Failed to create user');
      }
      setNewEmail('');
      setNewPassword('');
      setNewRole('public');
      await fetchUsers();
    } catch (err) {
      setError(err.message);
    }
  }

  async function deleteUser(userId) {
    setError('');
    try {
      const res = await fetch(getApiUrl(`/users/${userId}`), {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || 'Failed to delete user');
      }
      await fetchUsers();
    } catch (err) {
      setError(err.message);
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    navigate('/');
  };

  return (
    <div className="admin-container">
      {/* Header */}
      <header className="admin-header">
        <div className="header-left">
          <img src="/logo.png" alt="Traffic Analyzer" className="logo-image" />
          <h1 className="logo-text">Traffic Analyzer</h1>
          <nav className="breadcrumb">
            <Link to="/dashboard">Dashboard</Link> / <span>Admin</span>
          </nav>
        </div>
        <div className="header-right">
          <button className="btn-secondary">Profile</button>
          <button className="btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </header>

      <div className="admin-layout">
        {/* Sidebar */}
        <aside className="sidebar">
          <nav className="sidebar-nav">
            <Link to="/dashboard" className="nav-item">
              📊 Dashboard
            </Link>
            <Link to="/roads" className="nav-item">
              🛣️ Roads
            </Link>
            <Link to="/traffic" className="nav-item">
              🚗 Traffic
            </Link>
            <Link to="/admin" className="nav-item active">
              👥 Users
            </Link>
          </nav>
        </aside>

        {/* Main Content */}
        <main className="admin-main">
          <section className="admin-card">
            <h2>👥 Manage Users</h2>
            <p>Assign roles to users: admin, operator, analyst, or public</p>
          </section>

          {/* Add user form */}
          <section className="admin-card">
            <h3>Add User</h3>
            <form onSubmit={addUser} className="add-user-form">
              <div className="form-row">
                <input
                  placeholder="email"
                  value={newEmail}
                  onChange={(e) => setNewEmail(e.target.value)}
                  required
                />
                <input
                  placeholder="password"
                  type="password"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  required
                />
                <select
                  value={newRole}
                  onChange={(e) => setNewRole(e.target.value)}
                >
                  <option value="public">public</option>
                  <option value="operator">operator</option>
                  <option value="analyst">analyst</option>
                  <option value="admin">admin</option>
                </select>
                <button className="btn-primary" type="submit">
                  Create
                </button>
              </div>
            </form>
          </section>

          {error && <div className="error-message">🔴 {error}</div>}

          {loading ? (
            <div className="admin-card">
              <p>Loading users…</p>
            </div>
          ) : users.length === 0 ? (
            <div className="admin-card">
              <p>No users found</p>
            </div>
          ) : (
            <div className="table-container">
              <table className="users-table">
                <thead>
                  <tr>
                    <th>Email</th>
                    <th>Current Role</th>
                    <th>Change Role</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u._id}>
                      <td className="email-cell">{u.email}</td>
                      <td className="role-cell">
                        <span className={`role-badge role-${u.role}`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="action-cell">
                        <select
                          defaultValue={u.role}
                          onChange={(e) => changeRole(u._id, e.target.value)}
                          className="role-select"
                        >
                          <option value="public">public</option>
                          <option value="operator">operator</option>
                          <option value="analyst">analyst</option>
                          <option value="admin">admin</option>
                        </select>
                        <button
                          className="btn-primary"
                          onClick={() => deleteUser(u._id)}
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
