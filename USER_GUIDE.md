# USER GUIDE
## Nairobi Traffic & Public Transport Analyzer

**Version:** 1.0  
**Date:** February 24, 2026  
**Document Type:** User Manual

---

## TABLE OF CONTENTS

1. [Introduction](#introduction)
2. [System Requirements](#system-requirements)
3. [Installation & Setup](#installation--setup)
4. [Getting Started](#getting-started)
5. [User Roles & Permissions](#user-roles--permissions)
6. [Features Overview](#features-overview)
7. [Detailed User Workflows](#detailed-user-workflows)
8. [Dashboard Guide](#dashboard-guide)
9. [Admin Panel Guide](#admin-panel-guide)
10. [Troubleshooting](#troubleshooting)
11. [FAQ](#faq)
12. [Contact & Support](#contact--support)

---

## INTRODUCTION

### What is Traffic Analyzer?

**Nairobi Traffic & Public Transport Analyzer** is a real-time web-based platform designed to monitor, analyze, and visualize traffic conditions across Nairobi's road network. The system provides:

- **Real-time traffic monitoring** across multiple roads
- **Live KPI dashboards** showing current traffic metrics
- **Interactive maps** displaying road conditions
- **Historical analytics** and trend analysis
- **Role-based access control** for different user types
- **Real-time notifications** of traffic incidents

### Key Benefits

| Feature | Benefit | User Type |
|---------|---------|-----------|
| Real-time KPIs | Quick traffic overview | All users |
| Interactive Map | Visual road status | All users |
| Analytics Dashboard | Trend analysis | Analysts, Admins |
| Traffic Alerts | Incident awareness | Operators, Admins |
| User Management | Access control | Admins only |
| Data Export | Report generation | Analysts, Admins |

---

## SYSTEM REQUIREMENTS

### Minimum Hardware Requirements
- **OS:** Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **RAM:** 4GB minimum (8GB recommended)
- **Storage:** 2GB free space
- **Internet:** Stable connection (broadband recommended)
- **Browser:** Chrome 90+, Firefox 88+, Safari 14+, Edge 90+

### Software Requirements
- **Frontend:** Modern web browser with JavaScript enabled
- **Backend:** Python 3.10+ (if running locally)
- **Database:** MongoDB 6.0+ (local or cloud)
- **Optional:** Node.js 18+ (for development)

### Network Requirements
- Port 5173 available (Frontend - development)
- Port 8000 available (Backend API)
- Port 27017 available (MongoDB - if local)
- HTTPS/WebSocket support for real-time features

---

## INSTALLATION & SETUP

### For End Users (Using Live Application)

1. **Access the Application**
   - Open your web browser
   - Navigate to: `http://localhost:5173` (development) or your deployment URL
   - Wait for the page to load

2. **Create Account or Login**
   - New users: Click "Register here" on the login page
   - Enter your email and password (minimum 8 characters)
   - Click "Register"
   - Your default role will be "public"

3. **First Login**
   - Enter your registered email and password
   - Click "🔐 Login"
   - You will be redirected to the Dashboard

### For Developers (Local Setup)

#### Backend Setup
```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate     # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
# Create a .env file with:
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/traffic_db
JWT_SECRET=your_secret_key_here

# Start the backend server
python -m uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

#### Database Setup
```bash
# If using local MongoDB
# Start MongoDB service (Windows)
net start MongoDB

# Or use MongoDB Atlas (cloud):
# 1. Create account at mongodb.com/cloud/atlas
# 2. Create cluster
# 3. Get connection string
# 4. Add to .env file
```

---

## GETTING STARTED

### First-Time User Workflow

#### Step 1: Register Account
```
1. Click "Register here" link on login page
2. Enter:
   - Email: your@email.com
   - Password: SecurePassword123 (8+ chars)
3. Click "Register" button
4. Account created! You can now login
```

#### Step 2: First Login
```
1. Enter your email
2. Enter your password
3. Click "🔐 Login"
4. Dashboard loads with your role: "public"
```

#### Step 3: Explore Dashboard
```
- View KPI Cards (vehicles, roads, incidents, avg speed)
- Check the interactive traffic map
- Review sidebar navigation
- Click "Profile" for account settings
```

---

## USER ROLES & PERMISSIONS

### 1. PUBLIC User
**Default role for new registrations**

**Permissions:**
- ✅ View all roads
- ✅ View traffic records
- ✅ View KPI summary
- ✅ Access interactive map
- ✅ View analytics (read-only)
- ❌ Cannot create/edit roads
- ❌ Cannot add traffic data
- ❌ Cannot manage users

**Dashboard Access:** Dashboard (read-only)

**Use Case:** General public, commuters checking traffic

---

### 2. OPERATOR User
**Field/traffic monitoring staff**

**Permissions:**
- ✅ All PUBLIC permissions
- ✅ Add/update traffic records
- ✅ Create traffic incidents
- ✅ View real-time alerts
- ✅ Export traffic data
- ❌ Cannot create/manage roads
- ❌ Cannot manage users
- ❌ Cannot access admin panel

**Dashboard Access:** Dashboard + Traffic Data Entry

**Use Case:** Traffic officers, field operators

---

### 3. ANALYST User
**Data analysis & reporting**

**Permissions:**
- ✅ All PUBLIC permissions
- ✅ View analytics & reports
- ✅ Generate custom reports
- ✅ Export data (CSV, PDF)
- ✅ Access historical data
- ✅ Create dashboards
- ❌ Cannot enter traffic data
- ❌ Cannot manage users
- ❌ Cannot manage roads

**Dashboard Access:** Dashboard + Analytics

**Use Case:** Data analysts, traffic engineers

---

### 4. ADMIN User
**System administration**

**Permissions:**
- ✅ All permissions above
- ✅ Manage user accounts (create/edit/delete)
- ✅ Manage roads (create/edit/delete)
- ✅ System configuration
- ✅ Access audit logs
- ✅ Manage API keys
- ✅ System monitoring

**Dashboard Access:** Dashboard + Admin Panel + All Features

**Use Case:** System administrators, project managers

---

## FEATURES OVERVIEW

### 1. Dashboard
**Real-time traffic overview**

**Components:**
- **KPI Cards:** 4 key metrics at a glance
- **Traffic Map:** Interactive Leaflet map
- **Analytics Charts:** Traffic trends (optional)
- **Alerts Panel:** Real-time notifications
- **Refresh Button:** Manual data refresh

**Metrics Displayed:**
- 🚗 Total Vehicles: Aggregate count of vehicles
- 🚦 Roads Monitored: Number of active roads
- ⚠️ Incidents: High-congestion road count
- 📈 Avg Speed: Average vehicle speed (km/h)

---

### 2. Interactive Traffic Map
**Visual road status representation**

**Features:**
- Map shows all monitored roads in Nairobi
- Color-coded markers:
  - 🟢 Green: Low congestion (speed > 60 km/h)
  - 🟡 Yellow: Medium congestion (30-60 km/h)
  - 🔴 Red: High congestion (< 30 km/h)
- Click marker for road details
- Zoom and pan capabilities

**How to Use:**
1. Look at map in dashboard
2. Identify colored pins for each road
3. Click a pin to see road details
4. Pan/zoom to explore different areas

---

### 3. Traffic Records
**Add/view traffic data**

**For Operators:**
1. Navigate to Traffic Data section
2. Select a road from dropdown
3. Enter vehicle count
4. Enter average speed
5. System calculates congestion level automatically
6. Click "Save Record"

**Data Fields:**
- Road: Select from list
- Vehicle Count: Number of vehicles
- Average Speed: km/h (system validates 0-150)
- Congestion Level: Auto-calculated

---

### 4. Real-time Updates (WebSocket)
**Live KPI refresh**

**What Updates:**
- KPI cards refresh every 30 seconds
- Map markers update in real-time
- Alerts appear immediately
- No page refresh needed

**How It Works:**
- Browser connects to WebSocket
- Server broadcasts updates
- Dashboard updates automatically
- Indicator shows "Live" status

---

### 5. Admin Panel
**User management** (Admins only)

**Capabilities:**
- View all users with roles
- Create new users
- Edit user roles
- Delete users
- Search/filter users
- Export user list

**Accessing Admin Panel:**
1. Click "👥 Users" in sidebar (appears for admins)
2. View user list
3. Click user to edit
4. Change role or delete

---

## DETAILED USER WORKFLOWS

### Workflow 1: Check Current Traffic (PUBLIC User)

```
Step 1: Login
  → Enter email & password
  → Click "🔐 Login"

Step 2: View Dashboard
  → See KPI cards with latest counts
  → Check average speed
  → View incident count

Step 3: Check Map
  → Identify colored road pins
  → Green = OK, Yellow = Caution, Red = Congested
  → Plan route accordingly

Step 4: Logout
  → Click "Logout" button
  → Session ends
```

**Time:** 2-3 minutes

---

### Workflow 2: Record Traffic Data (OPERATOR User)

```
Step 1: Login with Operator credentials
  → Navigate to Traffic section

Step 2: Add Traffic Record
  → Select Road: "Mombasa Road"
  → Vehicle Count: 350
  → Average Speed: 32 km/h
  → Click "Save Record"

Step 3: Confirm
  → See success message
  → Record saved to database
  → KPIs update automatically

Step 4: View Real-time Update
  → KPI cards refresh
  → Map markers update
  → Other users see changes immediately (WebSocket)
```

**Time:** 1-2 minutes per record

---

### Workflow 3: Manage Users (ADMIN User)

```
Step 1: Login as Admin
  → Dashboard loads

Step 2: Go to Admin Panel
  → Click "👥 Users" in sidebar
  → See list of all users

Step 3: Change User Role
  → Click on user (e.g., "john@example.com")
  → Select new role: "operator"
  → Click "Save"
  → Role updated

Step 4: Create New User
  → Click "Add User" button
  → Email: new@example.com
  → Role: analyst
  → Click "Create"
  → Welcome email sent (optional)

Step 5: Delete User
  → Click user
  → Click "Delete" button
  → Confirm deletion
  → User removed from system
```

**Time:** 3-5 minutes

---

### Workflow 4: Generate Report (ANALYST User)

```
Step 1: Login as Analyst
  → Dashboard loads

Step 2: Go to Analytics
  → Click analytics section
  → Select date range: Last 7 days
  → Click "Apply Filter"

Step 3: View Charts
  → See traffic trends
  → Peak hours highlighted
  → Congestion distribution shown

Step 4: Export Report
  → Click "Export as PDF"
  → Or "Export as CSV"
  → File downloads
  → Save to your computer

Step 5: Use Reports
  → Share with stakeholders
  → Include in presentations
  → Archive for reference
```

**Time:** 5-10 minutes

---

## DASHBOARD GUIDE

### KPI Cards Section

**Card 1: Total Vehicles 🚗**
- **Shows:** Aggregate count of all vehicles monitored
- **Updates:** Every 30 seconds
- **When High:** > 5000 vehicles indicates heavy traffic
- **Used For:** Traffic intensity assessment

**Card 2: Roads Monitored 🚦**
- **Shows:** Number of roads in system
- **Updates:** When admin adds new roads
- **Range:** Typically 5-50+ roads
- **Used For:** Coverage monitoring

**Card 3: Incidents ⚠️**
- **Shows:** Count of high-congestion roads
- **Updates:** Real-time via WebSocket
- **Color:** Red when > 5 incidents
- **Used For:** Quick alert status

**Card 4: Average Speed 📈**
- **Shows:** System-wide average km/h
- **Updates:** Every 30 seconds
- **Target:** > 40 km/h is good
- **Color:** Green if > 60, Yellow if 30-60, Red if < 30

---

### Map Section

**Controls:**
- **Zoom In/Out:** Use mouse wheel or +/- buttons
- **Pan:** Click and drag map
- **Marker Colors:**
  - 🟢 Green: `speed > 60 km/h` (Low congestion)
  - 🟡 Yellow: `30-60 km/h` (Medium)
  - 🔴 Red: `< 30 km/h` (High)

**Interactivity:**
```
1. Hover over marker → shows road name
2. Click marker → shows details popup:
   - Road name
   - Location coordinates
   - Average speed
   - Vehicle count
   - Congestion level
3. Close popup → click X
```

---

### Traffic Records Table

**Columns:**
| Column | Description |
|--------|-------------|
| Road | Road name |
| Vehicles | Count in this record |
| Speed | Average km/h |
| Congestion | Low/Medium/High |
| Time | Timestamp of record |

**Sorting:**
- Click column header to sort ascending/descending
- Available for: Road name, Speed, Time

**Filtering:**
- Road dropdown: Filter by specific road
- Date range: Select start/end dates
- Congestion level: Show High/Medium/Low only

---

## ADMIN PANEL GUIDE

### User Management

**View Users:**
```
1. Click "👥 Users" in sidebar
2. See table with:
   - Email
   - Role (Admin/Operator/Analyst/Public)
   - Created Date
   - Actions (Edit/Delete)
```

**Edit User:**
```
1. Find user in list
2. Click "Edit" button
3. Change role in dropdown:
   - admin
   - operator
   - analyst
   - public
4. Click "Save"
5. Role updated immediately
```

**Delete User:**
```
1. Find user in list
2. Click "Delete" button
3. Confirm deletion in popup
4. User removed from system
5. All their data retained (optional)
```

**Create New User:**
```
1. Click "Add New User" button
2. Enter:
   - Email: newuser@example.com
   - Password: auto-generated or custom
   - Role: select from dropdown
3. Click "Create"
4. User created
5. Welcome email sent (optional)
```

---

### Road Management

**Add Road:**
```
1. Click "🛣️ Roads" in sidebar
2. Click "Add Road"
3. Enter:
   - Name: "New Road Name"
   - Location: "Latitude, Longitude"
   - Type: highway/urban/rural
4. Click "Save"
5. Road appears on map
```

**Edit Road:**
```
1. Select road from list
2. Click "Edit"
3. Modify fields
4. Click "Save"
```

**Delete Road:**
```
1. Select road
2. Click "Delete"
3. Confirm
4. Road removed (historical data retained)
```

---

## TROUBLESHOOTING

### Issue 1: "Login Failed - Invalid Credentials"

**Possible Causes:**
- Wrong email entered
- Wrong password
- User account doesn't exist
- Email not confirmed (if required)

**Solution:**
```
1. Check email is correct (case-insensitive)
2. Verify password (case-sensitive):
   - Minimum 8 characters
   - Must include letters and numbers
3. If forgotten password:
   - Click "Forgot Password" link
   - Enter email
   - Follow reset instructions
4. If no account:
   - Click "Register here"
   - Create new account
```

---

### Issue 2: "Cannot Connect to Server"

**Possible Causes:**
- Backend server not running
- Wrong server URL
- Network/firewall issues
- Database connection lost

**Solution:**
```
1. Verify backend is running:
   - Terminal should show "Uvicorn running on http://127.0.0.1:8000"
   - Try: http://localhost:8000 in browser
   
2. Check database connection:
   - Verify MongoDB is running
   - Check connection string in .env
   
3. Check firewall:
   - Port 8000 not blocked
   - Port 5173 not blocked
   
4. Browser console (F12):
   - Look for error messages
   - Check Network tab for failed requests
```

---

### Issue 3: "Map Not Loading"

**Possible Causes:**
- No roads in system
- WebSocket disconnected
- Browser doesn't support Leaflet
- Wrong map tile provider

**Solution:**
```
1. Seed mock data:
   - Run: /traffic/seed-data endpoint
   - Should create 6 roads with 90 records
   
2. Refresh page: Ctrl+R (Windows) or Cmd+R (Mac)

3. Check browser console:
   - F12 → Console tab
   - Look for errors
   - Report errors with screenshots

4. Clear cache:
   - Ctrl+Shift+Delete
   - Clear all cached images and files
   - Reload
```

---

### Issue 4: "Changes Not Appearing (KPI/Map Not Updating)"

**Possible Causes:**
- WebSocket connection dropped
- Browser cache outdated
- Data not saved to database
- Wrong role permissions

**Solution:**
```
1. Manual refresh:
   - Click "Refresh" button if visible
   - Or press Ctrl+R
   
2. Check WebSocket status:
   - Open browser console (F12)
   - Look for "WebSocket connected" message
   
3. Verify permissions:
   - Check if your role allows viewing data
   - Public can view, Operator can add data
   
4. Clear cache:
   - Ctrl+Shift+Delete
   - Clear cached data
   - Reload page
```

---

### Issue 5: "Getting 403 Forbidden Error"

**Possible Causes:**
- Not authenticated (token expired)
- Insufficient permissions for endpoint
- Token is invalid

**Solution:**
```
1. Login again:
   - Click Logout
   - Click Login
   - Re-enter credentials
   
2. Check role permissions:
   - Verify your role can access feature
   - Example: Only admins can access /admin
   
3. Check token:
   - Open browser console
   - Run: localStorage.getItem('token')
   - Should return long string, not null
   
4. Clear storage if needed:
   - In console: localStorage.clear()
   - Logout and login again
```

---

## FAQ

### Q1: How often are KPIs updated?
**A:** Every 30 seconds via WebSocket. For manual refresh, click the refresh button on dashboard.

---

### Q2: Can I export traffic data?
**A:** Yes, if you have Analyst or Admin role. Click "Export as CSV" or "Export as PDF" on analytics page.

---

### Q3: What's the difference between roles?
**A:** See [User Roles & Permissions](#user-roles--permissions) section above. Each role has different capabilities.

---

### Q4: How do I reset my password?
**A:** Click "Forgot Password" on login page, enter email, follow instructions.

---

### Q5: Can I change my email after registration?
**A:** Not in current version. Please contact admin to create new account.

---

### Q6: Why is my map zoomed to wrong location?
**A:** The map shows Nairobi coordinates by default. Coordinates shown are latitude/longitude. Verify road coordinates are correct in admin panel.

---

### Q7: How real-time is the data?
**A:** Data is as real-time as users enter it. Live updates via WebSocket happen immediately when new records added.

---

### Q8: Can I download historical reports?
**A:** Yes, Analyst and Admin roles can filter by date and export reports.

---

### Q9: What if I see "No Data Available"?
**A:** Either no roads/records exist or you don't have permission. Admin can seed mock data at `/traffic/seed-data` endpoint.

---

### Q10: Is my data secure?
**A:** Yes. All data encrypted in transit (HTTPS). Passwords hashed. Role-based access control enforces permissions.

---

## CONTACT & SUPPORT

### Technical Support

**For Issues/Bugs:**
1. Check Troubleshooting section above
2. Check browser console for error messages
3. Save screenshot of error
4. Contact support with:
   - Screenshot
   - Steps to reproduce
   - Browser version
   - Time issue occurred

**Support Contact:**
- Email: support@trafficanalyzer.local
- Response time: 24-48 hours (development version)

---

### Documentation

**Additional Resources:**
- System Architecture Doc: `ARCHITECTURE.md`
- API Documentation: `http://localhost:8000/docs`
- Implementation Plan: `IMPLEMENTATION_PLAN.md`
- Troubleshooting Guide: This document

---

### Feedback

**We Value Your Feedback:**
- Feature requests
- UI/UX suggestions
- Performance issues
- Documentation improvements

Please send feedback to: feedback@trafficanalyzer.local

---

## APPENDIX

### A. Keyboard Shortcuts

| Action | Windows | Mac |
|--------|---------|-----|
| Refresh | Ctrl+R | Cmd+R |
| Developer Console | F12 | Cmd+Option+I |
| Clear Cache | Ctrl+Shift+Del | Cmd+Shift+Del |
| Search | Ctrl+F | Cmd+F |

---

### B. Glossary

**Term | Definition**
|------|------------|
| **KPI** | Key Performance Indicator - main metrics |
| **WebSocket** | Real-time bidirectional communication |
| **Congestion Level** | Low/Medium/High based on speed |
| **JWT** | JSON Web Token - authentication method |
| **RBAC** | Role-Based Access Control |
| **MongoDB** | NoSQL database used in system |
| **FastAPI** | Python web framework for backend |
| **React** | JavaScript library for frontend |

---

### C. System Limits

| Item | Limit | Notes |
|------|-------|-------|
| Max roads | 1000 | Can add more with DB scaling |
| Max users | Unlimited | Scalable |
| Data retention | 1 year | Configurable |
| Concurrent users | 100+ | Depends on server |
| Records per day | 100,000+ | Depends on DB capacity |

---

### D. Browser Compatibility

| Browser | Version | Status |
|---------|---------|--------|
| Chrome | 90+ | ✅ Fully supported |
| Firefox | 88+ | ✅ Fully supported |
| Safari | 14+ | ✅ Fully supported |
| Edge | 90+ | ✅ Fully supported |
| Internet Explorer | Any | ❌ Not supported |

---

**End of User Guide**

**Version History:**
- v1.0 — February 24, 2026 — Initial release

**Last Updated:** February 24, 2026  
**Document Owner:** Traffic Analyzer Team
