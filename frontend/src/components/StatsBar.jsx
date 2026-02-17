import './StatsBar.css'

function StatsBar({ stats, connected, speed }) {
  const yandex = stats.yandex_calls || 0
  const gemini = stats.gemini_calls || 0
  const total = yandex + gemini
  const errors = (stats.yandex_errors || 0) + (stats.gemini_errors || 0)
  const tokens = stats.total_tokens || 0
  const cost = stats.cost_rub_formatted || '0.0000'

  return (
    <div className="stats-bar">
      <span className={`status-dot ${connected ? 'online' : 'offline'}`}></span>
      <span className="stat-item">⚡ {speed.toFixed(1)}x</span>
      <span className="stat-item">🧠 {total} запр.</span>
      {yandex > 0 && <span className="stat-item stat-yandex">Yandex: {yandex}</span>}
      {gemini > 0 && <span className="stat-item stat-gemini">Gemini: {gemini}</span>}
      <span className="stat-item stat-tokens">📊 {tokens} ток.</span>
      <span className="stat-item stat-cost">💰 {cost} руб</span>
      {errors > 0 && <span className="stat-item stat-err">❌ {errors}</span>}
    </div>
  )
}

export default StatsBar
