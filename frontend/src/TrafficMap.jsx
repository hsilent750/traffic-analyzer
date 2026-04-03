import { useEffect, useState, useMemo, useCallback } from 'react';
import { useTrafficWebSocket } from './useTrafficWebSocket';
import { getApiUrl } from './api';
import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  Polyline,
  LayersControl,
  LayerGroup,
  useMapEvents,
} from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

const { BaseLayer } = LayersControl;

function parseLocation(locationStr) {
  if (!locationStr) return null;
  const parts = locationStr.split(',').map((s) => s.trim());
  if (parts.length !== 2) return null;
  const lat = parseFloat(parts[0]);
  const lng = parseFloat(parts[1]);
  if (isNaN(lat) || isNaN(lng)) return null;
  return [lat, lng];
}

// Emoji-based markers for incident types
const EMOJI_MARKERS = {
  accident: '💥', // accident
  police_check: '👮', // police checks
  High: '🚨', // congestion hazard
  Medium: '🚧', // congestion caution / road works
  Low: '✅', // clear
};

function getIncidentDisplay(record) {
  if (record?.incident_type === 'accident') return 'accident';
  if (record?.incident_type === 'police_check') return 'police_check';
  return record?.congestion || 'Low';
}

function createEmojiIcon(incidentKey) {
  const emoji = EMOJI_MARKERS[incidentKey] || EMOJI_MARKERS.Low;
  return L.divIcon({
    className: 'emoji-marker-container',
    html: `<span class="emoji-marker">${emoji}</span>`,
    iconSize: [36, 36],
    iconAnchor: [18, 36],
  });
}

function createRoutePointIcon(emoji) {
  return L.divIcon({
    className: 'emoji-marker-container',
    html: `<span class="emoji-marker route-point">${emoji}</span>`,
    iconSize: [32, 32],
    iconAnchor: [16, 32],
  });
}

// Distance between two [lat,lng] points in km (Haversine approx)
function distKm(a, b) {
  const R = 6371;
  const dLat = ((b[0] - a[0]) * Math.PI) / 180;
  const dLng = ((b[1] - a[1]) * Math.PI) / 180;
  const la1 = (a[0] * Math.PI) / 180;
  const la2 = (b[0] * Math.PI) / 180;
  const x =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(la1) * Math.cos(la2) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x));
}

// Count incidents along route (route coords in [lat,lng])
function countIncidentsAlongRoute(routeCoords, incidentPoints, radiusKm = 0.5) {
  const counts = { accident: 0, police_check: 0, High: 0, Medium: 0, Low: 0 };
  const seen = new Set();
  for (const pt of routeCoords) {
    for (const inc of incidentPoints) {
      const key = `${inc.roadId}-${inc.type}`;
      if (seen.has(key)) continue;
      if (distKm(pt, inc.pos) <= radiusKm) {
        counts[inc.type] = (counts[inc.type] || 0) + 1;
        seen.add(key);
      }
    }
  }
  return counts;
}

// Map click handler for placing start/end
function MapClickHandler({ mode, onSetStart, onSetEnd }) {
  useMapEvents({
    click(e) {
      const { lat, lng } = e.latlng;
      if (mode === 'start') onSetStart([lat, lng]);
      if (mode === 'end') onSetEnd([lat, lng]);
      if (mode === 'add-incident' && typeof onSetStart === 'function') {
        // reuse onSetStart to deliver clicked coordinates for incidents
        onSetStart([lat, lng]);
      }
    },
  });
  return null;
}

export default function TrafficMap({ token, onAlert }) {
  const [roads, setRoads] = useState([]);
  const [records, setRecords] = useState([]);
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [start, setStart] = useState(null);
  const [end, setEnd] = useState(null);
  const [mode, setMode] = useState(null); // 'start' | 'end' | null
  const [route, setRoute] = useState(null); // { coords, distance, duration, incidents }
  const [routeLoading, setRouteLoading] = useState(false);
  const [routeError, setRouteError] = useState('');
  const [wsRefresh, setWsRefresh] = useState(0);
  const role =
    typeof window !== 'undefined' ? localStorage.getItem('role') : null;

  // Operator incident-adding state
  const [operatorMode, setOperatorMode] = useState(false);
  const [pendingIncidentPos, setPendingIncidentPos] = useState(null);
  const [pendingIncidentType, setPendingIncidentType] = useState('accident');

  // Icon cache and filters for better performance and UX
  const ICONS = useMemo(() => {
    const map = {};
    Object.keys(EMOJI_MARKERS).forEach((k) => {
      map[k] = createEmojiIcon(k);
    });
    map.start = createRoutePointIcon('📍');
    map.end = createRoutePointIcon('🏁');
    return map;
  }, []);

  const [visibleTypes, setVisibleTypes] = useState({
    accident: true,
    police_check: true,
    High: true,
    Medium: true,
    Low: true,
  });

  useTrafficWebSocket(() => setWsRefresh((n) => n + 1));

  useEffect(() => {
    if (!token) return;
    setLoading(true);
    Promise.all([
      fetch(getApiUrl('/traffic/roads'), {
        headers: { Authorization: `Bearer ${token}` },
      }).then((r) =>
        r.ok ? r.json() : Promise.reject(new Error('Failed to load roads'))
      ),
      fetch(getApiUrl('/traffic/records'), {
        headers: { Authorization: `Bearer ${token}` },
      }).then((r) => (r.ok ? r.json() : [])),
      fetch(getApiUrl('/traffic/incidents'), {
        headers: { Authorization: `Bearer ${token}` },
      }).then((r) => (r.ok ? r.json() : [])),
    ])
      .then(([roadsData, recordsData, incidentsData]) => {
        setRoads(roadsData);
        setRecords(recordsData);
        setIncidents(incidentsData || []);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [token, wsRefresh]);

  const roadStatus = useMemo(() => {
    const byRoad = {};
    for (const r of records) {
      const ts = r.timestamp ? new Date(r.timestamp).getTime() : 0;
      if (!byRoad[r.road_id] || ts > (byRoad[r.road_id].ts || 0)) {
        byRoad[r.road_id] = {
          congestion: r.congestion_level,
          incident_type: r.incident_type || null,
          ts,
        };
      }
    }
    return byRoad;
  }, [records]);

  const allIncidentPoints = useMemo(() => {
    const fromRoads = roads
      .filter((r) => parseLocation(r.location))
      .map((r) => {
        const status = roadStatus[r._id];
        const type = status?.incident_type || status?.congestion || 'Low';
        return {
          source: 'road',
          roadId: r._id,
          pos: parseLocation(r.location),
          type,
          ts: status?.ts || 0,
        };
      })
      .filter((i) => i.pos);

    const fromIncidents = (incidents || [])
      .map((inc) => ({
        source: 'incident',
        incidentId: inc._id,
        pos:
          inc.latitude && inc.longitude ? [inc.latitude, inc.longitude] : null,
        type: inc.incident_type,
        ts: inc.timestamp ? new Date(inc.timestamp).getTime() : 0,
        description: inc.description,
      }))
      .filter((i) => i.pos);

    return [...fromRoads, ...fromIncidents];
  }, [roads, roadStatus, incidents]);

  const incidentPoints = useMemo(
    () => allIncidentPoints.filter((i) => visibleTypes[i.type]),
    [allIncidentPoints, visibleTypes]
  );

  const findRoute = useCallback(async () => {
    if (!start || !end) {
      setRouteError('Please set both start and end points');
      return;
    }
    setRouteError('');
    setRouteLoading(true);
    try {
      const [lng1, lat1] = [start[1], start[0]];
      const [lng2, lat2] = [end[1], end[0]];
      const url = `https://router.project-osrm.org/route/v1/driving/${lng1},${lat1};${lng2},${lat2}?overview=full&geometries=geojson&alternatives=true`;
      const res = await fetch(url);
      const data = await res.json();
      if (data.code !== 'Ok')
        throw new Error(data.message || 'Route not found');

      const routes = data.routes || [];
      let best = null;
      let bestScore = Infinity;

      for (const r of routes) {
        const coords =
          r.geometry?.coordinates?.map(([lng, lat]) => [lat, lng]) || [];
        const incidents = countIncidentsAlongRoute(coords, allIncidentPoints);
        const incidentPenalty =
          (incidents.accident || 0) * 1000 +
          (incidents.High || 0) * 500 +
          (incidents.police_check || 0) * 400 +
          (incidents.Medium || 0) * 200 +
          (incidents.Low || 0) * 50;
        const score = incidentPenalty + (r.duration || 0) / 10;
        if (score < bestScore) {
          bestScore = score;
          best = {
            coords,
            distance: r.distance / 1000,
            duration: Math.round(r.duration / 60),
            incidents,
          };
        }
      }
      setRoute(
        best || {
          coords:
            routes[0]?.geometry?.coordinates?.map(([lng, lat]) => [lat, lng]) ||
            [],
          distance: routes[0]?.distance / 1000,
          duration: Math.round(routes[0]?.duration / 60),
          incidents: countIncidentsAlongRoute(
            routes[0]?.geometry?.coordinates?.map(([lng, lat]) => [lat, lng]) ||
              [],
            allIncidentPoints
          ),
        }
      );
    } catch (err) {
      setRouteError(err.message || 'Failed to get route');
      setRoute(null);
    } finally {
      setRouteLoading(false);
    }
  }, [start, end, incidentPoints]);

  // Helper: submit incident (operator) by finding nearest road and posting a traffic record
  const submitOperatorIncident = useCallback(async () => {
    if (!pendingIncidentPos) return;
    try {
      const tokenLocal = token || localStorage.getItem('token');
      if (!tokenLocal) throw new Error('Not authenticated');

      // find nearest road
      let nearest = null;
      let nearestDist = Infinity;
      for (const r of roads) {
        const p = parseLocation(r.location);
        if (!p) continue;
        const d = distKm(p, pendingIncidentPos);
        if (d < nearestDist) {
          nearestDist = d;
          nearest = r;
        }
      }

      if (!nearest)
        throw new Error('No nearby road found to associate incident');

      // If the user has clicked far from the road center, snap incident to road location precisely
      const incidentPos =
        nearestDist > 1.0 && parseLocation(nearest.location)
          ? parseLocation(nearest.location)
          : pendingIncidentPos;

      // create an incident with coordinates (road-snapped if necessary)
      const res = await fetch(getApiUrl('/traffic/incidents'), {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${tokenLocal}`,
        },
        body: JSON.stringify({
          latitude: incidentPos[0],
          longitude: incidentPos[1],
          incident_type: pendingIncidentType,
          description: `Reported near ${nearest.name} (approx ${nearestDist.toFixed(2)} km from click)`,
        }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || 'Failed to submit incident');
      }

      // success: clear pending and refresh data
      setPendingIncidentPos(null);
      setPendingIncidentType('accident');
      setOperatorMode(false);

      // also create a traffic record for the same road so it appears on Traffic page
      try {
        const recordRes = await fetch(getApiUrl('/traffic/records'), {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${tokenLocal}`,
          },
          body: JSON.stringify({
            road_id: nearest._id,
            vehicle_count: 1,
            average_speed: 0,
            incident_type: pendingIncidentType,
          }),
        });

        if (!recordRes.ok) {
          const recData = await recordRes.json().catch(() => ({}));
          console.warn(
            'Traffic record create failed:',
            recData.detail || recordRes.statusText
          );
        }
      } catch (err) {
        console.warn('Traffic record creation exception:', err);
      }

      setWsRefresh((n) => n + 1);

      // send alert to dashboard
      if (typeof onAlert === 'function') {
        const iconType = pendingIncidentType;
        const alertTypeMap = {
          accident: 'critical',
          police_check: 'warning',
          High: 'critical',
          Medium: 'warning',
          Low: 'success',
        };
        onAlert({
          type: alertTypeMap[iconType] || 'info',
          title: 'Operator incident added',
          message: `Incident (${pendingIncidentType}) reported on ${nearest.name} (road ID ${nearest._id})`,
          road: nearest.name,
          link: '/traffic',
        });
      }
    } catch (err) {
      setError(err.message);
    }
  }, [pendingIncidentPos, token, roads, pendingIncidentType, onAlert]);

  const clearRoute = useCallback(() => {
    setStart(null);
    setEnd(null);
    setRoute(null);
    setMode(null);
    setRouteError('');
  }, []);

  // Listen for external control commands (from RouteControls rendered elsewhere)
  useEffect(() => {
    function onCmd(e) {
      const d = e.detail || {};
      const cmd = d.cmd;
      if (cmd === 'setMode') {
        setMode(d.mode);
      } else if (cmd === 'findRoute') {
        findRoute();
      } else if (cmd === 'clearRoute') {
        clearRoute();
      } else if (cmd === 'toggleType') {
        const t = d.type;
        setVisibleTypes((s) => ({ ...s, [t]: !s[t] }));
      } else if (cmd === 'setPendingType') {
        if (d.type) setPendingIncidentType(d.type);
      } else if (cmd === 'clearPending') {
        setPendingIncidentPos(null);
      } else if (cmd === 'setOperator') {
        setOperatorMode(Boolean(d.value));
        // when operator mode is toggled ON, also enter add-incident map click mode
        setMode(d.value ? 'add-incident' : null);
      } else if (cmd === 'submitIncident') {
        submitOperatorIncident();
      } else if (cmd === 'setPending') {
        if (Array.isArray(d.pos)) setPendingIncidentPos(d.pos);
      }
    }
    window.addEventListener('traffic:route-cmd', onCmd);
    return () => window.removeEventListener('traffic:route-cmd', onCmd);
  }, [findRoute, clearRoute, submitOperatorIncident]);

  // Broadcast route/control state so external controls can reflect current status
  useEffect(() => {
    const detail = {
      route,
      routeLoading,
      routeError,
      visibleTypes,
      operatorMode,
      pendingIncidentPos,
      pendingIncidentType,
      mode,
      role,
    };
    window.dispatchEvent(new CustomEvent('traffic:route-state', { detail }));
  }, [
    route,
    routeLoading,
    routeError,
    visibleTypes,
    operatorMode,
    pendingIncidentPos,
    pendingIncidentType,
    mode,
    role,
  ]);

  if (loading) return <div className="map-placeholder">Loading map…</div>;
  if (error) return <div className="map-placeholder map-error">🔴 {error}</div>;

  const nairobiCenter = [-1.2921, 36.8219];
  const validRoads = roads.filter((r) => parseLocation(r.location));

  return (
    <div className="traffic-map-wrapper">
      <MapContainer
        center={nairobiCenter}
        zoom={11}
        scrollWheelZoom={true}
        className="traffic-map"
      >
        <MapClickHandler
          mode={mode}
          onSetStart={operatorMode ? setPendingIncidentPos : setStart}
          onSetEnd={setEnd}
        />
        <LayersControl position="topright">
          <BaseLayer checked name="Standard">
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
          </BaseLayer>
          <BaseLayer name="Satellite + Labels">
            <LayerGroup>
              <TileLayer
                attribution='&copy; <a href="https://www.esri.com/">Esri</a>'
                url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
              />
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                opacity={0.5}
              />
            </LayerGroup>
          </BaseLayer>
        </LayersControl>
        {validRoads.map((road) => {
          const pos = parseLocation(road.location);
          if (!pos) return null;
          const status = roadStatus[road._id];
          const type = getIncidentDisplay(status);
          if (!visibleTypes[type]) return null;
          const label =
            status?.incident_type === 'accident'
              ? 'Accident'
              : status?.incident_type === 'police_check'
                ? 'Police check'
                : `${status?.congestion || 'Low'} congestion`;
          const icon = ICONS[type] || ICONS.Low;

          // compute relative time (minutes ago)
          const updatedAgo = status?.ts
            ? Math.max(0, Math.round((Date.now() - status.ts) / 60000))
            : null;

          return (
            <Marker key={road._id} position={pos} icon={icon}>
              <Popup>
                <strong>{road.name}</strong>
                <br />
                {road.road_type} ·{' '}
                <span className={`popup-status status-${type}`}>{label}</span>
                {updatedAgo !== null && (
                  <div style={{ marginTop: 6, fontSize: 12, color: '#666' }}>
                    Updated {updatedAgo} minute{updatedAgo !== 1 ? 's' : ''} ago
                  </div>
                )}
              </Popup>
            </Marker>
          );
        })}
        {/* Render explicit incidents saved by operators */}
        {incidentPoints
          .filter((p) => p.source === 'incident')
          .map((inc) => (
            <Marker
              key={inc.incidentId}
              position={inc.pos}
              icon={ICONS[inc.type] || ICONS.accident}
            >
              <Popup>
                <strong>{inc.type}</strong>
                <br />
                {inc.description}
                {inc.ts && (
                  <div style={{ marginTop: 6, fontSize: 12, color: '#666' }}>
                    Updated{' '}
                    {Math.max(0, Math.round((Date.now() - inc.ts) / 60000))}{' '}
                    minute(s) ago
                  </div>
                )}
              </Popup>
            </Marker>
          ))}
        {start && (
          <Marker position={start} icon={createRoutePointIcon('📍')}>
            <Popup>Start</Popup>
          </Marker>
        )}
        {end && (
          <Marker position={end} icon={createRoutePointIcon('🏁')}>
            <Popup>End</Popup>
          </Marker>
        )}
        {pendingIncidentPos && (
          <Marker
            position={pendingIncidentPos}
            icon={ICONS[pendingIncidentType] || ICONS.accident}
          >
            <Popup>Pending incident: {pendingIncidentType}</Popup>
          </Marker>
        )}
        {route?.coords?.length > 0 && (
          <Polyline
            positions={route.coords}
            color="#FF8C00"
            weight={4}
            opacity={0.9}
          />
        )}
        {/* route-controls moved out to Dashboard via RouteControls component */}
      </MapContainer>
      <div className="map-legend">
        <span className="legend-item">💥 Accident</span>
        <span className="legend-item">👮 Police check</span>
        <span className="legend-item">🚨 Hazard</span>
        <span className="legend-item">🚧 Caution</span>
        <span className="legend-item">✅ Clear</span>
      </div>
    </div>
  );
}
