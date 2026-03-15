import { useState, useEffect } from 'react';
import '../styles/AlertBanner.css';

export default function AlertBanner({ alerts = [] }) {
  const [removedIndices, setRemovedIndices] = useState(new Set());

  useEffect(() => {
    // Auto-remove alerts after 6 seconds
    const timers = alerts.map((alert, idx) =>
      setTimeout(() => {
        setRemovedIndices((prev) => new Set([...prev, idx]));
      }, 6000)
    );

    return () => timers.forEach((t) => clearTimeout(t));
  }, [alerts]);

  const removeAlert = (index) => {
    setRemovedIndices((prev) => new Set([...prev, index]));
  };

  const visibleAlerts = alerts.filter((_, idx) => !removedIndices.has(idx));

  if (visibleAlerts.length === 0) return null;

  return (
    <div className="alerts-container">
      {visibleAlerts.map((alert, idx) => (
        <div key={idx} className={`alert-item alert-${alert.type}`}>
          <div className="alert-icon">
            {alert.type === 'critical' && '🚨'}
            {alert.type === 'warning' && '⚠️'}
            {alert.type === 'info' && 'ℹ️'}
            {alert.type === 'success' && '✅'}
          </div>
          <div className="alert-content">
            <h4>{alert.title}</h4>
            <p>{alert.message}</p>
            {alert.road && <span className="alert-road">📍 {alert.road}</span>}
            {alert.link && (
              <a href={alert.link} className="alert-link">
                View on traffic page
              </a>
            )}
          </div>
          <button
            className="alert-close"
            onClick={() => removeAlert(idx)}
            aria-label="Close alert"
          >
            ×
          </button>
        </div>
      ))}
    </div>
  );
}
