import React, { useEffect, useMemo, useState } from 'react'
import { AlertTriangle, Camera, Users, MapPinned, PlayCircle } from 'lucide-react'
import { api, API_BASE } from './api'

function Card({ children, className = '' }) {
  return <div className={`rounded-2xl bg-white/10 border border-white/10 shadow-xl p-5 ${className}`}>{children}</div>
}

export default function App() {
  const [cameras, setCameras] = useState([])
  const [students, setStudents] = useState([])
  const [seats, setSeats] = useState([])
  const [incidents, setIncidents] = useState([])
  const [alerts, setAlerts] = useState([])
  const latest = useMemo(() => incidents[0], [incidents])

  async function refresh() {
    const [camRes, stuRes, seatRes, incRes] = await Promise.all([
      api.get('/cameras'), api.get('/students'), api.get('/seats'), api.get('/incidents')
    ])
    setCameras(camRes.data)
    setStudents(stuRes.data)
    setSeats(seatRes.data)
    setIncidents(incRes.data)
  }

  useEffect(() => {
    refresh()
    const ws = new WebSocket('ws://127.0.0.1:8000/ws/alerts')
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if (data.type === 'PHONE_DETECTED') {
        setAlerts(prev => [data.incident, ...prev].slice(0, 5))
        setIncidents(prev => [data.incident, ...prev])
      }
    }
    return () => ws.close()
  }, [])

  async function startMonitoring() {
  try {
    const res = await api.post('/start-monitoring', {
      camera_id: 'CAM-ROOM-101',
      source: '0',
      room_id: 'ROOM-101'
    })

    alert(res.data.message || 'Monitoring started successfully')
  } catch (err) {
    console.error(err)
    alert('Failed to start monitoring')
  }
}

  async function mockDetection() {
    await api.post('/mock-detection')
    await refresh()
  }

  return (
    <div className="min-h-screen text-white p-6">
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-6">
        <div>
          <h1 className="text-3xl font-bold">ExamWatch AI</h1>
          <p className="text-slate-300">Intelligent room-wise invigilation with phone detection and seat-based student identification</p>
        </div>
        <div className="flex gap-3">
          <button onClick={startMonitoring} className="flex items-center gap-2 bg-emerald-500 hover:bg-emerald-600 px-4 py-2 rounded-xl font-semibold"><PlayCircle size={18}/> Start Monitoring</button>
          <button onClick={mockDetection} className="bg-amber-500 hover:bg-amber-600 px-4 py-2 rounded-xl font-semibold">Test Alert</button>
        </div>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <Card><Camera className="mb-2"/><p className="text-slate-300">Cameras</p><p className="text-3xl font-bold">{cameras.length}</p></Card>
        <Card><Users className="mb-2"/><p className="text-slate-300">Students</p><p className="text-3xl font-bold">{students.length}</p></Card>
        <Card><MapPinned className="mb-2"/><p className="text-slate-300">Mapped Seats</p><p className="text-3xl font-bold">{seats.length}</p></Card>
        <Card><AlertTriangle className="mb-2 text-amber-300"/><p className="text-slate-300">Incidents</p><p className="text-3xl font-bold">{incidents.length}</p></Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <h2 className="text-xl font-semibold mb-3">Live Camera View</h2>
          <div className="aspect-video rounded-xl bg-slate-950 border border-slate-700 flex items-center justify-center overflow-hidden">
            {latest?.snapshot_path ? <img className="w-full h-full object-contain" src={`${API_BASE}${latest.snapshot_path}`} /> : <div className="text-slate-400">Camera feed preview appears here. Use “Test Alert” or start webcam monitoring.</div>}
          </div>
        </Card>

        <Card>
          <h2 className="text-xl font-semibold mb-3">Real-time Alerts</h2>
          <div className="space-y-3">
            {(alerts.length ? alerts : incidents.slice(0, 5)).map(alert => (
              <div key={alert.id} className="rounded-xl bg-red-500/20 border border-red-400/30 p-3">
                <p className="font-semibold">Phone detected</p>
                <p className="text-sm text-slate-200">Seat: {alert.seat_id || 'Unknown'} | {alert.student_name || 'Unknown student'}</p>
                <p className="text-xs text-slate-300">Confidence: {(alert.confidence * 100).toFixed(1)}%</p>
              </div>
            ))}
            {incidents.length === 0 && <p className="text-slate-400">No alerts yet.</p>}
          </div>
        </Card>

        <Card className="lg:col-span-2">
          <h2 className="text-xl font-semibold mb-3">Incident Log</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-slate-300"><tr><th className="text-left p-2">Time</th><th className="text-left p-2">Room</th><th className="text-left p-2">Seat</th><th className="text-left p-2">Student</th><th className="text-left p-2">Snapshot</th></tr></thead>
              <tbody>
                {incidents.map(i => <tr key={i.id} className="border-t border-white/10"><td className="p-2">{new Date(i.timestamp).toLocaleString()}</td><td className="p-2">{i.room_id}</td><td className="p-2">{i.seat_id}</td><td className="p-2">{i.student_name || i.student_roll_no}</td><td className="p-2"><a className="text-cyan-300" href={`${API_BASE}${i.snapshot_path}`} target="_blank">Open</a></td></tr>)}
              </tbody>
            </table>
          </div>
        </Card>

        <Card>
          <h2 className="text-xl font-semibold mb-3">Student Seat Mapping</h2>
          <div className="grid grid-cols-2 gap-3">
            {seats.map(seat => {
              const student = students.find(s => s.roll_no === seat.student_roll_no)
              return <div key={seat.id} className="rounded-xl bg-slate-900 p-3 border border-slate-700"><p className="font-bold">{seat.seat_id}</p><p className="text-sm">{student?.name || 'Unassigned'}</p><p className="text-xs text-slate-400">{seat.student_roll_no}</p></div>
            })}
          </div>
        </Card>
      </div>
    </div>
  )
}
