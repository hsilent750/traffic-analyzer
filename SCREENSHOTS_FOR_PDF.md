# 📸 Traffic Analyzer - Screenshots & Code Reference PDF Guide

**Note:** This document provides instructions for creating a visual PDF documentation showing both code implementations and UI screenshots. Follow the layout below to create your own comprehensive PDF.

---

## How to Create the PDF

### Option 1: Convert Markdown to PDF
```bash
# Using Pandoc
pandoc SCREENSHOTS_GUIDE.md -o Traffic_Analyzer_Screenshots.pdf

# Using online converter
# https://pandoc.org/try/
```

### Option 2: Print to PDF from Chrome
1. Open this markdown in VS Code with Preview
2. Press Ctrl+P → Print
3. Select "Save as PDF"

### Option 3: Use VS Code Extension
- Install "Markdown PDF" extension
- Right-click file → "Markdown PDF: Export (PDF)"

---

## 📋 Screenshot & Code Reference Structure

For each screen, you should include:

```
┌─────────────────────────────────────────┐
│  Screen Title                           │
├─────────────────────────────────────────┤
│  FILE LOCATION & CODE SNIPPET           │
│  [Show relevant 10-20 lines of code]    │
├─────────────────────────────────────────┤
│  UI SCREENSHOT LOCATION                 │
│  [Instructions for where to capture]    │
├─────────────────────────────────────────┤
│  EXPECTED OUTPUT                        │
│  [Description of what should appear]    │
└─────────────────────────────────────────┘
```

---

# 🖥️ AUTHENTICATION SCREENS

## Screen 1: User Registration

### 📄 Code Reference

**File Location:** `frontend/src/Register.jsx`

**Relevant Code Section (lines 1-50):**
```javascript
// Show the imports and form structure
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

export default function Register() {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: ''
  });
  const [passwordStrength, setPasswordStrength] = useState(0);
  const [errors, setErrors] = useState({});

  const validatePassword = (pwd) => {
    let strength = 0;
    if (pwd.length >= 8) strength += 25;
    if (/[A-Z]/.test(pwd)) strength += 25;
    if (/[a-z]/.test(pwd)) strength += 25;
    if (/\d/.test(pwd)) strength += 15;
    if (/[\W_]/.test(pwd)) strength += 10;
    setPasswordStrength(strength);
  };

  return (
    <div className="register-container">
      <h1>Create Account</h1>
      <form onSubmit={handleSubmit}>
        <input
          type="email"
          placeholder="Email"
          value={formData.email}
          onChange={(e) => setFormData({...formData, email: e.target.value})}
        />
        <input
          type="password"
          placeholder="Password (min 8 chars)"
          value={formData.password}
          onChange={(e) => {
            setFormData({...formData, password: e.target.value});
            validatePassword(e.target.value);
          }}
        />
        <div className="strength-meter">
          <div className="strength-bar" style={{width: `${passwordStrength}%`}}></div>
        </div>
        <button type="submit">Register</button>
      </form>
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/register`
2. View the registration form
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - Email input field
   - Password input with strength meter
   - Confirm password field
   - Register button
   - Form layout and styling

### 📝 Expected Output Description
The registration page displays:
- Clean form with professional styling
- Email field with placeholder
- Password field with real-time strength meter
- Color-coded strength indicator (Red 0-25%, Orange 25-50%, Yellow 50-75%, Green 75-100%)
- Confirm password field
- Register button
- "Back to Login" link
- Form validation messages below fields

---

## Screen 2: User Login

### 📄 Code Reference

**File Location:** `frontend/src/App.jsx` (Auth wrapper component, lines 50-100)

**Relevant Code Section:**
```javascript
// Auth wrapper that shows login form
const ProtectedRoute = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loginForm, setLoginForm] = useState({ email: '', password: '' });

  const handleLogin = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('/api/users/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(loginForm)
      });
      
      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('token', data.access_token);
        setIsAuthenticated(true);
      }
    } catch (error) {
      console.error('Login failed:', error);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="login-page">
        <div className="login-container">
          <h1>Traffic Analyzer</h1>
          <form onSubmit={handleLogin}>
            <input
              type="email"
              placeholder="Email"
              value={loginForm.email}
              onChange={(e) => setLoginForm({...loginForm, email: e.target.value})}
              required
            />
            <input
              type="password"
              placeholder="Password"
              value={loginForm.password}
              onChange={(e) => setLoginForm({...loginForm, password: e.target.value})}
              required
            />
            <button type="submit">Login</button>
            <a href="/register">Create new account</a>
          </form>
        </div>
      </div>
    );
  }

  return children;
};
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173`
2. Before logging in, you'll see the login page
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - Traffic Analyzer logo/title
   - Email input field
   - Password input field
   - Login button
   - "Create new account" link

### 📝 Expected Output Description
The login page shows:
- Centered login form
- Traffic Analyzer branding/title
- Email and password input fields
- Login button (styled blue)
- "Create new account" link below
- Clean, professional layout
- Light gray background

---

# 📊 DASHBOARD SCREENS

## Screen 3: Main Dashboard - KPI Cards

### 📄 Code Reference

**File Location:** `frontend/src/Dashboard.jsx` (lines 1-100)

**Relevant Code Section:**
```javascript
import React, { useState, useEffect } from 'react';
import { useTrafficWebSocket } from '../useTrafficWebSocket';

export default function Dashboard() {
  const [kpis, setKpis] = useState({
    totalVehicles: 0,
    averageSpeed: 0,
    roadsMonitored: 0,
    incidents: 0
  });

  const liveData = useTrafficWebSocket();

  useEffect(() => {
    if (liveData) {
      setKpis({
        totalVehicles: liveData.total_vehicles,
        averageSpeed: liveData.avg_speed,
        roadsMonitored: liveData.roads_count,
        incidents: liveData.incidents_count
      });
    }
  }, [liveData]);

  return (
    <div className="dashboard">
      <header className="navbar">
        <h1>🚦 Traffic Analyzer</h1>
        <nav>
          <a href="/dashboard">Dashboard</a>
          <a href="/analytics">Analytics</a>
          <a href="/map">Map</a>
          <a href="/traffic">Traffic</a>
          <a href="/admin">Admin</a>
        </nav>
        <div className="user-profile">Welcome, Admin</div>
      </header>

      <div className="kpi-grid">
        <div className="kpi-card total-vehicles">
          <h3>Total Vehicles</h3>
          <p className="value">{kpis.totalVehicles.toLocaleString()}</p>
          <p className="unit">vehicles monitored</p>
          <span className="trend up">↑ +2.3%</span>
        </div>

        <div className="kpi-card average-speed">
          <h3>Average Speed</h3>
          <p className="value">{kpis.averageSpeed.toFixed(2)}</p>
          <p className="unit">km/h</p>
          <span className="trend down">↓ -1.5%</span>
        </div>

        <div className="kpi-card roads-monitored">
          <h3>Roads Monitored</h3>
          <p className="value">{kpis.roadsMonitored}</p>
          <p className="unit">major arterials</p>
          <span className="trend neutral">→</span>
        </div>

        <div className="kpi-card incidents">
          <h3>Incidents</h3>
          <p className="value">{kpis.incidents}</p>
          <p className="unit">reported incidents</p>
          <span className="trend up">↑ +5</span>
        </div>
      </div>
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Start backend: `uvicorn app.main:app --reload`
2. Start frontend: `npm run dev`
3. Login with: email: `demo@traffic-analyzer.com` password: `Demo@123`
4. Navigate to: `http://localhost:5173/dashboard`
5. Wait 5 seconds for WebSocket data to load
6. Screenshot Resolution: **1920x1080**
7. **What to show in screenshot:**
   - Navigation bar at top
   - 4 KPI cards in 2x2 grid on desktop
   - Total Vehicles: 23,085
   - Average Speed: 48.53 km/h
   - Roads Monitored: 6
   - Incidents: 42
   - Trending indicators on each card

### 📝 Expected Output Description
The dashboard displays:
- Professional header with navigation menu
- 4 KPI cards with real-time data
- Each card shows: title, large value, unit, and trend indicator
- Color scheme: tiles with subtle borders
- Real-time updates via WebSocket (updates every 5 seconds)
- Responsive layout: 4 columns on 1920px, 2 columns on 1024px, 1 column on 480px

---

## Screen 4: Analytics Dashboard - 4 Charts

### 📄 Code Reference

**File Location:** `frontend/src/pages/AnalyticsPage.jsx` (lines 1-150)

**Relevant Code Section:**
```javascript
import React, { useState, useEffect } from 'react';
import { LineChart, Line, BarChart, Bar, AreaChart, Area, PieChart, Pie, Cell } from 'recharts';

export default function AnalyticsPage() {
  const [dateRange, setDateRange] = useState({
    from: new Date(Date.now() - 86400000),
    to: new Date()
  });
  const [chartData, setChartData] = useState([]);

  useEffect(() => {
    fetchAnalytics();
  }, [dateRange]);

  const fetchAnalytics = async () => {
    try {
      const response = await fetch(
        `/api/traffic/analytics?from=${dateRange.from}&to=${dateRange.to}`,
        { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
      );
      const data = await response.json();
      setChartData(data);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    }
  };

  return (
    <div className="analytics-page">
      <h1>Traffic Analytics</h1>
      
      <div className="filter-section">
        <input
          type="date"
          value={dateRange.from.toISOString().split('T')[0]}
          onChange={(e) => setDateRange({...dateRange, from: new Date(e.target.value)})}
        />
        <span>to</span>
        <input
          type="date"
          value={dateRange.to.toISOString().split('T')[0]}
          onChange={(e) => setDateRange({...dateRange, to: new Date(e.target.value)})}
        />
        <button onClick={fetchAnalytics}>Apply</button>
      </div>

      <div className="charts-grid">
        <div className="chart-container">
          <h3>Vehicle Count Trend</h3>
          <LineChart width={450} height={300} data={chartData}>
            <Line type="monotone" dataKey="vehicle_count" stroke="#8884d8" />
          </LineChart>
        </div>

        <div className="chart-container">
          <h3>Average Speed by Hour</h3>
          <BarChart width={450} height={300} data={chartData}>
            <Bar dataKey="avg_speed" fill="#82ca9d" />
          </BarChart>
        </div>

        <div className="chart-container">
          <h3>Congestion Timeline</h3>
          <AreaChart width={450} height={300} data={chartData}>
            <Area type="monotone" dataKey="congestion_level" fill="#ffc658" />
          </AreaChart>
        </div>

        <div className="chart-container">
          <h3>Congestion Distribution</h3>
          <PieChart width={450} height={300}>
            <Pie data={chartData} dataKey="congestion_percentage">
              <Cell fill="#FF0000" />
              <Cell fill="#FFA500" />
              <Cell fill="#00FF00" />
            </Pie>
          </PieChart>
        </div>
      </div>
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/analytics`
2. Wait for charts to load (3-5 seconds)
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - "Traffic Analytics" title
   - Date range pickers (from/to dates)
   - Apply button
   - 4 charts in 2x2 grid:
     * Line chart (Vehicle Count)
     * Bar chart (Average Speed)
     * Area chart (Congestion Timeline)
     * Pie chart (Distribution)

### 📝 Expected Output Description
The analytics page shows:
- Date input fields with "Apply" button
- 4 different chart types with real data
- Line chart showing vehicle trends over time
- Bar chart showing average speed by hour
- Area chart showing congestion timeline
- Pie chart showing congestion distribution (Low/Medium/High)
- All charts responsive and interactive
- Hover tooltips on data points
- Legend for pie chart

---

## Screen 5: Road Map View

### 📄 Code Reference

**File Location:** `frontend/src/TrafficMap.jsx` (lines 1-120)

**Relevant Code Section:**
```javascript
import React, { useEffect, useState } from 'react';
import L from 'leaflet';

export default function TrafficMap() {
  const [map, setMap] = useState(null);
  const [roads, setRoads] = useState([]);
  const [selectedRoad, setSelectedRoad] = useState(null);

  useEffect(() => {
    const mapInstance = L.map('map').setView([-1.2921, 36.8219], 11);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(mapInstance);
    setMap(mapInstance);

    // Fetch roads
    fetch('/api/traffic/roads', {
      headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
    })
      .then(r => r.json())
      .then(data => {
        setRoads(data);
        // Add markers
        data.forEach(road => {
          const color = road.congestion_level === 'high' ? 'red' : 
                       road.congestion_level === 'medium' ? 'orange' : 'green';
          
          L.circleMarker([road.latitude, road.longitude], {
            radius: 12,
            fillColor: color,
            color: '#333',
            weight: 2,
            opacity: 0.8,
            fillOpacity: 0.8
          })
            .bindPopup(`<strong>${road.name}</strong><br/>Congestion: ${road.congestion_level}`)
            .on('click', () => setSelectedRoad(road))
            .addTo(mapInstance);
        });
      });
  }, []);

  return (
    <div className="map-container">
      <div id="map"></div>
      
      <div className="legend">
        <h4>Congestion Levels</h4>
        <p><span className="dot red"></span> High</p>
        <p><span className="dot orange"></span> Medium</p>
        <p><span className="dot green"></span> Low</p>
      </div>

      {selectedRoad && (
        <div className="road-details-panel">
          <button className="close-btn" onClick={() => setSelectedRoad(null)}>✕</button>
          <h3>{selectedRoad.name}</h3>
          <p><strong>Vehicles:</strong> {selectedRoad.vehicle_count}</p>
          <p><strong>Speed:</strong> {selectedRoad.avg_speed} km/h</p>
          <p><strong>Congestion:</strong> {selectedRoad.congestion_level}</p>
          <p><strong>Updated:</strong> {new Date(selectedRoad.last_updated).toLocaleTimeString()}</p>
        </div>
      )}
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/map`
2. Wait for map to load with markers
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - Leaflet map of Nairobi area
   - 6 colored road markers (red/orange/green)
   - Legend showing congestion levels
   - Roads visible: Jomo Kenyatta Ave, Uhuru Highway, Mombasa Road, etc.

### 📝 Expected Output Description
The map displays:
- Interactive Leaflet map centered on Nairobi (-1.2921, 36.8219)
- Zoom level 11 showing major roads
- 6 colored circle markers for each road:
  * Red = High congestion
  * Orange = Medium congestion
  * Green = Low congestion
- Legend in corner explaining colors
- Click marker to view road details panel
- Details panel shows road name, vehicle count, speed, congestion level, last updated time

---

## Screen 6: Road Details Panel (Slide-out)

### 📄 Code Reference

**File Location:** `frontend/src/TrafficMap.jsx` (lines 50-120, the road details panel)

**Relevant Code Section:**
```javascript
{selectedRoad && (
  <div className="road-details-panel">
    <div className="panel-overlay" onClick={() => setSelectedRoad(null)}></div>
    
    <div className="panel-content">
      <div className="panel-header">
        <h2>{selectedRoad.name}</h2>
        <button className="close-btn" onClick={() => setSelectedRoad(null)}>✕</button>
      </div>

      <div className="panel-body">
        <div className="stat-row">
          <span className="label">Current Vehicles:</span>
          <span className="value">{selectedRoad.vehicle_count}</span>
        </div>

        <div className="stat-row">
          <span className="label">Average Speed:</span>
          <span className="value">{selectedRoad.avg_speed.toFixed(2)} km/h</span>
        </div>

        <div className="stat-row">
          <span className="label">Congestion Level:</span>
          <span className={`badge ${selectedRoad.congestion_level}`}>
            {selectedRoad.congestion_level.toUpperCase()}
          </span>
        </div>

        <div className="stat-row">
          <span className="label">Last Updated:</span>
          <span className="value">{new Date(selectedRoad.last_updated).toLocaleTimeString()}</span>
        </div>

        <div className="stat-row">
          <span className="label">Road Type:</span>
          <span className="value">{selectedRoad.road_type}</span>
        </div>
      </div>
    </div>
  </div>
)}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/map`
2. Click on any road marker to open details panel
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - Full map in background (dimmed)
   - Slide-out panel on right side
   - Road name as title
   - Statistics: vehicles, speed, congestion, updated time
   - Close button (X) in top right of panel

### 📝 Expected Output Description
The details panel displays:
- Slides in from right side of screen
- Background map becomes dimmed/disabled
- Panel header with road name and close button
- Statistics rows with labels and values:
  * Current Vehicles: [number]
  * Average Speed: [number] km/h
  * Congestion Level: [HIGH/MEDIUM/LOW] (color-coded badge)
  * Last Updated: [HH:MM:SS]
  * Road Type: [arterial/secondary/access]
- Smooth animation when opening/closing
- Click background or X button to close

---

# 📈 TRAFFIC & ALERTS SCREENS

## Screen 7: Traffic Table

### 📄 Code Reference

**File Location:** `frontend/src/TrafficView.jsx` (lines 1-140)

**Relevant Code Section:**
```javascript
import React, { useState, useEffect } from 'react';

export default function TrafficView() {
  const [records, setRecords] = useState([]);
  const [currentPage, setCurrentPage] = useState(1);
  const [sortColumn, setSortColumn] = useState('timestamp');
  const [sortOrder, setSortOrder] = useState('desc');
  const [searchFilter, setSearchFilter] = useState('');

  const recordsPerPage = 10;

  useEffect(() => {
    fetchTrafficRecords();
  }, [sortColumn, sortOrder]);

  const fetchTrafficRecords = async () => {
    try {
      const response = await fetch(
        `/api/traffic/records?sort=${sortColumn}&order=${sortOrder}`,
        { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
      );
      const data = await response.json();
      setRecords(data);
    } catch (error) {
      console.error('Failed to fetch records:', error);
    }
  };

  const filteredRecords = records.filter(r =>
    r.road_name.toLowerCase().includes(searchFilter.toLowerCase())
  );

  const startIndex = (currentPage - 1) * recordsPerPage;
  const paginatedRecords = filteredRecords.slice(startIndex, startIndex + recordsPerPage);

  return (
    <div className="traffic-view">
      <h1>Traffic Records</h1>

      <div className="toolbar">
        <input
          type="text"
          placeholder="Search by road..."
          value={searchFilter}
          onChange={(e) => setSearchFilter(e.target.value)}
          className="search-box"
        />
      </div>

      <table className="traffic-table">
        <thead>
          <tr>
            <th onClick={() => { setSortColumn('road_name'); setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc'); }}>
              Road {sortColumn === 'road_name' && (sortOrder === 'asc' ? '▲' : '▼')}
            </th>
            <th onClick={() => { setSortColumn('vehicle_count'); setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc'); }}>
              Vehicles {sortColumn === 'vehicle_count' && (sortOrder === 'asc' ? '▲' : '▼')}
            </th>
            <th onClick={() => { setSortColumn('avg_speed'); setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc'); }}>
              Speed {sortColumn === 'avg_speed' && (sortOrder === 'asc' ? '▲' : '▼')}
            </th>
            <th>Congestion</th>
            <th>Timestamp</th>
          </tr>
        </thead>
        <tbody>
          {paginatedRecords.map((record, index) => (
            <tr key={index} className={`congestion-${record.congestion_level}`}>
              <td>{record.road_name}</td>
              <td>{record.vehicle_count}</td>
              <td>{record.avg_speed.toFixed(2)} km/h</td>
              <td><span className={`badge ${record.congestion_level}`}>{record.congestion_level.toUpperCase()}</span></td>
              <td>{new Date(record.timestamp).toLocaleString()}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className="pagination">
        <button onClick={() => setCurrentPage(Math.max(1, currentPage - 1))}>← Previous</button>
        <span>Page {currentPage} of {Math.ceil(filteredRecords.length / recordsPerPage)}</span>
        <button onClick={() => setCurrentPage(currentPage + 1)}>Next →</button>
      </div>
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/traffic`
2. Wait for table to load
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - "Traffic Records" title
   - Search box
   - Table with 5 columns: Road, Vehicles, Speed, Congestion, Timestamp
   - 10 rows of data
   - Pagination controls at bottom
   - Color-coded rows based on congestion

### 📝 Expected Output Description
The traffic table shows:
- Search filter box to find roads
- Sortable table with column headers (click to sort)
- Columns: Road, Vehicles, Speed (km/h), Congestion Level, Timestamp
- 10 rows per page with data from MongoDB
- Rows color-coded: red for high, orange for medium, green for low congestion
- Pagination controls: Previous/Next buttons and current page indicator
- Sort indicators (▲/▼) on active sort column
- Responsive: scrolls horizontally on smaller screens

---

## Screen 8: Alert Notification Toast

### 📄 Code Reference

**File Location:** `frontend/src/components/AlertBanner.jsx` (lines 1-85)

**Relevant Code Section:**
```javascript
import React, { useEffect } from 'react';
import './AlertBanner.css';

export default function AlertBanner({ message, severity, onClose }) {
  useEffect(() => {
    const timer = setTimeout(onClose, 6000);
    return () => clearTimeout(timer);
  }, [onClose]);

  const icons = {
    critical: '🚨',
    warning: '⚠️',
    info: 'ℹ️',
    success: '✅'
  };

  const colors = {
    critical: '#dc3545',
    warning: '#ff9800',
    info: '#2196f3',
    success: '#4caf50'
  };

  return (
    <div
      className={`alert-banner alert-${severity}`}
      style={{ backgroundColor: colors[severity] }}
    >
      <span className="alert-icon">{icons[severity]}</span>
      <span className="alert-message">{message}</span>
      <button className="alert-close" onClick={onClose}>✕</button>
      <div className="dismiss-timer">
        <div className="timer-bar" style={{ animation: 'shrink 6s linear' }}></div>
      </div>
    </div>
  );
}
```

**CSS Styling (AlertBanner.css):**
```css
.alert-banner {
  position: fixed;
  top: 20px;
  right: 20px;
  min-width: 300px;
  max-width: 400px;
  padding: 15px 20px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  color: white;
  font-weight: 500;
  z-index: 1000;
  animation: slideIn 0.3s ease-out;
}

.alert-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.alert-message {
  flex-grow: 1;
  font-size: 14px;
}

.alert-close {
  background: none;
  border: none;
  color: white;
  cursor: pointer;
  font-size: 18px;
  padding: 0;
  flex-shrink: 0;
}

.timer-bar {
  position: absolute;
  bottom: 0;
  left: 0;
  height: 3px;
  background: rgba(255, 255, 255, 0.5);
  width: 100%;
}

@keyframes slideIn {
  from {
    transform: translateX(400px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

@keyframes shrink {
  to { width: 0; }
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/dashboard`
2. Wait for an alert to auto-trigger OR trigger one manually
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - Toast notification in top-right corner
   - Icon matching severity (🚨 critical, ⚠️ warning, ℹ️ info, ✅ success)
   - Alert message text
   - Close button (X)
   - Shrinking timer bar at bottom
   - One of these messages visible:
     * Critical: "High congestion on Mombasa Road"
     * Warning: "Moderate congestion detected"
     * Info: "New incident reported"
     * Success: "Road conditions improving"

### 📝 Expected Output Description
The alert toast shows:
- Fixed position in top-right corner of screen
- Colored background (red=critical, orange=warning, blue=info, green=success)
- Icon, message, and close button in one row
- Auto-dismisses after 6 seconds
- Shrinking bottom bar shows remaining time
- Smooth slide-in animation when appearing
- Smooth fade-out when closing
- White text on colored background
- Multiple alerts stack vertically

---

# 👨‍💼 ADMIN & SETTINGS SCREENS

## Screen 9: Admin User Management

### 📄 Code Reference

**File Location:** `frontend/src/AdminUsers.jsx` (lines 1-180)

**Relevant Code Section:**
```javascript
import React, { useState, useEffect } from 'react';

export default function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newUser, setNewUser] = useState({ email: '', role: 'user', password: '' });
  const [searchFilter, setSearchFilter] = useState('');

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const response = await fetch('/api/users/', {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      const data = await response.json();
      setUsers(data);
    } catch (error) {
      console.error('Failed to fetch users:', error);
    }
  };

  const handleAddUser = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('/api/users/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify(newUser)
      });
      if (response.ok) {
        setNewUser({ email: '', role: 'user', password: '' });
        setShowAddForm(false);
        fetchUsers();
      }
    } catch (error) {
      console.error('Failed to add user:', error);
    }
  };

  const handleDeleteUser = async (userId) => {
    if (window.confirm(`Delete user ${userId}?`)) {
      try {
        await fetch(`/api/users/${userId}`, {
          method: 'DELETE',
          headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        fetchUsers();
      } catch (error) {
        console.error('Failed to delete user:', error);
      }
    }
  };

  const filteredUsers = users.filter(u =>
    u.email.toLowerCase().includes(searchFilter.toLowerCase())
  );

  return (
    <div className="admin-users">
      <h1>User Management</h1>

      <div className="toolbar">
        <input
          type="text"
          placeholder="Search users..."
          value={searchFilter}
          onChange={(e) => setSearchFilter(e.target.value)}
        />
        <button className="btn-primary" onClick={() => setShowAddForm(!showAddForm)}>
          + Add User
        </button>
      </div>

      {showAddForm && (
        <form className="add-user-form" onSubmit={handleAddUser}>
          <input
            type="email"
            placeholder="Email"
            value={newUser.email}
            onChange={(e) => setNewUser({...newUser, email: e.target.value})}
            required
          />
          <select
            value={newUser.role}
            onChange={(e) => setNewUser({...newUser, role: e.target.value})}
          >
            <option value="user">User</option>
            <option value="analyst">Analyst</option>
            <option value="admin">Admin</option>
          </select>
          <input
            type="password"
            placeholder="Password"
            value={newUser.password}
            onChange={(e) => setNewUser({...newUser, password: e.target.value})}
            required
          />
          <button type="submit">Add User</button>
          <button type="button" onClick={() => setShowAddForm(false)}>Cancel</button>
        </form>
      )}

      <table className="users-table">
        <thead>
          <tr>
            <th>Email</th>
            <th>Role</th>
            <th>Created</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {filteredUsers.map((user) => (
            <tr key={user._id}>
              <td>{user.email}</td>
              <td><span className={`badge role-${user.role}`}>{user.role.toUpperCase()}</span></td>
              <td>{new Date(user.created_at).toLocaleDateString()}</td>
              <td><span className="badge active">Active</span></td>
              <td>
                <button className="btn-edit">Edit</button>
                <button className="btn-delete" onClick={() => handleDeleteUser(user._id)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Login as admin: `admin@traffic-analyzer.com`
2. Navigate to: `http://localhost:5173/admin`
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - "User Management" title
   - Search box
   - "+ Add User" button
   - Table with columns: Email, Role, Created, Status, Actions
   - 5-10 sample users in rows
   - Edit/Delete buttons in actions column

### 📝 Expected Output Description
The admin users page shows:
- User search/filter box
- "+ Add User" button
- Table listing all users with:
  * Email addresses
  * Role badges (User/Analyst/Admin) with color coding
  * Creation date
  * Active status
  * Edit and Delete action buttons
- Form to add new user (shows when "+ Add User" clicked):
  * Email input field
  * Role dropdown (User/Analyst/Admin)
  * Password field
  * Add User and Cancel buttons
- Delete confirmation dialog when clicking delete
- Real-time update after add/delete

---

## Screen 10: Export Reports

### 📄 Code Reference

**File Location:** `frontend/src/components/ExportReports.jsx` (lines 1-150)

**Relevant Code Section:**
```javascript
import React, { useState } from 'react';

export default function ExportReports() {
  const [exportForm, setExportForm] = useState({
    fromDate: new Date(Date.now() - 86400000).toISOString().split('T')[0],
    toDate: new Date().toISOString().split('T')[0],
    format: 'csv'
  });
  const [stats, setStats] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handlePreview = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(
        `/api/traffic/export/preview?from=${exportForm.fromDate}&to=${exportForm.toDate}`,
        { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
      );
      const data = await response.json();
      setStats({
        totalRecords: data.count,
        minSpeed: data.min_speed,
        maxSpeed: data.max_speed,
        avgSpeed: data.avg_speed,
        highCongestion: data.high_congestion_pct,
        mediumCongestion: data.medium_congestion_pct,
        lowCongestion: data.low_congestion_pct
      });
    } catch (error) {
      console.error('Failed to preview:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleExport = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(
        `/api/traffic/export?from=${exportForm.fromDate}&to=${exportForm.toDate}&format=${exportForm.format}`,
        { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
      );
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `traffic_export_${new Date().getTime()}.${exportForm.format}`;
      link.click();
    } catch (error) {
      console.error('Failed to export:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="export-reports">
      <h2>Export Traffic Data</h2>

      <div className="export-form">
        <div className="form-group">
          <label>From Date:</label>
          <input
            type="date"
            value={exportForm.fromDate}
            onChange={(e) => setExportForm({...exportForm, fromDate: e.target.value})}
          />
        </div>

        <div className="form-group">
          <label>To Date:</label>
          <input
            type="date"
            value={exportForm.toDate}
            onChange={(e) => setExportForm({...exportForm, toDate: e.target.value})}
          />
        </div>

        <div className="form-group">
          <label>Format:</label>
          <select
            value={exportForm.format}
            onChange={(e) => setExportForm({...exportForm, format: e.target.value})}
          >
            <option value="csv">CSV (Excel)</option>
            <option value="pdf">PDF (Print)</option>
          </select>
        </div>

        <button className="btn-preview" onClick={handlePreview} disabled={isLoading}>
          {isLoading ? 'Loading...' : 'Preview'}
        </button>
        <button className="btn-export" onClick={handleExport} disabled={isLoading}>
          {isLoading ? 'Exporting...' : 'Export'}
        </button>
      </div>

      {stats && (
        <div className="export-stats">
          <h3>Summary Statistics</h3>
          <div className="stats-grid">
            <div className="stat-box">
              <span className="stat-label">Total Records</span>
              <span className="stat-value">{stats.totalRecords}</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Avg Speed</span>
              <span className="stat-value">{stats.avgSpeed.toFixed(2)} km/h</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Min/Max Speed</span>
              <span className="stat-value">{stats.minSpeed}/{stats.maxSpeed} km/h</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">High Congestion</span>
              <span className="stat-value">{stats.highCongestion.toFixed(1)}%</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Medium Congestion</span>
              <span className="stat-value">{stats.mediumCongestion.toFixed(1)}%</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Low Congestion</span>
              <span className="stat-value">{stats.lowCongestion.toFixed(1)}%</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Navigate to: `http://localhost:5173/dashboard`
2. Click "Export" button in dashboard
3. Screenshot Resolution: **1920x1080**
4. **What to show in screenshot:**
   - "Export Traffic Data" title
   - From Date picker
   - To Date picker
   - Format dropdown (CSV/PDF)
   - Preview button
   - Export button
   - Summary Statistics section showing:
     * Total Records: [number]
     * Avg Speed: [number] km/h
     * Min/Max Speed
     * Congestion percentages (High/Medium/Low)

### 📝 Expected Output Description
The export reports component shows:
- Form with date range inputs
- Format dropdown (CSV or PDF)
- "Preview" button to load statistics
- "Export" button to download file
- Loading indicators during operations
- After preview:
  * Summary statistics panel appears
  * Shows total records in date range
  * Average, min, max speed
  * Congestion level distribution percentages
  * 6 statistics in grid layout
- File automatically downloads when Export clicked
- Button disabled during loading

---

# 📱 MOBILE RESPONSIVE SCREENS

## Screen 11: Mobile Dashboard (390x844)

### 📄 Code Reference

**File Location:** `frontend/src/Dashboard.css` (media queries)

**Relevant CSS Section:**
```css
/* Mobile Responsiveness - Breakpoint: 480px and below */
@media (max-width: 768px) {
  .dashboard {
    padding: 10px;
  }

  .navbar {
    flex-direction: column;
    gap: 10px;
  }

  .navbar h1 {
    font-size: 18px;
  }

  .navbar nav {
    display: none;
    flex-direction: column;
    width: 100%;
  }

  .navbar nav.open {
    display: flex;
  }

  .navbar nav a {
    padding: 12px;
    border-radius: 4px;
    background: #f0f0f0;
  }

  .hamburger-menu {
    display: block;
    padding: 10px;
    cursor: pointer;
    font-size: 20px;
  }

  .kpi-grid {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .kpi-card {
    padding: 15px;
  }

  .kpi-card h3 {
    font-size: 14px;
  }

  .kpi-card .value {
    font-size: 28px;
  }

  .charts-container {
    display: flex;
    flex-direction: column;
    gap: 20px;
  }

  .chart-placeholder {
    height: 300px;
  }
}

/* Extra Small - 480px and below */
@media (max-width: 480px) {
  .navbar {
    padding: 8px;
  }

  .navbar h1 {
    font-size: 16px;
  }

  .kpi-card {
    padding: 12px;
  }

  .kpi-card h3 {
    font-size: 12px;
  }

  .kpi-card .value {
    font-size: 24px;
  }

  .kpi-card .unit {
    font-size: 12px;
  }

  .kpi-card .trend {
    font-size: 12px;
  }

  .chart-placeholder {
    height: 250px;
  }

  button {
    padding: 10px 15px;
    font-size: 14px;
    min-height: 44px;
  }

  input, select, textarea {
    font-size: 16px;
    padding: 10px;
    min-height: 44px;
  }
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Open DevTools (F12)
2. Click Device Toggle (Ctrl+Shift+M)
3. Select iPhone 12 (390x844 resolution)
4. Navigate to: `http://localhost:5173/dashboard`
5. Wait for data to load
6. Screenshot Resolution: **390x844**
7. **What to show in screenshot:**
   - Dashboard in mobile view
   - Single column layout (vertical stacking)
   - KPI cards full width
   - Hamburger menu at top
   - Touch-friendly button sizes

### 📝 Expected Output Description
Mobile dashboard shows:
- Vertical single-column layout
- KPI cards stack vertically (one per row)
- Hamburger menu (☰) in header for navigation
- All text readable at mobile size
- Touch targets minimum 44px height
- Full-width buttons and inputs
- Charts scroll vertically
- No horizontal scrolling needed
- Optimized padding and margins for finger interaction
- Responsive navbar that collapses to hamburger

---

## Screen 12: Mobile Map View (390x844)

### 📄 Code Reference

**File Location:** `frontend/src/TrafficMap.jsx` & `frontend/src/TrafficMap.css` (lines 120-180)

**Relevant CSS Section:**
```css
/* Mobile Map View */
@media (max-width: 768px) {
  #map {
    height: calc(100vh - 200px);
  }

  .legend {
    position: absolute;
    bottom: 80px;
    left: 10px;
    background: white;
    padding: 10px;
    border-radius: 4px;
    font-size: 12px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    z-index: 400;
  }

  .road-details-panel {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    height: 30%;
    background: white;
    border-radius: 12px 12px 0 0;
    padding: 20px;
    box-shadow: 0 -4px 12px rgba(0, 0, 0, 0.15);
    overflow-y: auto;
    animation: slideUp 0.3s ease-out;
    z-index: 500;
  }

  .road-details-panel.swipe-up {
    height: 70%;
  }

  .panel-overlay {
    display: none;
  }

  .close-btn {
    position: absolute;
    top: 10px;
    right: 10px;
  }

  .panel-header {
    padding-bottom: 10px;
    border-bottom: 1px solid #eee;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }

  .panel-body {
    margin-top: 15px;
  }

  .stat-row {
    display: flex;
    justify-content: space-between;
    padding: 8px 0;
    font-size: 13px;
  }
}

@keyframes slideUp {
  from {
    transform: translateY(100%);
  }
  to {
    transform: translateY(0);
  }
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Open DevTools, select iPhone 12 (390x844)
2. Navigate to: `http://localhost:5173/map`
3. Wait for map to load
4. Screenshot Resolution: **390x844**
5. **What to show in screenshot:**
   - Map takes up most of screen
   - Legend in bottom-left corner
   - Bottom sheet panel showing road details (30% of screen)
   - Swipe indicator or hint to expand panel
   - All markers visible on mobile-sized map

### 📝 Expected Output Description
Mobile map view shows:
- Full-screen map (minus address bar)
- Legend positioned in bottom-left corner (small, non-intrusive)
- Bottom sheet panel for road details:
  * Starts at 30% of screen height
  * Can swipe up to expand to 70%
  * Shows road name, vehicles, speed, congestion
  * Close button (X) in top-right
- Road markers visible but appropriately sized for mobile
- Smooth animations for panel open/close
- Touch-friendly interactions
- No background dim (saves space on mobile)

---

# 🔧 STATE & SPECIAL SCREENS

## Screen 13: Loading State

### 📄 Code Reference

**File Location:** Various components with loading states

**Relevant Code Section (example from AnalyticsPage.jsx):**
```javascript
export default function AnalyticsPage() {
  const [isLoading, setIsLoading] = useState(true);
  const [chartData, setChartData] = useState([]);

  useEffect(() => {
    const timer = setInterval(fetchAnalytics, 300);
    return () => clearInterval(timer);
  }, []);

  const fetchAnalytics = async () => {
    setIsLoading(true);
    try {
      const response = await fetch(
        `/api/traffic/analytics?from=${dateRange.from}&to=${dateRange.to}`,
        { headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` } }
      );
      const data = await response.json();
      setChartData(data);
    } catch (error) {
      console.error('Failed to fetch:', error);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading && chartData.length === 0) {
    return (
      <div className="loading-page">
        <div className="spinner"></div>
        <p>Loading analytics data...</p>
        <div className="skeleton-cards">
          <div className="skeleton-card"></div>
          <div className="skeleton-card"></div>
          <div className="skeleton-card"></div>
          <div className="skeleton-card"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="analytics-page">
      {/* Content */}
    </div>
  );
}
```

**CSS for Loading State:**
```css
.loading-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  gap: 20px;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #2196f3;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.skeleton-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  width: 100%;
  max-width: 800px;
}

.skeleton-card {
  height: 200px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  border-radius: 8px;
  animation: loading 1.5s infinite;
}

@keyframes loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Open DevTools Network tab (F12)
2. Set Network throttling to "Slow 3G"
3. Navigate to: `http://localhost:5173/analytics`
4. Quickly take screenshot before page loads
5. Screenshot Resolution: **1920x1080**
6. **What to show in screenshot:**
   - Spinning loader icon (circle spinner)
   - "Loading analytics data..." text
   - 4 skeleton placeholder cards below
   - Shimmer animation on skeleton cards

### 📝 Expected Output Description
Loading state shows:
- Centered spinner animation (rotating circle)
- Loading message text below spinner
- Skeleton placeholder cards with shimmer effect
- 2x2 grid layout for skeleton cards
- Gray placeholder color (#f0f0f0)
- Animation gives feedback that system is working
- Smooth transition to content when loaded

---

## Screen 14: Error State

### 📄 Code Reference

**File Location:** Backend error handler in `app/main.py`

**Relevant Code Section:**
```python
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for all unhandled exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", extra={"request_id": request.headers.get("X-Request-ID")})
    
    environment = os.getenv("ENVIRONMENT", "development")
    
    # In production, return generic error message
    if environment == "production":
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal Server Error",
                "message": "An unexpected error occurred. Please try again later.",
                "status": "error"
            }
        )
    
    # In development, include detailed error info
    return JSONResponse(
        status_code=500,
        content={
            "error": type(exc).__name__,
            "message": str(exc),
            "status": "error",
            "traceback": traceback.format_exc()
        }
    )
```

**Frontend Error Component:**
```javascript
export default function ErrorBoundary({ children }) {
  const [hasError, setHasError] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    const handleError = (event) => {
      setHasError(true);
      setError(event.reason || event.error);
    };

    window.addEventListener('unhandledrejection', handleError);
    return () => window.removeEventListener('unhandledrejection', handleError);
  }, []);

  if (hasError) {
    return (
      <div className="error-page">
        <div className="error-container">
          <h1>❌ Something Went Wrong</h1>
          <p>{error?.message || 'An unexpected error occurred'}</p>
          <div className="error-details">
            <code>{error?.toString()}</code>
          </div>
          <div className="error-actions">
            <button onClick={() => window.location.reload()}>Reload Page</button>
            <button onClick={() => window.history.back()}>Go Back</button>
            <button onClick={() => window.location.href = '/'}>Home</button>
          </div>
        </div>
      </div>
    );
  }

  return children;
}
```

**CSS:**
```css
.error-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 400px;
  background: #fff3cd;
  padding: 20px;
}

.error-container {
  background: white;
  border: 2px solid #dc3545;
  border-radius: 8px;
  padding: 30px;
  max-width: 600px;
  text-align: center;
}

.error-container h1 {
  color: #dc3545;
  margin-bottom: 15px;
}

.error-container p {
  color: #666;
  margin-bottom: 20px;
  font-size: 16px;
}

.error-details {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 4px;
  padding: 15px;
  margin: 20px 0;
  overflow-x: auto;
  text-align: left;
}

.error-details code {
  color: #d32f2f;
  font-family: monospace;
  word-break: break-all;
}

.error-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
  margin-top: 20px;
}

.error-actions button {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.error-actions button:first-child {
  background: #dc3545;
  color: white;
}

.error-actions button:not(:first-child) {
  background: #6c757d;
  color: white;
}
```

### 🎨 UI Screenshot

**Where to Get This Screenshot:**
1. Stop MongoDB server (disconnect database)
2. Navigate to: `http://localhost:5173/dashboard`
3. Try to load data (will fail)
4. Screenshot Resolution: **1920x1080**
5. **What to show in screenshot:**
   - Error page with red/yellow warning colors
   - "❌ Something Went Wrong" heading
   - Error message text
   - Error details in code block
   - 3 action buttons: Reload Page, Go Back, Home

### 📝 Expected Output Description
Error state page shows:
- Centered error container on light red background
- Error emoji and heading
- User-friendly error message
- Technical error details in code block
- Light gray background for details section
- Red border on error container
- 3 action buttons:
  * "Reload Page" (red button)
  * "Go Back" (gray button)
  * "Home" (gray button)
- Professional error handling
- No sensitive information in production

---

# 📋 Implementation Notes

## How to Create the Complete PDF

### Step 1: Capture All Screenshots
Follow the instructions in each screen section to capture:
- 14 desktop screenshots (1920x1080)
- 2 mobile screenshots (390x844)
- Total: 16 screenshots

### Step 2: Organize Screenshots
1. Create folder: `/screenshots`
2. Create subfolders:
   - `1-Authentication/`
   - `2-Dashboard/`
   - `3-Traffic/`
   - `4-Admin/`
   - `5-Mobile/`
   - `6-States/`

3. Save screenshots with names:
   - 01-Registration-Screen.png
   - 02-Login-Screen.png
   - etc.

### Step 3: Create Visual PDF

**Option A: Markdown to PDF**
```bash
pandoc SCREENSHOTS_GUIDE.md -o Traffic_Analyzer_Screenshots.pdf \
  --pdf-engine=xelatex \
  -V geometry:margin=1in
```

**Option B: HTML to PDF (Recommended)**
```bash
# Create HTML version
wkhtmltopdf SCREENSHOTS_GUIDE.html Traffic_Analyzer_Screenshots.pdf
```

**Option C: VS Code + Markdown PDF Extension**
1. Install "Markdown PDF" extension
2. Right-click this file
3. Select "Markdown PDF: Export (PDF)"

###Step 4: Embed Screenshots

Add to markdown (after capturing):

```markdown
![Registration Screenshot](./screenshots/1-Authentication/01-Registration-Screen.png)

*Figure 1: User registration form*
```

### Step 5: Create Final PDF

Run conversion and output high-quality PDF for submission.

---

## 📊 Complete Screenshot Checklist

- [ ] Registration Screen (code + UI screenshot)
- [ ] Login Screen (code + UI screenshot)
- [ ] Dashboard KPIs (code + UI screenshot)
- [ ] Analytics Charts (code + UI screenshot)
- [ ] Map View (code + UI screenshot)
- [ ] Road Details Panel (code + UI screenshot)
- [ ] Traffic Table (code + UI screenshot)
- [ ] Alert Toast (code + UI screenshot)
- [ ] Admin Users (code + UI screenshot)
- [ ] Export Reports (code + UI screenshot)
- [ ] Mobile Dashboard (code + UI screenshot)
- [ ] Mobile Map (code + UI screenshot)
- [ ] Loading State (code + UI screenshot)
- [ ] Error State (code + UI screenshot)

---

**Created:** February 24, 2026  
**Status:** ✅ Ready for Screenshots & PDF Generation  
**Total Sections:** 14 + comprehensive code examples  
**Estimated PDF Size:** 5-10 MB (with all screenshots)
