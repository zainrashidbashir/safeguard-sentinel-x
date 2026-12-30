/*
 * ============================================================================
 * 5. REACT FRONTEND CLIENT (REST FETCH + LIVE WEBSOCKET) (SIMPLE)
 * ============================================================================
 * Running on: http://localhost:5173 (Vite + React + TypeScript)
 * Real files: frontend/src/lib/api.ts & frontend/src/contexts/LiveTelemetryContext.tsx
 */

import { useEffect, useState } from 'react'

const API_URL = 'http://localhost:8000'
const WS_URL  = 'ws://localhost:8000/ws/live'

export function SimpleLiveDashboard() {
  const [latest, setLatest] = useState<any>(null)
  const [alerts, setAlerts] = useState<any[]>([])

  useEffect(() => {
    const token = localStorage.getItem('safeguard_auth_token')

    // 1. Initial load from PostgreSQL via FastAPI REST API
    fetch(`${API_URL}/api/telemetry/latest?device_id=device01`, {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => res.json())
      .then((data) => setLatest(data))

    // 2. Real-time updates via WebSocket (pushed whenever ESP32 publishes to MQTT)
    const ws = new WebSocket(`${WS_URL}?token=${token}`)
    ws.onmessage = (event) => {
      const msg = JSON.parse(event.data)
      if (msg.type === 'telemetry') {
        setLatest(msg.data) // Updates sensor cards & Recharts graph immediately
      } else if (msg.type === 'alert') {
        setAlerts((prev) => [msg.data, ...prev]) // Shows toast banner + plays sound
      }
    }

    return () => ws.close()
  }, [])

  return (
    <div>
      <h2>Live Sensor Data</h2>
      <pre>{JSON.stringify(latest, null, 2)}</pre>
      <h3>Recent Alerts: {alerts.length}</h3>
    </div>
  )
}
