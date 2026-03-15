/* eslint-disable no-unused-vars */
import { useEffect, useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import './Dashboard.css';
import TrafficMap from './TrafficMap';
import AlertBanner from './components/AlertBanner';
import ExportReports from './components/ExportReports';
import RouteControls from './components/RouteControls';
import { useTrafficWebSocket } from './useTrafficWebSocket';
import { getApiUrl } from './api';

export default function Dashboard() {
  const navigate = useNavigate();
  const [role, setRole] = useState(null);
  const [loading, setLoading] = useState(true);
  const [alerts, setAlerts] = useState([]);
  const [kpis, setKpis] = useState({
    total_vehicles: 0,
    roads_monitored: 0,
    incidents: 0,
    avg_speed: 0,
  });
  const [kpiLoading, setKpiLoading] = useState(false);
  const [wsRefresh, setWsRefresh] = useState(0);

  const notifyAlert = (alert) => {
    const mappedType = {
      accident: 'critical',
      police_check: 'warning',
      High: 'critical',
      Medium: 'warning',
      Low: 'success',
    };

    const safeAlert = {
      type: mappedType[alert.type] || alert.type || 'info',
      title: alert.title || 'Traffic alert',
      message: alert.message || '',
      road: alert.road || undefined,
      link: alert.link || '/traffic',
    };

    setAlerts((prev) => [safeAlert, ...prev].slice(0, 5));
  };

  useTrafficWebSocket(() => setWsRefresh((n) => n + 1));

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      navigate('/', { replace: true });
      return;
    }

    async function loadMe() {
      try {
        const res = await fetch(getApiUrl('/users/me'), {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) throw new Error('Unauthorized');
        const me = await res.json();
        setRole(me.role);
      } catch (err) {
        localStorage.removeItem('token');
        localStorage.removeItem('role');
        navigate('/', { replace: true });
      } finally {
        setLoading(false);
      }
    }

    loadMe();
  }, [navigate]);
  // useEffect(() => {
  //   setAlerts([
  //     {
  //       type: 'critical',
  //       title: 'High congestion on Mombasa Road',
  //       message: 'High congestion on Mombasa Road',
  //     },
  //     {
  //       type: 'warning',
  //       title: 'Moderate congestion',
  //       message: 'Moderate congestion',
  //     },
  //     {
  //       type: 'info',
  //       title: 'New road incident reported',
  //       message: 'New road incident reported',
  //     },
  //     { type: 'success', title: 'Road cleared', message: 'Road cleared' },
  //   ]);
  // }, []);
  // Fetch KPI data
  useEffect(() => {
    if (!loading && role) {
      const token = localStorage.getItem('token');
      setKpiLoading(true);

      fetch(getApiUrl('/traffic/kpi/summary'), {
        headers: { Authorization: `Bearer ${token}` },
      })
        .then((res) => res.json())
        .then((data) => {
          setKpis({
            total_vehicles: (data.total_vehicles ?? 0).toLocaleString(),
            roads_monitored: data.roads_monitored ?? 0,
            incidents: data.incidents ?? 0,
            avg_speed: data.avg_speed ?? 0,
          });
        })
        .catch((err) => console.error('Failed to load KPIs:', err))
        .finally(() => setKpiLoading(false));
    }
  }, [loading, role, wsRefresh]);

  if (loading) return <div className="loading-screen">Loading</div>;

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    navigate('/');
  };

  return (
    <div className="dashboard-container">
      {/* Header */}
      <header className="dashboard-header">
        <div className="header-left">
          <img src="/logo.png" alt="Traffic Analyzer" className="logo-image" />
          <h1 className="logo-text">Traffic Analyzer</h1>
          <nav className="breadcrumb">{/* <span>Dashboard</span> */}</nav>
        </div>
        <div className="header-right">
          <button className="btn-secondary">Profile</button>
          <button className="btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </header>

      <div className="dashboard-layout">
        {/* Sidebar */}
        <aside className="sidebar">
          <nav className="sidebar-nav">
            <Link to="/dashboard" className="nav-item active">
              📊 Dashboard
            </Link>
            <Link to="/analytics" className="nav-item">
              📈 Analytics
            </Link>
            <Link to="/roads" className="nav-item">
              🛣️ Roads
            </Link>
            <Link to="/traffic" className="nav-item">
              🚗 Traffic
            </Link>
            {role === 'admin' && (
              <Link to="/admin" className="nav-item">
                👥 Users
              </Link>
            )}
          </nav>
        </aside>

        {/* Main Content */}
        <main className="dashboard-main">
          <section className="welcome-card">
            <h2>Welcome back! 👋</h2>
            <p>
              Role: <strong>{role}</strong>
            </p>
            <p className="subtitle">
              Nairobi Traffic & Public Transport Analyzer · Live updates enabled
            </p>
          </section>

          {/* KPI Cards */}
          <div className="kpi-grid">
            <div className="kpi-card">
              <div className="kpi-icon">🚗</div>
              <div className="kpi-content">
                <h3>Total Vehicles</h3>
                <p className="kpi-value">
                  {kpiLoading ? '...' : kpis.total_vehicles}
                </p>
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon">🚦</div>
              <div className="kpi-content">
                <h3>Roads Monitored</h3>
                <p className="kpi-value">
                  {kpiLoading ? '...' : kpis.roads_monitored}
                </p>
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon">⚠️</div>
              <div className="kpi-content">
                <h3>Incidents</h3>
                <p className="kpi-value">
                  {kpiLoading ? '...' : kpis.incidents}
                </p>
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-icon">📈</div>
              <div className="kpi-content">
                <h3>Avg Speed</h3>
                <p className="kpi-value">
                  {kpiLoading ? '...' : `${kpis.avg_speed} km/h`}
                </p>
              </div>
            </div>
          </div>

          {/* Map */}
          <section className="chart-card">
            <h3>📍 Nairobi Roads Map</h3>
            <TrafficMap
              token={localStorage.getItem('token')}
              onAlert={notifyAlert}
            />
          </section>

          {/* Place route controls between the Map section and Export & Reports */}
          <div style={{ margin: '16px 0' }}>
            <RouteControls />
          </div>

          {/* Export & Reports */}
          <section className="chart-card">
            <ExportReports />
          </section>
        </main>
      </div>

      {/* Alerts Banner */}
      <AlertBanner alerts={alerts} />
    </div>
  );
}
