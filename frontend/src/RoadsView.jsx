import { useEffect, useState, useCallback } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import './AdminUsers.css'
import { useTrafficWebSocket } from './useTrafficWebSocket'
import { getApiUrl } from './api'

export default function RoadsView() {
  const [roads, setRoads] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({ name: '', location: '', road_type: 'urban' })
  const [editingId, setEditingId] = useState(null)
  const navigate = useNavigate()
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  const canAdd = role === 'admin'

  const loadRoads = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const res = await fetch(getApiUrl('/traffic/roads'), {
        headers: { Authorization: `Bearer ${token}` },
      })
      if (!res.ok) throw new Error('Failed to load roads')
      const data = await res.json()
      setRoads(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [token])

  useTrafficWebSocket((type) => { if (type === 'roads_updated') loadRoads() })

  useEffect(() => {
    if (!token) {
      navigate('/', { replace: true })
      return
    }
    loadRoads()
  }, [navigate, token, loadRoads])

  if (!token) {
    return null
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!canAdd) return
    setSubmitting(true)
    setError('')
    try {
      let res
      if (editingId) {
        res = await fetch(getApiUrl(`/traffic/roads/${editingId}`), {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            name: form.name.trim(),
            location: form.location.trim(),
            road_type: form.road_type,
          }),
        })
      } else {
        res = await fetch(getApiUrl('/traffic/roads'), {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            name: form.name.trim(),
            location: form.location.trim(),
            road_type: form.road_type,
          }),
        })
      }
      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        throw new Error(data.detail || 'Failed to add road')
      }
      setForm({ name: '', location: '', road_type: 'urban' })
      setEditingId(null)
      await loadRoads()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    navigate('/')
  }

  return (
    <div className="admin-container">
      <header className="admin-header">
        <div className="header-left">
          <img src="/logo.png" alt="Traffic Analyzer" className="logo-image" />
          <h1 className="logo-text">Traffic Analyzer</h1>
          <nav className="breadcrumb">
            <Link to="/dashboard">Dashboard</Link> / <span>Roads</span>
          </nav>
        </div>
        <div className="header-right">
          <button className="btn-secondary">Profile</button>
          <button className="btn-secondary" onClick={handleLogout}>Logout</button>
        </div>
      </header>

      <div className="admin-layout">
        <aside className="sidebar">
          <nav className="sidebar-nav">
            <Link to="/dashboard" className="nav-item">📊 Dashboard</Link>
            <Link to="/roads" className="nav-item active">🛣️ Roads</Link>
            <Link to="/traffic" className="nav-item">🚗 Traffic</Link>
            {role === 'admin' && <Link to="/admin" className="nav-item">👥 Users</Link>}
          </nav>
        </aside>

        <main className="admin-main">
          <section className="admin-card">
            <h2>🛣️ Roads</h2>
            <p>Monitored roads in Nairobi. Admins can add new roads.</p>
          </section>

          {canAdd && (
            <section className="admin-card">
              <h3>Add Road</h3>
              <form onSubmit={handleSubmit} className="traffic-form">
                <div className="form-row">
                  <label>Name</label>
                  <input
                    type="text"
                    placeholder="e.g. Mombasa Road"
                    value={form.name}
                    onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                    required
                  />
                </div>
                <div className="form-row">
                  <label>Location (lat, lng)</label>
                  <input
                    type="text"
                    placeholder="-1.3032, 36.8845"
                    value={form.location}
                    onChange={(e) => setForm((f) => ({ ...f, location: e.target.value }))}
                    required
                  />
                </div>
                <div className="form-row">
                  <label>Type</label>
                  <select
                    value={form.road_type}
                    onChange={(e) => setForm((f) => ({ ...f, road_type: e.target.value }))}
                  >
                    <option value="urban">Urban</option>
                    <option value="highway">Highway</option>
                    <option value="rural">Rural</option>
                  </select>
                </div>
                <button type="submit" className="btn-primary" disabled={submitting}>
                  {submitting ? (editingId ? 'Saving…' : 'Adding…') : (editingId ? 'Save changes' : 'Add road')}
                </button>
                {editingId && (
                  <button
                    type="button"
                    className="btn-secondary"
                    style={{marginLeft:8}}
                    onClick={() => {
                      setEditingId(null)
                      setForm({ name: '', location: '', road_type: 'urban' })
                    }}
                  >
                    Cancel
                  </button>
                )}
              </form>
            </section>
          )}

          {error && <div className="error-message">🔴 {error}</div>}

          {loading ? (
            <div className="admin-card"><p>Loading roads…</p></div>
          ) : roads.length === 0 ? (
            <div className="admin-card"><p>No roads yet. {canAdd ? 'Add one above.' : ''}</p></div>
          ) : (
            <div className="table-container">
              <table className="users-table">
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Location</th>
                    <th>Type</th>
                    {canAdd && <th>Actions</th>}
                  </tr>
                </thead>
                <tbody>
                  {roads.map((r) => (
                    <tr key={r._id}>
                      <td className="email-cell">{r.name}</td>
                      <td className="date-cell">{r.location}</td>
                      <td><span className={`role-badge role-${r.road_type}`}>{r.road_type}</span></td>
                      {canAdd && (
                        <td>
                          <div className="action-buttons">
                            <button
                              className="btn-secondary action-btn"
                              onClick={() => {
                                setEditingId(r._id)
                                setForm({
                                  name: r.name,
                                  location: r.location,
                                  road_type: r.road_type,
                                })
                              }}
                            >Edit</button>
                            <button
                              className="btn-secondary action-btn"
                              onClick={async () => {
                                if (!window.confirm('Delete this road?')) return
                                setError('')
                                try {
                                  const res = await fetch(getApiUrl(`/traffic/roads/${r._id}`), {
                                    method: 'DELETE',
                                    headers: { Authorization: `Bearer ${token}` },
                                  })
                                  if (!res.ok) throw new Error('Failed to delete')
                                  await loadRoads()
                                } catch (err) {
                                  setError(err.message)
                                }
                              }}
                            >Delete</button>
                          </div>
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
