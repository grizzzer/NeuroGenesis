import { useState } from 'react'
import './ControlPanel.css'

const AVATAR_OPTIONS = ['🤖', '👨‍🚀', '👩‍🎤', '🧙‍♂️', '🧛', '🧜‍♀️', '👨‍🍳', '👩‍🏫', '🦸‍♂️', '🧝‍♀️', '👨‍⚕️', '👩‍🔧', '🥷', '🧑‍🎨', '👨‍🌾']

function ControlPanel({ agents, onSendMessage, onAddEvent, onSetSpeed, currentSpeed }) {
  const [eventText, setEventText] = useState('')
  const [msgText, setMsgText] = useState('')
  const [targetAgent, setTargetAgent] = useState('')
  const [showAddAgent, setShowAddAgent] = useState(false)
  const [newAgent, setNewAgent] = useState({ name: '', avatar: '🤖', personality: '', backstory: '', traits: '', speaking_style: '' })
  const [creating, setCreating] = useState(false)
  const [generating, setGenerating] = useState(false)
  const [lastResponse, setLastResponse] = useState('')

  const handleAddEvent = () => {
    if (eventText.trim()) {
      onAddEvent(eventText.trim())
      setEventText('')
    }
  }

  const handleSendMsg = async () => {
    if (msgText.trim() && targetAgent) {
      const text = msgText.trim()
      setMsgText('')
      setLastResponse('⏳ Ожидаю ответ...')
      try {
        const resp = await fetch('http://localhost:8000/api/message', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ agent_id: targetAgent, text }),
        })
        if (resp.ok) {
          const data = await resp.json()
          setLastResponse(data.response || '')
        } else {
          setLastResponse('Ошибка отправки')
        }
      } catch (e) {
        setLastResponse('Ошибка сети')
      }
      setTimeout(() => setLastResponse(''), 15000)
    }
  }

  const handleCreateAgent = async () => {
    if (!newAgent.name.trim() || !newAgent.personality.trim()) return
    setCreating(true)
    try {
      const resp = await fetch('http://localhost:8000/api/agents', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...newAgent,
          traits: newAgent.traits.split(',').map(t => t.trim()).filter(Boolean),
        }),
      })
      if (resp.ok) {
        setNewAgent({ name: '', avatar: '🤖', personality: '', backstory: '', traits: '', speaking_style: '' })
        setShowAddAgent(false)
      }
    } catch (e) {
      console.error('Create agent error:', e)
    }
    setCreating(false)
  }

  const handleGenerateRandom = async () => {
    setGenerating(true)
    try {
      const resp = await fetch('http://localhost:8000/api/agents/generate-random', { method: 'POST' })
      if (resp.ok) {
        const data = await resp.json()
        if (data.agent) {
          const a = data.agent
          setNewAgent({
            name: a.name || '',
            avatar: '🤖',
            personality: a.personality || '',
            backstory: a.backstory || '',
            traits: (a.traits || []).join(', '),
            speaking_style: a.speaking_style || '',
          })
          setShowAddAgent(true)
        }
      }
    } catch (e) {
      console.error('Generate random error:', e)
    }
    setGenerating(false)
  }

  const handleDeleteAgent = async (agentId) => {
    try {
      await fetch(`http://localhost:8000/api/agents/${agentId}`, { method: 'DELETE' })
    } catch (e) {
      console.error('Delete agent error:', e)
    }
  }

  const presetEvents = [
    '☀️ Наступило прекрасное утро!',
    '🌧️ Начался сильный дождь',
    '💎 Найден таинственный клад!',
    '🎉 Сегодня праздник!',
    '👽 Замечен НЛО в небе!',
    '🌋 Землетрясение!',
  ]

  return (
    <div className="control-panel panel">
      <h3>🎮 Панель управления</h3>

      <div className="control-section">
        <label>⏱ Скорость: x{currentSpeed.toFixed(1)}</label>
        <input type="range" min="0.2" max="5" step="0.1"
          value={currentSpeed}
          onChange={e => onSetSpeed(parseFloat(e.target.value))} />
      </div>

      <div className="control-section">
        <label>🌍 Добавить событие</label>
        <div className="input-row">
          <input value={eventText} onChange={e => setEventText(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleAddEvent()}
            placeholder="Например: Найден клад!" />
          <button onClick={handleAddEvent}>➕</button>
        </div>
        <div className="preset-events">
          {presetEvents.map((ev, i) => (
            <button key={i} className="preset-btn" onClick={() => onAddEvent(ev)}>{ev}</button>
          ))}
        </div>
      </div>

      <div className="control-section">
        <label>✉️ Сообщение агенту</label>
        <select value={targetAgent} onChange={e => setTargetAgent(e.target.value)}>
          <option value="">— Выбери агента —</option>
          {agents.map(a => (
            <option key={a.id} value={a.id}>{a.avatar} {a.name}</option>
          ))}
        </select>
        <div className="input-row">
          <input value={msgText} onChange={e => setMsgText(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSendMsg()}
            placeholder="Напиши сообщение или приказ..." />
          <button onClick={handleSendMsg}>📨</button>
        </div>
        {lastResponse && (
          <div className="agent-response">
            <span className="response-text">{lastResponse}</span>
          </div>
        )}
        <div className="command-hint">
          💡 Приказы: «скажи Вере комплимент», «поспорь с Игорем»
        </div>
      </div>

      <div className="control-section">
        <label>🧑‍🤝‍🧑 Управление агентами</label>
        <div className="agent-btn-row">
          <button className="add-agent-btn" onClick={() => setShowAddAgent(!showAddAgent)}>
            {showAddAgent ? '✖ Отмена' : '➕ Добавить агента'}
          </button>
          <button className="generate-btn" onClick={handleGenerateRandom} disabled={generating}>
            {generating ? '⏳ Генерация...' : '🎲 Случайный'}
          </button>
        </div>

        {showAddAgent && (
          <div className="add-agent-form">
            <div className="avatar-picker">
              {AVATAR_OPTIONS.map(av => (
                <button key={av} className={`avatar-opt ${newAgent.avatar === av ? 'selected' : ''}`}
                  onClick={() => setNewAgent({ ...newAgent, avatar: av })}>{av}</button>
              ))}
            </div>
            <input placeholder="Имя *" value={newAgent.name}
              onChange={e => setNewAgent({ ...newAgent, name: e.target.value })} />
            <textarea placeholder="Характер *" value={newAgent.personality} rows={3}
              onChange={e => setNewAgent({ ...newAgent, personality: e.target.value })} />
            <textarea placeholder="Предыстория" value={newAgent.backstory} rows={2}
              onChange={e => setNewAgent({ ...newAgent, backstory: e.target.value })} />
            <input placeholder="Черты (через запятую)" value={newAgent.traits}
              onChange={e => setNewAgent({ ...newAgent, traits: e.target.value })} />
            <textarea placeholder="Стиль речи" value={newAgent.speaking_style} rows={2}
              onChange={e => setNewAgent({ ...newAgent, speaking_style: e.target.value })} />
            <button className="create-btn" onClick={handleCreateAgent} disabled={creating}>
              {creating ? 'Создаю...' : '✨ Создать агента'}
            </button>
          </div>
        )}

        {agents.length > 0 && (
          <div className="agent-delete-list">
            <label style={{ fontSize: '0.75em', opacity: 0.5, marginBottom: 4 }}>Удалить агента:</label>
            {agents.map(a => (
              <div key={a.id} className="agent-delete-item">
                <span>{a.avatar} {a.name}</span>
                <button className="delete-btn" onClick={() => handleDeleteAgent(a.id)}>✖</button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default ControlPanel
