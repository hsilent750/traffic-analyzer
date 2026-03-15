import { useEffect, useRef } from 'react';

const WS_URL = 'ws://localhost:8000/ws';

export function useTrafficWebSocket(onUpdate) {
  const onUpdateRef = useRef(onUpdate);

  // keep ref in sync with latest callback, outside of render
  useEffect(() => {
    onUpdateRef.current = onUpdate;
  }, [onUpdate]);

  useEffect(() => {
    let ws = null;
    let reconnectTimeout = null;

    function connect() {
      try {
        ws = new WebSocket(WS_URL);
        ws.onmessage = (e) => {
          try {
            const msg = JSON.parse(e.data);
            if (
              msg.type === 'traffic_updated' ||
              msg.type === 'roads_updated'
            ) {
              onUpdateRef.current?.(msg.type);
            }
          } catch {
            // silently ignore invalid JSON messages
          }
        };
        ws.onclose = () => {
          reconnectTimeout = setTimeout(connect, 3000);
        };
        ws.onerror = () => {
          ws?.close();
        };
      } catch {
        reconnectTimeout = setTimeout(connect, 3000);
      }
    }

    connect();
    return () => {
      clearTimeout(reconnectTimeout);
      ws?.close();
    };
  }, []);
}
