import { useEffect, useState, useCallback } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import './AdminUsers.css'
import { useTrafficWebSocket } from './useTrafficWebSocket'
import { getApiUrl } from './api'

export default function TrafficView() {
  const [records, setRecords] = useState([])
  const [roads, setRoads] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [form, setForm] = useState({
    road_id: '',
    vehicle_count: 100,
    average_speed: 50,
    incident_type: '',
  })
  const [editingId, setEditingId] = useState(null)  // hold id when editing a record
  const navigate = useNavigate()
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')
  const canAdd = role === 'admin' || role === 'operator'

  const loadData = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const headers = { Authorization: `Bearer ${token}` }
      const [recRes, roadsRes] = await Promise.all([
        fetch(getApiUrl('/traffic/records'), { headers }),
        fetch(getApiUrl('/traffic/roads'), { headers }),
      ])
      if (!recRes.ok) throw new Error('Failed to load records')
      if (!roadsRes.ok) throw new Error('Failed to load roads')
      const [recData, roadsData] = await Promise.all([recRes.json(), roadsRes.json()])
      // ensure newest record appears first
      recData.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
      setRecords(recData)
      setRoads(roadsData)
      if (roadsData.length > 0 && !form.road_id) {
        setForm((f) => ({ ...f, road_id: roadsData[0]._id }))
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }, [token, form.road_id])

  useTrafficWebSocket(() => loadData())

  useEffect(() => {
    if (!token) {
      navigate('/', { replace: true })
      return
    }
    loadData()
  }, [navigate, token, loadData])

  async function handleSubmit(e) {
    e.preventDefault()
    if (!canAdd || !form.road_id) return
    setSubmitting(true)
    setError('')
    try {
      const body = {
        road_id: form.road_id,
        vehicle_count: Number(form.vehicle_count),
        average_speed: Number(form.average_speed),
      }
      if (form.incident_type) body.incident_type = form.incident_type
      // if editing, call PUT endpoint
      let res
      if (editingId) {
        res = await fetch(getApiUrl(`/traffic/records/${editingId}`), {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(body),
        })
      } else {
        res = await fetch(getApiUrl('/traffic/records'), {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(body),
        })
      }
      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        throw new Error(data.detail || 'Failed to add record')
      }
      setForm((f) => ({ ...f, vehicle_count: 100, average_speed: 50, incident_type: '' }))
      setEditingId(null)
      await loadData()
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const roadMap = Object.fromEntries(roads.map((r) => [r._id, r.name]))

  const getIncidentLabel = (r) => {
    if (r.incident_type === 'accident') return '💥 Accident'
    if (r.incident_type === 'police_check') return '👮 Police check'
    if (r.incident_type === 'High') return '🚨 High (hazard)'
    if (r.incident_type === 'Medium') return '🚧 Medium (caution)'
    if (r.incident_type === 'Low') return '✅ Low (clear)'
    return r.congestion_level ? `${r.congestion_level} congestion` : '-'
  }

  const formatDate = (ts) => {
    if (!ts) return '-'
    const d = new Date(ts)
    // Always show time in Nairobi (Kenya) timezone
    return d.toLocaleString('en-KE', {
      timeZone: 'Africa/Nairobi',
      year: 'numeric',
      month: 'short',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    })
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
            <Link to="/dashboard">Dashboard</Link> / <span>Traffic</span>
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
            <Link to="/roads" className="nav-item">🛣️ Roads</Link>
            <Link to="/traffic" className="nav-item active">🚗 Traffic</Link>
            {role === 'admin' && <Link to="/admin" className="nav-item">👥 Users</Link>}
          </nav>
        </aside>

        <main className="admin-main">
          <section className="admin-card">
            <h2>🚗 Traffic Records</h2>
            <p>View and add traffic data. Operators can report incidents.</p>
          </section>

          {canAdd && (
            <section className="admin-card">
              <h3>Add Record</h3>
              <form onSubmit={handleSubmit} className="traffic-form">
                <div className="form-row">
                  <label>Road</label>
                  <select
                    value={form.road_id}
                    onChange={(e) => setForm((f) => ({ ...f, road_id: e.target.value }))}
                    required
                  >
                    <option value="">Select road…</option>
                    {roads.map((r) => (
                      <option key={r._id} value={r._id}>{r.name}</option>
                    ))}
                  </select>
                </div>
                <div className="form-row">
                  <label>Vehicle count</label>
                  <input
                    type="number"
                    min={1}
                    value={form.vehicle_count}
                    onChange={(e) => setForm((f) => ({ ...f, vehicle_count: e.target.value }))}
                    required
                  />
                </div>
                <div className="form-row">
                  <label>Avg speed (km/h)</label>
                  <input
                    type="number"
                    min={0}
                    step={0.1}
                    value={form.average_speed}
                    onChange={(e) => setForm((f) => ({ ...f, average_speed: e.target.value }))}
                    required
                  />
                </div>
                <div className="form-row">
                  <label>Incident type</label>
                  <select
                    value={form.incident_type}
                    onChange={(e) => setForm((f) => ({ ...f, incident_type: e.target.value }))}
                  >
                    <option value="">None (congestion only)</option>
                    <option value="accident">💥 Accident</option>
                    <option value="police_check">👮 Police check</option>
                    <option value="High">🚨 High (hazard)</option>
                    <option value="Medium">🚧 Medium (caution)</option>
                    <option value="Low">✅ Low (clear)</option>
                  </select>
                </div>
                <button type="submit" className="btn-primary" disabled={submitting}>
                  {submitting ? (editingId ? 'Saving…' : 'Adding…') : (editingId ? 'Save changes' : 'Add record')}
                </button>
                {editingId && (
                  <button
                    type="button"
                    className="btn-secondary"
                    style={{marginLeft:8}}
                    onClick={() => {
                      setEditingId(null)
                      setForm((f) => ({ ...f, vehicle_count: 100, average_speed: 50, incident_type: '' }))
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
            <div className="admin-card"><p>Loading records…</p></div>
          ) : records.length === 0 ? (
            <div className="admin-card"><p>No traffic records yet.</p></div>
          ) : (
            <div className="table-container">
              <table className="users-table">
                <thead>
                  <tr>
                    <th>Road</th>
                    <th>Vehicles</th>
                    <th>Avg speed</th>
                    <th>Congestion</th>
                    <th>Incident</th>
                    <th>Time</th>
                    {canAdd && <th>Actions</th>}
                  </tr>
                </thead>
                <tbody>
                  {records.slice(0, 100).map((r) => (
                    <tr key={r._id}>
                      <td>{roadMap[r.road_id] || r.road_id}</td>
                      <td>{r.vehicle_count}</td>
                      <td>{r.average_speed} km/h</td>
                      <td><span className={`role-badge role-${r.congestion_level?.toLowerCase()}`}>{r.congestion_level}</span></td>
                      <td>{getIncidentLabel(r)}</td>
                      <td className="date-cell">{formatDate(r.timestamp)}</td>
                      {canAdd && (
                        <td>
                          <div className="action-buttons">
                            <button
                              className="btn-secondary action-btn"
                              onClick={() => {
                                setEditingId(r._id)
                                setForm({
                                  road_id: r.road_id,
                                  vehicle_count: r.vehicle_count,
                                  average_speed: r.average_speed,
                                  incident_type: r.incident_type || '',
                                })
                              }}
                            >Edit</button>
                            <button
                              className="btn-secondary action-btn"
                              onClick={async () => {
                                if (!window.confirm('Delete this record?')) return
                                setError('')
                                try {
                                  const res = await fetch(getApiUrl(`/traffic/records/${r._id}`), {
                                    method: 'DELETE',
                                    headers: { Authorization: `Bearer ${token}` },
                                  })
                                  if (!res.ok) throw new Error('Failed to delete')
                                  await loadData()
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
              {records.length > 100 && <p className="table-note">Showing latest 100 of {records.length}</p>}
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
