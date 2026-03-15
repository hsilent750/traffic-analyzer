import { useState } from 'react'
import '../styles/ExportReports.css'
import { getApiUrl } from '../api'

export default function ExportReports() {
  const [startDate, setStartDate] = useState(new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString().split('T')[0])
  const [endDate, setEndDate] = useState(new Date().toISOString().split('T')[0])
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState(null)

  const loadSummary = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem('token')
      const res = await fetch(
        getApiUrl(`/traffic/export/summary?start_date=${startDate}T00:00:00&end_date=${endDate}T23:59:59`),
        { headers: { Authorization: `Bearer ${token}` } }
      )
      if (res.ok) {
        setSummary(await res.json())
      }
    } catch (err) {
      console.error('Failed to load summary:', err)
    } finally {
      setLoading(false)
    }
  }

  const exportCSV = async () => {
    setLoading(true)
    try {
      const token = localStorage.getItem('token')
      const res = await fetch(
        getApiUrl(`/traffic/export/csv?start_date=${startDate}T00:00:00&end_date=${endDate}T23:59:59`),
        { headers: { Authorization: `Bearer ${token}` } }
      )
      if (res.ok) {
        const data = await res.json()
        downloadFile(data.content, data.filename, 'text/csv')
      }
    } catch (err) {
      console.error('Failed to export CSV:', err)
    } finally {
      setLoading(false)
    }
  }

  const downloadFile = (content, filename, type) => {
    const blob = new Blob([content], { type })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    document.body.removeChild(a)
  }

  return (
    <div className="export-reports-container">
      <h2>📊 Export & Reports</h2>

      <div className="filter-section">
        <h3>Date Range</h3>
        <div className="date-inputs">
          <div className="form-group">
            <label>From:</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label>To:</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
          <button
            className="btn-primary"
            onClick={loadSummary}
            disabled={loading}
          >
            {loading ? '⏳ Loading...' : '📈 Load Report'}
          </button>
        </div>
      </div>

      {summary && (
        <div className="summary-section">
          <h3>Report Summary</h3>
          <div className="summary-grid">
            <div className="summary-card">
              <span className="label">📅 Period</span>
              <span className="value">{summary.date_range}</span>
            </div>
            <div className="summary-card">
              <span className="label">📍 Roads</span>
              <span className="value">{summary.total_roads}</span>
            </div>
            <div className="summary-card">
              <span className="label">📊 Records</span>
              <span className="value">{summary.total_records}</span>
            </div>
            <div className="summary-card">
              <span className="label">🚗 Total Vehicles</span>
              <span className="value">{summary.total_vehicles.toLocaleString()}</span>
            </div>
            <div className="summary-card">
              <span className="label">🏎️ Avg Speed</span>
              <span className="value">{summary.avg_speed} km/h</span>
            </div>
            <div className="summary-card">
              <span className="label">⚠️ High Congestion</span>
              <span className="value">{summary.high_congestion_pct}%</span>
            </div>
            <div className="summary-card">
              <span className="label">🟡 Medium Congestion</span>
              <span className="value">{summary.medium_congestion_pct}%</span>
            </div>
            <div className="summary-card">
              <span className="label">📈 Speed Range</span>
              <span className="value">{summary.min_speed} - {summary.max_speed} km/h</span>
            </div>
          </div>
        </div>
      )}

      <div className="export-section">
        <h3>Export Data</h3>
        <div className="export-buttons">
          <button
            className="btn-secondary export-csv"
            onClick={exportCSV}
            disabled={loading}
          >
            📥 Export as CSV
          </button>
          <button
            className="btn-secondary export-pdf"
            onClick={() => window.print()}
          >
            📄 Export as PDF
          </button>
        </div>
      </div>
    </div>
  )
}
