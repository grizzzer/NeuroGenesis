import { useState } from 'react'
import './AgentCards.css'

function AgentCards({ agents, selectedAgent, onSelect }) {
  const [detailed, setDetailed] = useState(false)

  return (
    <div className="agent-cards panel">
      <div className="cards-header">
        <h3>👥 Жители мира</h3>
        <button className="toggle-btn" onClick={() => setDetailed(!detailed)}>
          {detailed ? '📋 Кратко' : '🔍 Подробно'}
        </button>
      </div>
      <div className="cards-grid">
        {agents.map(agent => {
          const hasPhoto = agent.avatar_url && agent.avatar_url.length > 0
          return (
            <div
              key={agent.id}
              className={`agent-card ${selectedAgent === agent.id ? 'selected' : ''}`}
              onClick={() => onSelect(agent.id)}
              style={{ borderColor: agent.emotion_color }}
            >
              <div className="card-avatar">
                {hasPhoto ? (
                  <img src={`http://localhost:8000${agent.avatar_url}`} alt={agent.name} className="card-avatar-img" />
                ) : (
                  agent.avatar
                )}
              </div>
              <div className="card-info">
                <span className="card-name">{agent.name}</span>
                <span className="card-emotion">{agent.emotion_emoji} {agent.emotion}</span>
              </div>
              <div className="card-mood-bar">
                <div className="mood-fill" style={{
                  width: `${agent.mood_score * 100}%`,
                  backgroundColor: agent.emotion_color
                }}></div>
              </div>
              {detailed && agent.recent_thoughts && agent.recent_thoughts.length > 0 && (
                <div className="card-thoughts">
                  💭 {agent.recent_thoughts[agent.recent_thoughts.length - 1]}
                </div>
              )}
              {agent.current_action && (
                <div className="card-action">{agent.current_action.substring(0, detailed ? 200 : 80)}{agent.current_action.length > (detailed ? 200 : 80) ? '...' : ''}</div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

export default AgentCards
