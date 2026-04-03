import React, { useState, useEffect, useCallback } from 'react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  ScatterChart,
  Scatter,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  ComposedChart,
} from 'recharts';
import { useNavigate } from 'react-router-dom';
import { getApiUrl } from '../api';
import { useTrafficWebSocket } from '../useTrafficWebSocket';
import './AnalyticsDashboard.css';

/**
 * Advanced Analytics Dashboard Component
 *
 * Features:
 * - Real-time congestion analysis
 * - Trend forecasting visualization
 * - Peak hour patterns
 * - Incident hotspots
 * - Performance metrics
 */

export default function AnalyticsDashboard() {
  const navigate = useNavigate();
  const [congestionData, setCongestionData] = useState([]);
  const [forecastData, setForecastData] = useState(null);
  const [peakHourData, setPeakHourData] = useState([]);
  const [roadStats, setRoadStats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedRoad, setSelectedRoad] = useState(null);
  const [timeRange, setTimeRange] = useState('week'); // week, month, year
  const [isPrintMode, setIsPrintMode] = useState(false);
  const [printDateRange, setPrintDateRange] = useState(null);

  // Check for print mode from URL parameters
  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const print = urlParams.get('print');
    const startDate = urlParams.get('start_date');
    const endDate = urlParams.get('end_date');

    if (print === 'true') {
      setIsPrintMode(true);
      if (startDate && endDate) {
        setPrintDateRange({ start: startDate, end: endDate });
        setTimeRange('custom'); // Use custom range for print
      }
      // Auto-trigger print after data loads
      setTimeout(() => window.print(), 3000);
    }
  }, []);

  // Re-fetch analytics whenever traffic or roads change in real time
  useTrafficWebSocket(() => {
    fetchAnalyticsData();
  });

  const fetchAnalyticsData = useCallback(async () => {
    setLoading(true);
    try {
      const token = localStorage.getItem('token');
      if (!token) {
        navigate('/', { replace: true });
        return;
      }

      const headers = { Authorization: `Bearer ${token}` };

      let apiUrl;
      if (isPrintMode && printDateRange) {
        // Use custom date range for print mode
        apiUrl = getApiUrl(
          `/traffic/analytics/hourly?start_date=${printDateRange.start}T00:00:00&end_date=${printDateRange.end}T23:59:59`
        );
      } else {
        // Map time range to hours for backend hourly analytics
        const rangeToHours = {
          week: 24 * 7,
          month: 24 * 30,
          year: 24 * 365,
        };
        const hours = rangeToHours[timeRange] ?? 24;
        apiUrl = getApiUrl(`/traffic/analytics/hourly?hours=${hours}`);
      }

      // Fetch hourly analytics and derive congestion + peak hours
      const hourlyRes = await fetch(apiUrl, { headers });
      let transformed = [];
      if (hourlyRes.ok) {
        const hourly = await hourlyRes.json();
        transformed = transformHourlyToSeries(hourly);
        setCongestionData(transformed);

        if (hourly.length > 0) {
          const peak = hourly.reduce(
            (best, cur) => (cur.vehicles > (best?.vehicles ?? 0) ? cur : best),
            null
          );
          setPeakHourData({
            peak_hour: peak ? peak.hour : null,
            hourly_distribution: hourly.map((h) => ({
              hour: h.hour,
              congestion: h.incidents ?? 0,
              vehicle_count: h.vehicles ?? 0,
            })),
          });
        } else {
          setPeakHourData({ peak_hour: null, hourly_distribution: [] });
        }
      } else {
        setCongestionData([]);
        setPeakHourData({ peak_hour: null, hourly_distribution: [] });
      }

      // Fetch KPI summary for overall congestion context (optional)
      // Optional: fetch KPI summary for future enhancements
      await fetch(getApiUrl('/traffic/kpi/summary'), { headers }).catch(
        () => {}
      );

      // Fetch roads and per-road analytics to build statistics
      const roadsRes = await fetch(getApiUrl('/traffic/roads'), { headers });
      if (roadsRes.ok) {
        const roads = await roadsRes.json();
        const stats = await Promise.all(
          roads.map(async (road) => {
            try {
              const res = await fetch(
                getApiUrl(`/traffic/roads/${road._id}/analytics`),
                { headers }
              );
              if (!res.ok) return null;
              const data = await res.json();
              const coords = parseLocationToLatLng(road.location);

              // Derive an average congestion percentage for this road
              const avgSpeed = data.average_speed ?? 0;
              let avgCongestion = 0;
              if (avgSpeed > 0) {
                if (avgSpeed > 60) {
                  avgCongestion = 40;
                } else if (avgSpeed >= 30) {
                  avgCongestion = 70;
                } else {
                  avgCongestion = 95;
                }
              }

              return {
                _id: road._id,
                name: road.name,
                avg_speed: data.average_speed,
                avg_congestion: avgCongestion,
                max_vehicles: data.total_vehicles,
                incidents: data.record_count,
                total_records: data.record_count,
                latitude: coords?.latitude,
                longitude: coords?.longitude,
              };
            } catch {
              return null;
            }
          })
        );

        const cleaned = stats.filter((s) => s !== null);
        setRoadStats(cleaned);

        // Simple local "forecast": project last vehicles value forward for selected road
        if (cleaned.length > 0) {
          const baseSeries = transformed;
          const lastPoint = baseSeries[baseSeries.length - 1];
          const projected = Array.from({ length: 7 }).map((_, idx) => ({
            date: `Day ${idx + 1}`,
            predicted_vehicles: lastPoint ? lastPoint.vehicles : 0,
            confidence: 0.8,
          }));
          setForecastData(projected);
        }
      } else {
        setRoadStats([]);
      }
    } catch (error) {
      console.error('Error fetching analytics:', error);
    } finally {
      setLoading(false);
    }
  }, [navigate, timeRange, isPrintMode, printDateRange]);

  useEffect(() => {
    fetchAnalyticsData();
  }, [fetchAnalyticsData]);

  const transformHourlyToSeries = (data) => {
    if (!Array.isArray(data)) return [];

    return data.map((item) => ({
      time: item.hour,
      // Derive a congestion "percentage" from average speed.
      // Tuned to give higher, more realistic congestion values.
      congestion: (() => {
        const speed = item.avg_speed ?? 0;
        if (speed <= 0) return 0;
        if (speed > 60) return 40; // very free‑flowing traffic still has some congestion
        if (speed >= 30) return 70; // moderate speeds → noticeable congestion
        return 95; // very low speeds → heavy congestion
      })(),
      vehicles: item.vehicles ?? 0,
      speed: item.avg_speed ?? 0,
    }));
  };

  function parseLocationToLatLng(location) {
    if (!location || typeof location !== 'string') return null;
    const parts = location.split(',').map((p) => p.trim());
    if (parts.length !== 2) return null;
    const latitude = parseFloat(parts[0]);
    const longitude = parseFloat(parts[1]);
    if (Number.isNaN(latitude) || Number.isNaN(longitude)) return null;
    return { latitude, longitude };
  }

  if (loading) {
    return (
      <div className="analytics-dashboard-container loading">
        Loading analytics...
      </div>
    );
  }

  return (
    <div className="analytics-dashboard-container">
      {/* Header Section */}
      <div className="analytics-header">
        <div className="analytics-header-left">
          <h1>🚦 Traffic Analytics Dashboard</h1>
          <p className="analytics-subtitle">
            Deep insights across Nairobi's road network.
          </p>
        </div>
        <div className="analytics-header-right">
          <div className="analytics-header-controls">
            <select
              value={timeRange}
              onChange={(e) => setTimeRange(e.target.value)}
              className="analytics-select"
            >
              <option value="week">This Week</option>
              <option value="month">This Month</option>
              <option value="year">This Year</option>
            </select>
            <select
              value={selectedRoad || ''}
              onChange={(e) => setSelectedRoad(e.target.value)}
              className="analytics-select"
            >
              <option value="">All Roads</option>
              {roadStats.map((road) => (
                <option key={road._id} value={road._id}>
                  {road.name}
                </option>
              ))}
            </select>
          </div>
          <button
            type="button"
            className="analytics-back-btn"
            onClick={() => navigate('/dashboard')}
          >
            ← Back to Dashboard
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="analytics-kpi-cards">
        <KPICard
          title="Avg Congestion"
          value={
            congestionData.length > 0
              ? (
                  congestionData.reduce((sum, d) => sum + d.congestion, 0) /
                  congestionData.length
                ).toFixed(1)
              : 'N/A'
          }
          unit="%"
          icon="📊"
        />
        <KPICard
          title="Peak Hour"
          value={peakHourData.peak_hour || 'N/A'}
          unit={peakHourData.peak_hour ? 'AM/PM' : ''}
          icon="⏰"
        />
        <KPICard
          title="Avg Speed"
          value={
            congestionData.length > 0
              ? (
                  congestionData.reduce((sum, d) => sum + d.speed, 0) /
                  congestionData.length
                ).toFixed(1)
              : 'N/A'
          }
          unit="km/h"
          icon="🏎️"
        />
        <KPICard
          title="Total Vehicles"
          value={
            congestionData.length > 0
              ? congestionData.reduce((sum, d) => sum + d.vehicles, 0)
              : 'N/A'
          }
          unit=""
          icon="🚗"
        />
      </div>

      {/* Charts Section */}
      <div className="analytics-charts-grid">
        {/* Congestion Trend Chart */}
        <div className="analytics-chart-card">
          <h3>Congestion Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <ComposedChart data={congestionData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" type="category" />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Legend />
              <Line
                yAxisId="left"
                type="monotone"
                dataKey="congestion"
                stroke="#ff6b6b"
                name="Congestion %"
                strokeWidth={2}
              />
              <Bar
                yAxisId="right"
                dataKey="vehicles"
                fill="#4ecdc4"
                name="Vehicles"
                opacity={0.6}
              />
            </ComposedChart>
          </ResponsiveContainer>
        </div>

        {/* Forecast Chart */}
        {forecastData && (
          <div className="analytics-chart-card">
            <h3>7-Day Vehicle Forecast</h3>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={forecastData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="predicted_vehicles"
                  stroke="#45b7d1"
                  strokeWidth={2}
                  name="Predicted Count"
                  dot={{ fill: '#45b7d1', r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="confidence"
                  stroke="#f1a208"
                  strokeDasharray="5 5"
                  name="Confidence"
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Peak Hours Heatmap */}
        <div className="analytics-chart-card">
          <h3>Peak Hours Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={peakHourData.hourly_distribution || []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="hour" />
              <YAxis />
              <Tooltip />
              <Bar
                dataKey="congestion"
                fill="#ff6b6b"
                name="Congestion Level"
              />
              <Bar dataKey="vehicle_count" fill="#4ecdc4" name="Vehicles" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Incident Hotspots */}
        <div className="analytics-chart-card">
          <h3>Incident Hotspots</h3>
          <ResponsiveContainer width="100%" height={300}>
            <ScatterChart margin={{ top: 20, right: 20, bottom: 20, left: 20 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="longitude" name="Longitude" type="number" />
              <YAxis dataKey="latitude" name="Latitude" type="number" />
              <Tooltip cursor={{ strokeDasharray: '3 3' }} />
              <Scatter
                name="Incident"
                data={roadStats.filter((r) => r.incidents > 0)}
                fill="#ff6b6b"
              />
            </ScatterChart>
          </ResponsiveContainer>
        </div>

        {/* Road Comparison */}
        <div className="analytics-chart-card">
          <h3>Road Statistics Comparison</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={roadStats.slice(0, 10)}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="avg_speed" fill="#4ecdc4" name="Avg Speed (km/h)" />
              <Bar
                dataKey="avg_congestion"
                fill="#ff6b6b"
                name="Avg Congestion %"
              />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Vehicles Over Time */}
        <div className="chart-card">
          <h3>Vehicle Count Trends</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={congestionData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="vehicles"
                stroke="#45b7d1"
                strokeWidth={2}
                dot={false}
                name="Vehicles"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Statistics Table */}
      <div className="analytics-stats-section">
        <h3>Road Statistics Summary</h3>
        <table className="analytics-stats-table">
          <thead>
            <tr>
              <th>Road Name</th>
              <th>Avg Speed</th>
              <th>Avg Congestion</th>
              <th>Max Vehicles</th>
              <th>Incidents</th>
              <th>Records</th>
            </tr>
          </thead>
          <tbody>
            {roadStats.map((road) => (
              <tr key={road._id}>
                <td>{road.name}</td>
                <td>{road.avg_speed?.toFixed(1) || 'N/A'} km/h</td>
                <td>{road.avg_congestion?.toFixed(1) || 'N/A'}%</td>
                <td>{road.max_vehicles || 'N/A'}</td>
                <td>{road.incidents || 0}</td>
                <td>{road.total_records || 0}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Insights Section */}
      <div className="analytics-insights-section">
        <h3>💡 Traffic Insights</h3>
        <div className="analytics-insights-grid">
          <InsightCard
            title="Peak Traffic Hours"
            description={
              peakHourData.peak_hour
                ? `Heavy traffic typically between ${peakHourData.peak_hour}`
                : 'Analyzing traffic patterns...'
            }
            icon="⏰"
          />
          <InsightCard
            title="Average Congestion"
            description={
              congestionData.length > 0
                ? `Current average congestion is ${(congestionData[congestionData.length - 1]?.congestion || 0).toFixed(1)}%`
                : 'No data available'
            }
            icon="📊"
          />
          <InsightCard
            title="High Risk Areas"
            description={
              roadStats.filter((r) => r.incidents > 0).length +
              ' roads with incident history'
            }
            icon="⚠️"
          />
          <InsightCard
            title="Overall Network Health"
            description={
              congestionData.length > 0
                ? `Network status: ${getNetworkStatus(congestionData)}`
                : 'Analyzing network...'
            }
            icon="🏥"
          />
        </div>
      </div>
    </div>
  );
}

/**
 * KPI Card Component
 */
function KPICard({ title, value, unit, icon }) {
  return (
    <div className="analytics-kpi-card">
      <div className="analytics-kpi-icon">{icon}</div>
      <div className="analytics-kpi-content">
        <h4>{title}</h4>
        <div className="analytics-kpi-value">
          <span className="analytics-kpi-value-main">{value}</span>
          <span className="analytics-kpi-value-unit">{unit}</span>
        </div>
      </div>
    </div>
  );
}

/**
 * Insight Card Component
 */
function InsightCard({ title, description, icon }) {
  return (
    <div className="analytics-insight-card">
      <div className="analytics-insight-icon">{icon}</div>
      <h4>{title}</h4>
      <p>{description}</p>
    </div>
  );
}

/**
 * Helper function to determine network status
 */
function getNetworkStatus(congestionData) {
  if (congestionData.length === 0) return 'Unknown';

  const avgCongestion =
    congestionData.reduce((sum, d) => sum + d.congestion, 0) /
    congestionData.length;

  if (avgCongestion < 30) return 'Healthy ✅';
  if (avgCongestion < 60) return 'Moderate ⚠️';
  return 'Congested 🔴';
}
