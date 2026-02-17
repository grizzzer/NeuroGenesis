import { useState, useRef } from 'react'
import './AgentInspector.css'

function AgentInspector({ agent, onSendMessage, onClose }) {
  const [msg, setMsg] = useState('')
  const [uploading, setUploading] = useState(false)
  const fileInputRef = useRef(null)

  if (!agent) {
    return (
      <div className="agent-inspector panel">
        <h3>🔍 Инспектор агента</h3>
        <div className="inspector-empty">
          <p>👈 Нажмите на агента, чтобы увидеть его профиль</p>
        </div>
      </div>
    )
  }

  const handleSend = () => {
    if (msg.trim()) {
      onSendMessage(agent.id, msg.trim())
      setMsg('')
    }
  }

  const handleAvatarUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return
    setUploading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      await fetch(`http://localhost:8000/api/agents/${agent.id}/avatar`, {
        method: 'POST',
        body: formData,
      })
    } catch (err) {
      console.error('Upload error:', err)
    }
    setUploading(false)
  }

  const hasPhotoAvatar = agent.avatar_url && agent.avatar_url.length > 0

  return (
    <div className="agent-inspector panel">
      <div className="inspector-title-row">
        <h3>🔍 Инспектор агента</h3>
        <button className="inspector-close-btn" onClick={onClose} title="Скрыть">✕</button>
      </div>

      <div className="inspector-header">
        <div className="inspector-avatar-wrap" onClick={() => fileInputRef.current?.click()}>
          {hasPhotoAvatar ? (
            <img src={`http://localhost:8000${agent.avatar_url}`} alt={agent.name} className="inspector-avatar-img" />
          ) : (
            <span className="inspector-avatar">{agent.avatar}</span>
          )}
          <div className="avatar-upload-hint">📷</div>
          <input ref={fileInputRef} type="file" accept="image/*" hidden onChange={handleAvatarUpload} />
        </div>
        <div>
          <div className="inspector-name">{agent.name}</div>
          <div className="inspector-emotion" style={{ color: agent.emotion_color }}>
            {agent.emotion_emoji} {agent.emotion} (настроение: {(agent.mood_score * 100).toFixed(0)}%)
          </div>
          {uploading && <div className="upload-status">Загрузка...</div>}
        </div>
      </div>

      <div className="inspector-section">
        <h4>🧬 Характер</h4>
        <p>{agent.personality}</p>
        <div className="traits">
          {agent.traits.map((t, i) => <span key={i} className="trait-tag">{t}</span>)}
        </div>
      </div>

      {agent.backstory && (
        <div className="inspector-section">
          <h4>📖 Предыстория</h4>
          <p>{agent.backstory}</p>
        </div>
      )}

      {agent.plans && agent.plans.length > 0 && (
        <div className="inspector-section">
          <h4>🎯 Текущие планы</h4>
          <ul className="plans-list">
            {agent.plans.map((p, i) => <li key={i}>{p}</li>)}
          </ul>
        </div>
      )}

      <div className="inspector-section">
        <h4>💭 Последние мысли</h4>
        {agent.recent_thoughts.length > 0 ? (
          <ul className="thoughts-list">
            {agent.recent_thoughts.map((t, i) => <li key={i}>{t}</li>)}
          </ul>
        ) : <p className="empty-text">Пока не думает...</p>}
      </div>

      <div className="inspector-section">
        <h4>🤝 Отношения</h4>
        {Object.values(agent.relationships).map(rel => (
          <div key={rel.target_id} className="rel-item">
            <span className="rel-name">{rel.target_name}</span>
            <div className="rel-bar">
              <div className="rel-fill" style={{
                width: `${((rel.affinity + 1) / 2) * 100}%`,
                backgroundColor: rel.affinity > 0.3 ? '#4caf50' : rel.affinity < -0.2 ? '#f44336' : '#ff9800'
              }}></div>
            </div>
            <span className="rel-value">
              {rel.affinity > 0.3 ? '❤️' : rel.affinity < -0.2 ? '💔' : '💛'}
              {(rel.affinity * 100).toFixed(0)}%
            </span>
          </div>
        ))}
      </div>

      <div className="inspector-section">
        <h4>✉️ Написать агенту</h4>
        <div className="inspector-chat">
          <input
            value={msg}
            onChange={e => setMsg(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
            placeholder={`Написать ${agent.name}...`}
          />
          <button onClick={handleSend}>📨</button>
        </div>
      </div>

      <div className="inspector-section">
        <h4>🧠 Воспоминания ({agent.memory_count})</h4>
        {agent.memories && agent.memories.length > 0 ? (
          <ul className="memories-list">
            {agent.memories.slice().reverse().map((m, i) => <li key={i}>{m}</li>)}
          </ul>
        ) : <p className="empty-text">Пока нет воспоминаний...</p>}
      </div>
    </div>
  )
}

export default AgentInspector
