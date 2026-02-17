import { useState, useEffect, useRef, useCallback } from 'react'
import EventFeed from './components/EventFeed'
import RelationshipGraph from './components/RelationshipGraph'
import AgentInspector from './components/AgentInspector'
import ControlPanel from './components/ControlPanel'
import AgentCards from './components/AgentCards'
import StatsBar from './components/StatsBar'
import './App.css'

const WS_URL = 'ws://localhost:8000/ws'
const API_URL = 'http://localhost:8000'

function App() {
  const [worldState, setWorldState] = useState(null)
  const [selectedAgent, setSelectedAgent] = useState(null)
  const [inspectorOpen, setInspectorOpen] = useState(false)
  const [connected, setConnected] = useState(false)
  const [status, setStatus] = useState('Подключаемся к серверу...')
  const wsRef = useRef(null)
  const reconnectTimer = useRef(null)
  const pollTimer = useRef(null)

  const [graphPct, setGraphPct] = useState(45)
  const isDragging = useRef(false)
  const centerRef = useRef(null)

  const handleSelectAgent = useCallback((agentId) => {
    setSelectedAgent(agentId)
    setInspectorOpen(true)
  }, [])

  const handleCloseInspector = useCallback(() => {
    setInspectorOpen(false)
  }, [])

  const handleDividerDown = useCallback((e) => {
    e.preventDefault()
    isDragging.current = true
    document.body.style.cursor = 'row-resize'
    document.body.style.userSelect = 'none'
  }, [])

  useEffect(() => {
    const handleMove = (e) => {
      if (!isDragging.current || !centerRef.current) return
      const rect = centerRef.current.getBoundingClientRect()
      const y = (e.clientY || e.touches?.[0]?.clientY || 0) - rect.top
      const pct = Math.min(80, Math.max(20, (y / rect.height) * 100))
      setGraphPct(pct)
    }
    const handleUp = () => {
      if (isDragging.current) {
        isDragging.current = false
        document.body.style.cursor = ''
        document.body.style.userSelect = ''
      }
    }
    window.addEventListener('mousemove', handleMove)
    window.addEventListener('mouseup', handleUp)
    window.addEventListener('touchmove', handleMove)
    window.addEventListener('touchend', handleUp)
    return () => {
      window.removeEventListener('mousemove', handleMove)
      window.removeEventListener('mouseup', handleUp)
      window.removeEventListener('touchmove', handleMove)
      window.removeEventListener('touchend', handleUp)
    }
  }, [])

  const fetchStateHttp = useCallback(async () => {
    try {
      const resp = await fetch(`${API_URL}/api/state`)
      if (resp.ok) {
        const data = await resp.json()
        setWorldState(data)
        setStatus('Данные получены через HTTP...')
        return true
      }
    } catch (e) {}
    return false
  }, [])

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return
    setStatus('Подключаемся к WebSocket...')
    try {
      const ws = new WebSocket(WS_URL)
      wsRef.current = ws
      ws.onopen = () => {
        setConnected(true)
        setStatus('Подключено!')
        if (pollTimer.current) { clearInterval(pollTimer.current); pollTimer.current = null }
      }
      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data)
          if (msg.type === 'state_update') setWorldState(msg.data)
        } catch (e) {}
      }
      ws.onclose = () => {
        setConnected(false)
        setStatus('Переподключение...')
        reconnectTimer.current = setTimeout(connect, 2000)
      }
      ws.onerror = () => { ws.close() }
    } catch (e) {
      setStatus('Ошибка подключения...')
      reconnectTimer.current = setTimeout(connect, 2000)
    }
  }, [])

  useEffect(() => {
    fetchStateHttp()
    pollTimer.current = setInterval(async () => {
      if (!connected) await fetchStateHttp()
    }, 2000)
    connect()
    return () => {
      clearTimeout(reconnectTimer.current)
      clearInterval(pollTimer.current)
      wsRef.current?.close()
    }
  }, [connect, fetchStateHttp])

  useEffect(() => {
    if (connected && pollTimer.current) { clearInterval(pollTimer.current); pollTimer.current = null }
  }, [connected])

  const sendMessage = async (agentId, text) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'send_message', agent_id: agentId, text }))
    } else {
      try {
        await fetch(`${API_URL}/api/message`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ agent_id: agentId, text }),
        })
        await fetchStateHttp()
      } catch (e) { console.error('sendMessage error:', e) }
    }
  }

  const addWorldEvent = (text) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'world_event', text }))
    } else {
      fetch(`${API_URL}/api/event`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text }),
      }).then(() => fetchStateHttp())
    }
  }

  const setSpeed = (speed) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'set_speed', speed }))
    } else {
      fetch(`${API_URL}/api/speed`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ speed }),
      }).then(() => fetchStateHttp())
    }
  }

  if (!worldState) {
    return (
      <div className="loading-screen">
        <div className="loading-spinner"></div>
        <h2>🧬 Загрузка NeuroGenesis...</h2>
        <p>{status}</p>
        <p style={{ fontSize: '0.8em', opacity: 0.5, marginTop: 10 }}>
          Убедитесь что backend запущен: <code>cd backend && python -m uvicorn app.main:app --port 8000</code>
        </p>
      </div>
    )
  }

  const selectedAgentData = worldState.agents.find(a => a.id === selectedAgent)

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-left">
          <img src="/logo.png" alt="NeuroGenesis" className="header-logo" />
          <h1>NeuroGenesis</h1>
          <span className="subtitle">Симулятор автономных ИИ-агентов</span>
        </div>
        <StatsBar stats={worldState.llm_stats} connected={connected} speed={worldState.time_speed} />
      </header>
      <main className={`app-main ${inspectorOpen && selectedAgentData ? '' : 'no-inspector'}`}>
        <div className="column column-left">
          <AgentCards agents={worldState.agents} selectedAgent={selectedAgent} onSelect={handleSelectAgent} />
          <ControlPanel agents={worldState.agents} onSendMessage={sendMessage}
            onAddEvent={addWorldEvent} onSetSpeed={setSpeed} currentSpeed={worldState.time_speed} />
        </div>
        <div className="column column-center" ref={centerRef}>
          <div className="center-top" style={{ height: `${graphPct}%` }}>
            <RelationshipGraph graph={worldState.graph} onSelectAgent={handleSelectAgent} />
          </div>
          <div className="resize-divider" onMouseDown={handleDividerDown} onTouchStart={handleDividerDown}
            title="Перетащите для изменения размера">
            <div className="resize-handle"></div>
          </div>
          <div className="center-bottom" style={{ height: `${100 - graphPct}%` }}>
            <EventFeed events={worldState.events} />
          </div>
        </div>
        {inspectorOpen && selectedAgentData && (
          <div className="column column-right">
            <AgentInspector agent={selectedAgentData} onSendMessage={sendMessage} onClose={handleCloseInspector} />
          </div>
        )}
      </main>
    </div>
  )
}

export default App
