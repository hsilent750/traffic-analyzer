import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  LineChart, Line, PieChart, Pie, AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell
} from 'recharts'
import '../styles/AnalyticsPage.css'
import { getApiUrl } from '../api'

export default function AnalyticsPage() {
  const navigate = useNavigate()
  const [hourlyData, setHourlyData] = useState([])
  const [congestionData, setCongestionData] = useState([])
  const [speedData, setSpeedData] = useState([])
  const [roadData, setRoadData] = useState([])
  const [loading, setLoading] = useState(true)
  const [dateRange, setDateRange] = useState('24')

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (!token) {
      navigate('/', { replace: true })
      return
    }

    loadAnalytics(token)
  }, [navigate, dateRange])

  const loadAnalytics = async (token) => {
    setLoading(true)
    try {
      // Fetch hourly analytics
      const hourlyRes = await fetch(getApiUrl(`/traffic/analytics/hourly?hours=${dateRange}`), {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (hourlyRes.ok) {
        const hourly = await hourlyRes.json()
        setHourlyData(hourly)
        setSpeedData(hourly) // Use same data for speed trends
      }

      // Fetch congestion breakdown
      const congestionRes = await fetch(getApiUrl('/traffic/kpi/summary'), {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (congestionRes.ok) {
        const kpi = await congestionRes.json()
        setCongestionData([
          { name: 'Low', value: kpi.low_congestion_roads || 0, fill: '#10b981' },
          { name: 'Medium', value: kpi.medium_congestion_roads || 0, fill: '#f59e0b' },
          { name: 'High', value: kpi.high_congestion_roads || 0, fill: '#ef4444' }
        ])
      }

      // Fetch road analytics
      const roadsRes = await fetch(getApiUrl('/traffic/roads'), {
        headers: { Authorization: `Bearer ${token}` }
      })
      if (roadsRes.ok) {
        const roads = await roadsRes.json()
        const roadAnalytics = await Promise.all(
          roads.map(async (road) => {
            const res = await fetch(getApiUrl(`/traffic/roads/${road._id}/analytics`), {
              headers: { Authorization: `Bearer ${token}` }
            })
            if (res.ok) {
              const data = await res.json()
              return {
                name: road.name,
                speed: data.average_speed,
                vehicles: data.total_vehicles
              }
            }
            return null
          })
        )
        setRoadData(roadAnalytics.filter(d => d !== null))
      }
    } catch (err) {
      console.error('Failed to load analytics:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="analytics-container"><p className="loading">📊 Loading analytics...</p></div>
  }

  return (
    <div className="analytics-container">
      <header className="analytics-header">
        <div className="header-left">
          <img src="/logo.png" alt="Traffic Analyzer" className="logo-image" />
          <h1 className="logo-text">Analytics Dashboard</h1>
        </div>
        <div className="header-right">
          <button className="btn-secondary" onClick={() => navigate('/dashboard')}>← Back to Dashboard</button>
        </div>
      </header>

      <div className="analytics-controls">
        <label>Time Range:</label>
        <select value={dateRange} onChange={(e) => setDateRange(e.target.value)}>
          <option value="24">Last 24 Hours</option>
          <option value="72">Last 3 Days</option>
          <option value="168">Last 7 Days</option>
          <option value="720">Last Month</option>
        </select>
      </div>

      {/* Traffic Volume by Hour */}
      <div className="chart-card">
        <h2>📈 Traffic Volume by Hour</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={hourlyData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="hour" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line 
              type="monotone" 
              dataKey="vehicles" 
              stroke="#3b82f6" 
              strokeWidth={2}
              dot={{ fill: '#3b82f6' }}
              name="Vehicle Count"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Congestion Distribution */}
      <div className="charts-row">
        <div className="chart-card half">
          <h2>🚦 Congestion Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={congestionData}
                dataKey="value"
                nameKey="name"
                cx="50%"
                cy="50%"
                outerRadius={100}
                label={({ name, value }) => `${name}: ${value}`}
              >
                {congestionData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.fill} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Speed Trends */}
        <div className="chart-card half">
          <h2>🏎️ Average Speed Trends</h2>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={speedData}>
              <defs>
                <linearGradient id="colorSpeed" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.8}/>
                  <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hour" />
              <YAxis />
              <Tooltip />
              <Area 
                type="monotone" 
                dataKey="avg_speed" 
                stroke="#8b5cf6" 
                fillOpacity={1} 
                fill="url(#colorSpeed)"
                name="Avg Speed (km/h)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Road Performance */}
      <div className="chart-card">
        <h2>🛣️ Road Performance by Average Speed</h2>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={roadData} layout="vertical">
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" />
            <YAxis dataKey="name" type="category" width={150} />
            <Tooltip />
            <Legend />
            <Bar dataKey="speed" fill="#10b981" name="Avg Speed (km/h)" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="analytics-footer">
        <p>
          Data updated in real-time • Last refresh:{' '}
          {new Date().toLocaleTimeString('en-KE', {
            timeZone: 'Africa/Nairobi',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit',
          })}
        </p>
      </div>
    </div>
  )
}
