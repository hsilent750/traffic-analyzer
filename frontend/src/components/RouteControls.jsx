import { useEffect, useState } from 'react'

const EMOJI_MARKERS = {
  accident: '💥',
  police_check: '👮',
  High: '🚨',
  Medium: '🚧',
  Low: '✅',
}

export default function RouteControls() {
  const [state, setState] = useState({
    route: null,
    routeLoading: false,
    routeError: '',
    visibleTypes: { accident: true, police_check: true, High: true, Medium: true, Low: true },
    operatorMode: false,
    pendingIncidentPos: null,
    pendingIncidentType: 'accident',
    mode: null,
  })

  useEffect(() => {
    function onState(e) {
      setState((s) => ({ ...s, ...e.detail }))
    }
    window.addEventListener('traffic:route-state', onState)
    return () => window.removeEventListener('traffic:route-state', onState)
  }, [])

  const send = (cmd, payload = {}) => {
    window.dispatchEvent(new CustomEvent('traffic:route-cmd', { detail: { cmd, ...payload } }))
  }

  const toggleType = (t) => send('toggleType', { type: t })
  const setMode = (m) => send('setMode', { mode: m })
  const findRoute = () => send('findRoute')
  const clearRoute = () => send('clearRoute')
  const setOperator = (v) => send('setOperator', { value: v })
  const submitIncident = () => send('submitIncident')
  const setPending = (pos) => send('setPending', { pos })

  return (
    <div className="route-controls-inline">
      <span className="route-title">🗺️ Route planner</span>
      <div className="route-buttons">
        <button
          className={`route-btn ${state.mode === 'start' ? 'active' : ''}`}
          onClick={() => setMode(state.mode === 'start' ? null : 'start')}
        >
          📍 Start
        </button>
        <button
          className={`route-btn ${state.mode === 'end' ? 'active' : ''}`}
          onClick={() => setMode(state.mode === 'end' ? null : 'end')}
        >
          🏁 End
        </button>
        <button className="route-btn primary" onClick={findRoute} disabled={state.routeLoading}>
          {state.routeLoading ? '⏳ Finding…' : '🔍 Find best route'}
        </button>
        <button className="route-btn" onClick={clearRoute}>
          🗑️ Clear
        </button>
      </div>

      {state.mode && <span className="route-hint">Click on map to set {state.mode === 'start' ? 'start' : 'end'} point</span>}
      {state.routeError && <span className="route-error">{state.routeError}</span>}

      {state.route && (
        <div className="route-summary">
          <span>📏 {(state.route.distance || 0).toFixed(1)} km · ⏱️ ~{state.route.duration} min</span>
        </div>
      )}

      <div className="filter-controls">
        <label style={{fontSize:12, marginRight:6}}>Show:</label>
        {Object.keys(EMOJI_MARKERS).map((k) => (
          <label key={k} style={{marginRight:8, fontSize:12}}>
            <input
              type="checkbox"
              checked={state.visibleTypes?.[k]}
              onChange={() => toggleType(k)}
            />{' '}
            {EMOJI_MARKERS[k]} {k}
          </label>
        ))}
      </div>

      {(state.operatorMode || state.role === 'operator' || state.role === 'admin') && (
        <div style={{ marginTop: 8, fontSize: 13 }}>
          <label style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <input
              type="checkbox"
              checked={state.operatorMode}
              onChange={(e) => setOperator(e.target.checked)}
            />
            Operator: add incident (click map)
          </label>

          {state.operatorMode && (
            <div style={{ marginTop: 6 }}>
              <select value={state.pendingIncidentType} onChange={(e) => send('setPendingType', { type: e.target.value })}>
                <option value="accident">Accident</option>
                <option value="police_check">Police check</option>
                <option value="High">High (hazard)</option>
                <option value="Medium">Medium (caution)</option>
                <option value="Low">Low (clear)</option>
              </select>
              <div style={{ marginTop: 6, display: 'flex', gap: 12 }}>
                <button className="route-btn primary" onClick={submitIncident} disabled={!state.pendingIncidentPos}>
                  Save incident
                </button>
                <button className="route-btn" onClick={() => { setPending(null); setOperator(false); send('clearPending') }}>
                  Cancel
                </button>
              </div>
              {state.pendingIncidentPos && (
                <div style={{ marginTop: 6, fontSize: 12, color: '#444' }}>
                  Pending at: {state.pendingIncidentPos[0].toFixed(5)}, {state.pendingIncidentPos[1].toFixed(5)}
                </div>
              )}
            </div>
          )}
        </div>
      )}

    </div>
  )
}
