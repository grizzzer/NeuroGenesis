import { useEffect, useRef } from 'react'
import './EventFeed.css'

const EVENT_ICONS = {
  chat: '💬', action: '🎬', emotion_change: '🎭',
  world_event: '🌍', thought: '💭',
}

function formatTime(ts) {
  const d = new Date(ts * 1000)
  return d.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

function EventFeed({ events }) {
  const feedRef = useRef(null)

  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = feedRef.current.scrollHeight
    }
  }, [events])

  return (
    <div className="event-feed panel">
      <h3>📜 Лента событий</h3>
      <div className="feed-list" ref={feedRef}>
        {events.map(event => (
          <div key={event.id} className={`feed-item type-${event.event_type}`}>
            <span className="feed-time">{formatTime(event.timestamp)}</span>
            <span className="feed-icon">{EVENT_ICONS[event.event_type] || '📌'}</span>
            <span className="feed-content">
              {event.agent_name && <strong>{event.agent_name}</strong>}
              {event.target_name && <span className="feed-target"> → {event.target_name}</span>}
              {': '}
              {event.content}
            </span>
          </div>
        ))}
        {events.length === 0 && <div className="feed-empty">Мир ещё молчит...</div>}
      </div>
    </div>
  )
}

export default EventFeed
