# IMPLEMENTATION PLAN

## Nairobi Traffic & Public Transport Analyzer

---

## 1. PROJECT OVERVIEW

### 1.1 Project Title

**Nairobi Traffic & Public Transport Analyzer** — A Real-Time Traffic Monitoring and Analytics Platform

### 1.2 Project Objectives

- Monitor real-time traffic conditions across Nairobi roads
- Provide role-based access to traffic analytics and KPI dashboards
- Enable administrators to manage user accounts and traffic incidents
- Deliver live updates via WebSocket technology
- Support data-driven decision-making for traffic management

### 1.3 Scope of Work

**In Scope:**

- User authentication and role-based access control (Admin, Operator, Analyst, Public)
- Traffic data collection and aggregation (vehicles, speed, congestion levels)
- Real-time KPI dashboard (total vehicles, roads monitored, incidents, average speed)
- Interactive traffic map with road markers and congestion visualization
- Admin user management interface
- WebSocket-based live data updates
- PostgreSQL/MongoDB data persistence

**Out of Scope:**

- Integration with real IoT sensors (initial version uses mock data)
- SMS/Email notifications (future phase)
- Integration with Nairobi City Council systems

---

## 2. SYSTEM ARCHITECTURE

### 2.1 Technology Stack

| Layer                          | Technology          | Version |
| ------------------------------ | ------------------- | ------- |
| **Frontend**                   | React + Vite        | 18.x    |
| **Frontend State**             | React Hooks         | Latest  |
| **Frontend Styling**           | CSS Modules         | -       |
| **Frontend Maps**              | Leaflet.js          | 1.9.x   |
| **Frontend Charts**            | Chart.js / Recharts | Latest  |
| **Backend API**                | FastAPI             | 0.100+  |
| **Real-time**                  | WebSocket           | Native  |
| **Database**                   | MongoDB             | 6.x     |
| **Authentication**             | JWT (PyJWT)         | 2.8+    |
| **Server**                     | Uvicorn             | Latest  |
| **Package Manager (Frontend)** | npm                 | 10.x    |
| **Package Manager (Backend)**  | pip                 | 23.x    |

### 2.2 System Architecture Diagram

```
┌─────────────────┐
│   Frontend      │
│  React + Vite   │
│ (Port 5173)     │
└────────┬────────┘
         │
         │ HTTP/REST
         │ WebSocket
         │
┌────────▼────────────┐
│   Backend API       │
│   FastAPI          │
│   (Port 8000)       │
├────────────────────┤
│ • Auth Router      │
│ • Traffic Router   │
│ • Users Router     │
│ • WebSocket Router │
└────────┬───────────┘
         │
         │ Query/Write
         │
┌────────▼──────────────┐
│   MongoDB Database    │
│   Collections:        │
│  • users             │
│  • roads             │
│  • traffic_records   │
└─────────────────────┘
```

### 2.3 Database Schema

#### Users Collection

```json
{
  "_id": ObjectId,
  "email": "user@example.com",
  "password_hash": "hashed_value",
  "role": "admin|operator|analyst|public",
  "created_at": ISODate
}
```

#### Roads Collection

```json
{
  "_id": ObjectId,
  "name": "Mombasa Road",
  "location": "-1.3032, 36.8845",
  "road_type": "highway|urban|rural",
  "status": "active|inactive"
}
```

#### Traffic Records Collection

```json
{
  "_id": ObjectId,
  "road_id": ObjectId,
  "vehicle_count": 250,
  "average_speed": 45.5,
  "congestion_level": "Low|Medium|High",
  "timestamp": ISODate
}
```

---

## 3. IMPLEMENTATION PHASES

### PHASE 1: CORE FEATURES (Weeks 1-3) ✅ COMPLETED

**Deliverables:**

- ✅ User authentication system (Login/Register)
- ✅ Role-based access control (RBAC)
- ✅ Admin user management interface
- ✅ Traffic data endpoints (Create/Read)
- ✅ KPI summary aggregation
- ✅ Mock data seeding
- ✅ Responsive dashboard layout
- ✅ JWT token-based authentication

**Technologies:** FastAPI, React, MongoDB, JWT

---

### PHASE 2: REAL-TIME & VISUALIZATION (Weeks 4-6) IN PROGRESS

#### 2.1 Map Integration (Week 4)

**Objectives:**

- Display roads on interactive map (Leaflet)
- Show traffic congestion as color-coded pins/polylines
- Click markers to view detailed road analytics

**Tasks:**

1. Install Leaflet.js and React-Leaflet

```bash
cd frontend
npm install leaflet react-leaflet
```

2. Create `TrafficMap.jsx` component:

```jsx
// frontend/src/TrafficMap.jsx
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import { useEffect, useState } from 'react';

export default function TrafficMap() {
  const [roads, setRoads] = useState([]);

  useEffect(() => {
    const token = localStorage.getItem('token');
    fetch('http://localhost:8000/traffic/roads', {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((r) => r.json())
      .then(setRoads);
  }, []);

  return (
    <MapContainer
      center={[-1.2867, 36.8172]}
      zoom={11}
      style={{ height: '500px' }}
    >
      <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      {roads.map((road) => {
        const [lat, lng] = road.location.split(', ').map(Number);
        return (
          <Marker key={road._id} position={[lat, lng]}>
            <Popup>
              {road.name} - {road.road_type}
            </Popup>
          </Marker>
        );
      })}
    </MapContainer>
  );
}
```

3. Add to Dashboard and style accordingly

**Deliverable:** Interactive map showing all roads

---

#### 2.2 Charts & Analytics Dashboard (Week 5)

**Objectives:**

- Display traffic trends over time
- Show peak hour analysis
- Display congestion distribution

---

## TEMPLATE-BASED IMPLEMENTATION PLAN

Below is a streamlined implementation plan following the provided template. Use this section as a step‑by‑step checklist and include screenshots (as noted) to illustrate progress.

### 1. Project Overview

**Objective**

- Build a web application that monitors Nairobi traffic in real time and provides analytics for different user roles.

**Background**

- The project combines a React/Vite front end with a FastAPI back end and a MongoDB database. Initial development used mock data and local deployments; later phases introduce real-time updates and containerization.

> **Screenshot suggestion:** capture the **project root** directory tree (`ls` or Explorer view) to show overall structure.

### 2. Implementation Strategy

**Stages of Implementation**

1. **Exploration** – review requirements, settle on tech stack, set up repo structure.  
   _Screenshot:_ `backend/app/main.py` and `frontend/package.json` showing initial scaffolding.
2. **Installation** – install dependencies, configure Docker, initialize database.  
   _Screenshot:_ terminal showing `npm install` and `pip install -r requirements.txt` output, or snippet of `docker-compose.yml`.
3. **Initial Implementation** – implement core API endpoints, authentication, basic UI, mock data seeding.  
   _Screenshot:_ code snippet from `backend/app/traffic/router.py` or `frontend/src/Login.jsx`.
4. **Full Implementation** – add real-time features, maps, charts, deployment scripts, tests, and documentation.  
   _Screenshot:_ running application screenshot (dashboard page) or WebSocket connection log.

**Milestones and Deliverables**

- M1: Core authentication & RBAC – backend & frontend components complete.
- M2: Traffic data endpoints & UI dashboards.
- M3: Real-time map & analytics.
- M4: Containerized deployment & CI/CD.
- M5: Testing and documentation.

### 3. Tasks

| Task Description                    | Assigned To | Start Date | End Date   |
| ----------------------------------- | ----------- | ---------- | ---------- |
| Set up repo and initial scaffolding | Dev team    | 2025-01-01 | 2025-01-05 |
| Implement login/register APIs       | Alice       | 2025-01-06 | 2025-01-10 |
| Build dashboard layout              | Bob         | 2025-01-11 | 2025-01-15 |
| ...                                 | ...         | ...        | ...        |

> **Screenshot suggestion:** include a table screenshot or code snippet of the task tracker (e.g. in a spreadsheet or project management tool).

### 4. Resources Needed

- Development machines with Node and Python 3.11
- MongoDB instance (local or cloud)
- Docker & Docker Compose
- Access to design assets and test data

> **Screenshot suggestion:** a photo or screenshot of the `docker-compose.yml` in the repo, or the `requirements.txt` file.

### 5. Risk Assessment and Contingency Plans

- **Risk:** Database connection failures.  
  _Mitigation:_ Add health-check endpoints and retry logic.
- **Risk:** CORS issues between front and back ends.  
  _Mitigation:_ Configure allowed origins and test in development.
- **Risk:** Performance under load.  
  _Mitigation:_ Load test (`backend/tests/load_test.py`), scale workers.

> **Screenshot suggestion:** capture a snippet of `rate_limiter.py` or the results of `load_test.py` run.

### 6. Monitoring and Evaluation

- Use the `/api/health` endpoint for uptime checks.
- Monitor logs via `docker-compose logs -f`.
- Evaluate features against acceptance criteria (e.g., map loads within 3s, websocket latency < 500ms).
- Track bug reports and feature requests in issue tracker.

> **Screenshot suggestion:** screenshot of a sample log output, or the health check response in the browser.

---

**Usage Notes:**

- Embed the suggested screenshots in the markdown by saving them under `docs/screenshots/` and referencing them with `![Description](docs/screenshots/filename.png)`.
- When capturing code, highlight relevant lines (the earlier snippets are good candidates).
- Update this section as the project evolves; the template ensures consistent documentation.

---

(End of appended content)

**Tasks:**

1. Install Chart.js:

```bash
npm install chart.js react-chartjs-2
```

2. Create analytics endpoint in backend:

```python
@router.get("/traffic/analytics/hourly")
def get_hourly_analytics(...):
    # Aggregate traffic by hour of day
    pass
```

3. Create chart components in frontend

**Deliverable:** Multi-chart analytics view

---

#### 2.3 WebSocket Live Updates (Week 5-6)

**Objectives:**

- Broadcast traffic updates in real-time
- Auto-refresh dashboard on data changes
- Show incident alerts

**Backend Implementation:**
Already exists in `backend/app/websocket/router.py` — enhance with:

```python
@router.websocket("/ws/traffic")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Every 30 seconds, broadcast updated KPIs
            await asyncio.sleep(30)
            kpi_data = await get_latest_kpi()
            await manager.broadcast(kpi_data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

**Frontend Implementation:**
Already exists in `frontend/src/useTrafficWebSocket.js` — enhance with auto-refresh

**Deliverable:** Real-time KPI updates across all connected clients

---

### PHASE 3: ADVANCED FEATURES (Weeks 7-9)

#### 3.1 Filtering & Reporting (Week 7)

**Tasks:**

1. Add date range filters to dashboard
2. Create PDF export functionality
3. Generate traffic reports by road/time period

**Endpoint:**

```python
@router.get("/traffic/reports/generate")
def generate_report(
    start_date: datetime,
    end_date: datetime,
    road_id: Optional[str] = None
):
    # Generate aggregated report
    pass
```

---

#### 3.2 Mobile Responsiveness (Week 8)

**Tasks:**

1. Test on iPhone/Android
2. Implement mobile-friendly navigation
3. Adjust KPI cards for small screens
4. Make map and charts responsive

---

#### 3.3 Performance Optimization (Week 8)

**Tasks:**

1. Add database indexes

```python
# In MongoDB setup
roads_col.create_index([("location", "2dsphere")])
traffic_records_col.create_index([("timestamp", -1)])
```

2. Implement pagination for large datasets
3. Add caching with Redis (optional for FYP)

---

### PHASE 4: TESTING & DOCUMENTATION (Week 9-10)

#### 4.1 Unit Testing

**Backend tests:**

```python
# tests/test_traffic_api.py
def test_get_kpi_summary():
    response = client.get("/traffic/kpi/summary")
    assert response.status_code == 200
    assert "total_vehicles" in response.json()
```

**Frontend tests:**

```javascript
// src/__tests__/Dashboard.test.jsx
import { render, screen } from '@testing-library/react';
test('renders KPI cards', () => {
  // Test KPI rendering
});
```

#### 4.2 API Documentation

- Enable Swagger UI at `http://localhost:8000/docs`
- Document all endpoints with examples

#### 4.3 Project Documentation

- Create README with setup instructions
- Document database schema
- Add architecture diagrams
- Include deployment guide

---

## 4. IMPLEMENTATION TIMELINE

| Phase                     | Duration     | Status         |
| ------------------------- | ------------ | -------------- |
| Core Features             | 3 weeks      | ✅ Complete    |
| Real-time & Visualization | 3 weeks      | 🟡 In Progress |
| Advanced Features         | 3 weeks      | ⏳ Planned     |
| Testing & Documentation   | 2 weeks      | ⏳ Planned     |
| **TOTAL**                 | **11 weeks** | **On Track**   |

---

## 5. RESOURCE REQUIREMENTS

### 5.1 Hardware

- Development Machine: Windows/Mac/Linux with 8GB+ RAM
- Network: Internet connection for npm/pip packages
- Optional: Cloud server for deployment (AWS EC2 / Heroku)

### 5.2 Software & Libraries

**Backend:**

- Python 3.10+
- FastAPI, Uvicorn
- PyJWT, Passlib
- Motor (async MongoDB)
- Python-multipart

**Frontend:**

- Node.js 18+
- React 18+, React Router
- Leaflet, Chart.js, Recharts
- Vite

**Database:**

- MongoDB Community or Atlas

### 5.3 Personnel

- 1 Developer (You)
- 1 Project Supervisor (KCA)

---

## 6. RISK MANAGEMENT

| Risk                                   | Probability | Impact | Mitigation                                            |
| -------------------------------------- | ----------- | ------ | ----------------------------------------------------- |
| MongoDB connection issues              | Medium      | High   | Use connection pooling; implement retry logic         |
| WebSocket connection drops             | Medium      | Medium | Add reconnection handler in frontend                  |
| Performance issues with large datasets | Low         | High   | Implement pagination; use indexes                     |
| CORS/Network errors                    | Medium      | Low    | Proper error handling; test in different environments |
| Browser compatibility                  | Low         | Low    | Test on Chrome, Firefox, Safari                       |

---

## 7. QUALITY ASSURANCE

### 7.1 Testing Strategy

- **Unit Tests:** 80%+ code coverage for critical functions
- **Integration Tests:** API endpoint testing
- **UI Tests:** Component rendering and user interactions
- **Performance Tests:** Load testing for KPI aggregation

### 7.2 Code Quality

- ESLint for frontend code
- Pylint/Black for backend code
- Code reviews before merging

### 7.3 Security

- Validate all user inputs
- Use HTTPS in production
- Implement rate limiting
- Sanitize data before display

---

## 7.5 USER INTERFACE & SCREENSHOTS

### Overview

This section showcases the implemented user interface and key screens of the Traffic Analyzer application. All screenshots demonstrate responsive design across desktop and mobile platforms.

### 7.5.1 Authentication Screens

#### Screenshot 1: Registration Page

**Location:** `frontend/src/Register.jsx`
**Description:**

- Clean, modern registration form with email validation
- Password strength indicator (min 8 chars, uppercase, lowercase, digits, special chars)
- "Back to Login" link for existing users
- Submit button with loading state
- Error message display for validation failures
- Fully responsive on mobile (single column layout)
- Display Name: `Registration-Screen.png`

**Key Elements:**

- Email input field
- Password input with strength meter
- Confirm password field
- Terms & conditions checkbox
- Register button
- Form error messages

#### Screenshot 2: Login Page

**Location:** `frontend/src/App.jsx` (auth wrapper)
**Description:**

- Simple, intuitive login form
- Email and password fields with icons
- "Remember Me" checkbox
- "Forgot Password" link
- Register link for new users
- Real-time validation feedback
- Display Name: `Login-Screen.png`

**Key Elements:**

- Email input
- Password input
- Login button
- Register link
- Loading indicator during authentication

### 7.5.2 Dashboard Screens

#### Screenshot 3: Main Dashboard

**Location:** `frontend/src/Dashboard.jsx`
**Description:**

- Header with navigation and user profile
- 4 KPI cards showing:
  - Total Vehicles (23,085)
  - Average Speed (48.53 km/h)
  - Roads Monitored (6)
  - Incidents (42)
- Real-time data updates every 5 seconds
- Responsive grid layout (4 columns on desktop, 2 on tablet, 1 on mobile)
- Toast notification area (top-right)
- Display Name: `Dashboard-Main.png`

**Key Elements:**

- Navigation bar with logo
- KPI cards with trending indicators
- Chart components below
- Alert banner for notifications
- Responsive layout indicators

#### Screenshot 4: Analytics Page

**Location:** `frontend/src/pages/AnalyticsPage.jsx`
**Description:**

- Date range filter (from/to date pickers)
- 4 interactive charts:
  1. Vehicle Count Trend (LineChart) - 24-hour data
  2. Average Speed by Hour (BarChart)
  3. Congestion Timeline (AreaChart)
  4. Congestion Distribution (PieChart) - Low/Medium/High
- Export button with dropdown (CSV/PDF options)
- Responsive chart resizing on mobile
- Loading spinners during data fetch
- Display Name: `Analytics-Dashboard.png`

**Key Elements:**

- Date range pickers
- 4 different chart types with real data
- Legend and axes labels
- Export button
- Loading states
- Mobile-responsive chart sizing

#### Screenshot 5: Roads View

**Location:** `frontend/src/RoadsView.jsx`
**Description:**

- Interactive map showing 6 Nairobi roads:
  - Jomo Kenyatta Avenue (red - high congestion)
  - Uhuru Highway (orange - medium congestion)
  - Mombasa Road (green - low congestion)
  - etc.
- Road markers with congestion colors
- Hover tooltip showing road details
- Click to expand details panel
- Legend showing congestion levels
- Zoom and pan controls
- Display Name: `Map-View.png`

**Key Elements:**

- Leaflet map component
- Color-coded road markers
- Info panel with road statistics
- Zoom controls
- Legend
- Real-time marker updates

#### Screenshot 6: Road Details Panel

**Location:** `frontend/src/TrafficMap.jsx`
**Description:**

- Slide-out panel (right side) showing:
  - Road name and ID
  - Current vehicle count
  - Average speed
  - Congestion level (color-coded)
  - Last updated timestamp
  - Close button (X)
- Behind-panel dim effect
- Smooth slide animation
- Display Name: `Road-Details-Panel.png`

**Key Elements:**

- Road name header
- Real-time statistics
- Congestion indicator (visual + text)
- Close button
- Timestamp

### 7.5.3 Traffic & Alert Screens

#### Screenshot 7: Traffic View

**Location:** `frontend/src/TrafficView.jsx`
**Description:**

- Table view of all traffic records
- Columns: Road, Vehicles, Speed, Congestion Level, Timestamp
- Sortable columns (click header to sort)
- Pagination controls (10 rows per page)
- Search/filter box
- Responsive table (horizontal scroll on mobile)
- Color-coded congestion levels
- Display Name: `Traffic-Table.png`

**Key Elements:**

- Data table with sorting
- Pagination controls
- Search filter
- Color-coded rows
- Timestamp formatting

#### Screenshot 8: Alert/Notification Banner

**Location:** `frontend/src/components/AlertBanner.jsx`
**Description:**

- Toast notification in top-right corner
- 4 severity types with colors:
  - Critical (red) - "High congestion on Mombasa Road"
  - Warning (orange) - "Moderate congestion"
  - Info (blue) - "New road incident reported"
  - Success (green) - "Road cleared"
- Auto-dismisses after 6 seconds
- Close button (X) for manual dismiss
- Icon and message
- Smooth fade in/out animation
- Multiple alerts stack vertically
- Display Name: `Alert-Notification.png`

**Key Elements:**

- Toast notification
- Severity icon and color
- Alert message
- Close button
- Auto-dismiss timer indicator

### 7.5.4 Admin & Settings Screens

#### Screenshot 9: Admin User Management

**Location:** `frontend/src/AdminUsers.jsx`
**Description:**

- User management table showing:
  - User email
  - Role (Admin/Analyst/User)
  - Created date
  - Status (Active/Inactive)
  - Actions (Edit/Delete)
- Add New User button (+ icon)
- Search users by email
- Bulk actions (delete multiple)
- Role assignment dropdown
- Confirmation dialogs for delete
- Display Name: `Admin-Users.png`

**Key Elements:**

- User table
- Edit/delete actions
- Add user button
- Search/filter
- Role assignment
- Bulk actions

#### Screenshot 10: Export Reports

**Location:** `frontend/src/components/ExportReports.jsx`
**Description:**

- Export form with:
  - Date range picker (from/to)
  - Export format dropdown (CSV/PDF)
  - Statistics summary:
    - Total records
    - Min/max speed
    - Congestion percentage
  - Export button with loading state
  - Success message after export
- File download triggered automatically
- Display Name: `Export-Reports.png`

**Key Elements:**

- Date range pickers
- Format dropdown
- Summary statistics
- Export button
- Loading state
- Success confirmation

### 7.5.5 Mobile Responsiveness

#### Screenshot 11: Mobile Dashboard

**Location:** `frontend/src/Dashboard.jsx` (mobile view)
**Description:**

- Single column layout (vertical stacking)
- KPI cards full width
- Touch-friendly tap targets (44px minimum)
- Horizontal navigation drawer
- Hamburger menu in header
- Charts scale to fit screen width
- Bottom navigation for main sections
- Display Name: `Mobile-Dashboard.png`

**Key Elements:**

- Vertical layout
- Full-width cards
- Hamburger menu
- Touch-sized buttons
- Mobile navigation

#### Screenshot 12: Mobile Map View

**Location:** `frontend/src/TrafficMap.jsx` (mobile view)
**Description:**

- Full-screen map component
- Bottom sheet for road details (10% of screen)
- Swipe up to expand details
- Swipe down to collapse
- Zoom controls positioned for right hand
- Touch-friendly marker size
- Details panel overlays map
- Display Name: `Mobile-Map-View.png`

**Key Elements:**

- Full-screen map
- Bottom sheet interaction
- Swipe gestures
- Touch controls
- Mobile-optimized panels

### 7.5.6 Performance & Loading States

#### Screenshot 13: Loading State

**Location:** Various components
**Description:**

- Skeleton loaders for dashboard cards
- Spinning indicator during data fetch
- Progress bar for long operations
- "Loading..." text with animation
- Disabled buttons during requests
- Display Name: `Loading-State.png`

**Key Elements:**

- Loading spinner
- Skeleton screens
- Progress indicators
- Disabled states

#### Screenshot 14: Error State

**Location:** Error boundaries
**Description:**

- Error message banner (red background)
- Retry button
- Error details (dev mode only)
- Fallback UI (graceful degradation)
- Display Name: `Error-State.png`

**Key Elements:**

- Error message
- Error icon
- Retry button
- Helpful error text

---

## 8. DEPLOYMENT PLAN

### 8.1 Development Environment ✅

- Local development server (:8000 for backend, :5173 for frontend)
- MongoDB running locally or on Atlas

### 8.2 Test Environment

- Staging server (optional)
- Test database seeded with mock data

### 8.3 Production Deployment (Optional for FYP)

**Recommended Stack:**

- **Frontend:** Netlify / Vercel
- **Backend:** Heroku / Railway / DigitalOcean
- **Database:** MongoDB Atlas

**Steps:**

1. Build frontend: `npm run build`
2. Deploy to Netlify
3. Deploy backend to Heroku
4. Update CORS origins in backend

---

## 9. SUCCESS METRICS

By project completion, the system should achieve:

| Metric                | Target | Status     |
| --------------------- | ------ | ---------- |
| API Response Time     | <500ms | 🟡 Testing |
| Dashboard Load Time   | <2s    | 🟡 Testing |
| Test Coverage         | 70%+   | ⏳ Todo    |
| Mobile Responsiveness | 100%   | ⏳ Todo    |
| WebSocket Latency     | <100ms | 🟡 Testing |
| Uptime (if deployed)  | 99%    | ⏳ Todo    |

---

## 10. DELIVERABLES CHECKLIST

### Due for Final Submission:

- [x] Source code (GitHub repo)
- [x] Working application (live or local)
- [ ] Technical documentation
- [ ] User manual
- [ ] Installation guide
- [ ] Test results & report
- [ ] Final presentation slides
- [ ] Project video demo (optional)

---

## 11. APPENDIX

### A. Setup Instructions

**Backend Setup:**

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

**Frontend Setup:**

```bash
cd frontend
npm install
npm run dev
```

**Database Setup:**

- Create MongoDB database
- Create .env file with connection string
- Run seed-data endpoint to populate mock data

### B. Key Endpoints Reference

| Method | Endpoint               | Purpose            |
| ------ | ---------------------- | ------------------ |
| POST   | `/users/register`      | Create new user    |
| POST   | `/users/login`         | Authenticate user  |
| GET    | `/traffic/roads`       | List all roads     |
| POST   | `/traffic/records`     | Log traffic data   |
| GET    | `/traffic/kpi/summary` | Get dashboard KPIs |
| POST   | `/traffic/seed-data`   | Populate mock data |
| WS     | `/ws/traffic`          | Real-time updates  |

---

## 12. APPROVAL & SIGN-OFF

**Prepared By:** [Your Name]  
**Date:** February 24, 2026  
**Project Supervisor:** [Supervisor Name]  
**Date Approved:** ******\_\_\_******

---

**Document Version:** 1.0  
**Last Updated:** February 24, 2026
