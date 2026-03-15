import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import App from './App'
import Register from './Register'
import AdminUsers from './AdminUsers'
import TrafficView from './TrafficView'
import RoadsView from './RoadsView'
import AnalyticsDashboard from './pages/AnalyticsDashboard'
import './index.css'
import Dashboard from './Dashboard'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dashboard" element={<Dashboard/>} />
        <Route path="/analytics" element={<AnalyticsDashboard />} />
        <Route path="/admin" element={<AdminUsers />} />
        <Route path="/traffic" element={<TrafficView />} />
        <Route path="/roads" element={<RoadsView />} />
      </Routes>
    </BrowserRouter>
  </React.StrictMode>
)